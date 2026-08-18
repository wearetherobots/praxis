"""Praxis lint — the philosophy, made executable.

Every rule here is a paragraph from a published prompting best-practices
guide, converted into something a machine can hold you to.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from .ast import Intent

CLAUSE_LIMIT = 2
CONTEXT_WINDOW = 200_000   # tokens; budgets are fractions of this

# Published guidance: "Include 3-5 examples for best results."
EXAMPLES_MIN = 3
EXAMPLES_MAX = 5

RULES_DOC = {
    "E101": "An intent must state a task.",
    "E104": "Examples are required for a non-trivial output schema (3 minimum).",
    "E201": "Every constraint must carry a rationale.",
    "E302": "Every context slot must declare a budget.",
    "E310": "Context budget must not exceed 100%.",
    "E501": "Every example must satisfy its own output schema.",
    "E601": "An intent must declare success criteria.",
    "E701": "A declared output schema must resolve.",
    "W105": "More than five examples invites unintended pattern-matching.",
    "W203": "State what to do, not what not to do.",
    "W301": "Aggressive emphasis causes over-triggering on current models.",
    "W302": "Blanket tool defaults cause over-triggering.",
    "W303": "Anti-laziness prompting makes current models over-eager.",
    "W304": "Self-verification instructions cause over-verification.",
    "E305": "Prefill and budget_tokens are removed on current models.",
    "W306": "Prescriptive step-by-step reasoning underperforms general instruction.",
    "W603": "An acting intent should declare its agentic controls.",
    "W402": "A task should do one thing.",
    "W602": "Criteria should include at least one critical.",
    "W801": "Constraints should not repeat.",
}

# "Tell Claude what to do instead of what not to do."
_NEGATIVE = re.compile(
    r"^\s*(never|do not|don't|avoid|no longer|refrain from|must not|should not)\b",
    re.I,
)

# ---------------------------------------------------------------------------
# Stale scaffolding.
#
# The highest-leverage change to an accumulated prompt estate is deletion, not
# addition. Prompting written to push older models to be thorough or to use
# tools aggressively now makes current models over-eager. These patterns are
# statically detectable, which is the entire argument for checking them here
# rather than hoping someone remembers during review.
# ---------------------------------------------------------------------------
_STALE: list[tuple[str, re.Pattern, str, str]] = [
    (
        "W301",
        re.compile(r"\b(CRITICAL|IMPORTANT|MUST|ALWAYS|NEVER|MANDATORY)\b|!{2,}"),
        "aggressive emphasis",
        "Emphasis like \"CRITICAL: You MUST…\" causes over-triggering on current "
        "models, which are more responsive to the system prompt. Use normal "
        "language: \"Use this tool when…\".",
    ),
    (
        "W302",
        re.compile(
            r"\b(if in doubt|when in doubt|default to using|always use|"
            r"whenever possible,? use)\b",
            re.I,
        ),
        "blanket tool default",
        "Blanket defaults cause over-triggering. Replace with targeted guidance: "
        "\"Use [tool] when it would enhance your understanding of the problem.\"",
    ),
    (
        "W303",
        re.compile(
            r"\b(be (very )?thorough|make sure to|be sure to|don'?t be lazy|"
            r"take your time|leave no stone|exhaustively|as thorough as possible)\b",
            re.I,
        ),
        "anti-laziness prompting",
        "Guidance written to push older models to be more thorough now makes "
        "current models over-eager. Dial it back or remove it.",
    ),
    (
        "W304",
        re.compile(
            r"\b(verify your (own )?(work|answer|output)|double[- ]check|"
            r"check your (work|answer)|re-?read your response before)\b",
            re.I,
        ),
        "self-verification instruction",
        "Current models verify their own work without instruction. Carried-over "
        "verification prompts add tokens and latency. Remove them rather than "
        "rewriting them.",
    ),
    (
        "E305",
        re.compile(r"\b(budget_tokens|prefill(ed)?\s+(assistant|response))\b", re.I),
        "removed capability",
        "Prefilled assistant turns and thinking budget_tokens return a 400 error "
        "on current models. Use adaptive thinking with an effort setting.",
    ),
    (
        "W306",
        re.compile(
            r"\b(follow these steps exactly|step 1[.:)]|first,? then,? finally)\b",
            re.I,
        ),
        "prescriptive reasoning plan",
        "A general instruction often produces better reasoning than a hand-written "
        "plan, because the model's reasoning frequently exceeds what a human would "
        "prescribe. Prescribe the outcome, not the steps.",
    ),
]


def _scan_stale(text: str, line: int, where: str) -> list[Finding]:
    out: list[Finding] = []
    for code, pattern, label, detail in _STALE:
        m = pattern.search(text or "")
        if m:
            sev = "error" if code.startswith("E") else "warning"
            out.append(
                Finding(code, sev, line,
                        f"{where} contains {label}: \"{m.group(0)}\"", detail)
            )
    return out


@dataclass
class Finding:
    code: str
    severity: str        # error | warning
    line: int
    message: str
    detail: str = ""

    @property
    def is_error(self) -> bool:
        return self.severity == "error"


# --------------------------------------------------------------------------
# a deliberately small JSON-schema subset: type, enum, required, properties
# --------------------------------------------------------------------------
def _validate(value: Any, schema: dict, path: str = "") -> list[str]:
    errs: list[str] = []
    t = schema.get("type")
    types = {
        "object": dict,
        "array": list,
        "string": str,
        "number": (int, float),
        "integer": int,
        "boolean": bool,
    }
    if t and t in types and not isinstance(value, types[t]):
        errs.append(f"{path or 'value'} should be {t}, got {type(value).__name__}")
        return errs

    if "enum" in schema and value not in schema["enum"]:
        allowed = ", ".join(map(str, schema["enum"]))
        errs.append(f"`{path}` is not in enum [{allowed}] (got {value!r})")

    if t == "object":
        for req in schema.get("required", []):
            if req not in value:
                errs.append(f"missing required field `{path + '.' if path else ''}{req}`")
        for key, sub in (schema.get("properties") or {}).items():
            if key in value:
                errs.extend(_validate(value[key], sub, f"{path}.{key}" if path else key))

    if t == "array" and "items" in schema:
        for i, item in enumerate(value):
            errs.extend(_validate(item, schema["items"], f"{path}[{i}]"))

    return errs


def _clauses(task: str) -> int:
    """Count independent clauses. Heuristic, deliberately blunt: a task that
    needs commas to list what it does is usually doing more than one thing."""
    parts = [p for p in re.split(r"[;,]\s+|\s+and then\s+", task) if p.strip()]
    return len(parts)


def lint(intent: Intent) -> list[Finding]:
    f: list[Finding] = []

    if not intent.task:
        f.append(Finding("E101", "error", intent.line, "intent has no `task`"))
    else:
        f.extend(_scan_stale(intent.task, intent.line, "task"))

    if intent.role and intent.role.text:
        f.extend(_scan_stale(intent.role.text, intent.line, "role"))
    if intent.raw:
        f.extend(_scan_stale(intent.raw, intent.line, "raw block"))

    # --- constraints -------------------------------------------------------
    seen: dict[str, int] = {}
    for i, c in enumerate(intent.constraints, 1):
        f.extend(_scan_stale(c.text, c.line, f"constraint[{i}]"))
        if not c.because:
            f.append(
                Finding(
                    "E201", "error", c.line,
                    f"constraint[{i}] has no `because`",
                    "Rules without rationale degrade when the model paraphrases them.",
                )
            )
        if _NEGATIVE.match(c.text):
            f.append(
                Finding(
                    "W203", "warning", c.line,
                    f"constraint[{i}] is phrased negatively: \"{c.text}\"",
                    "State what to do instead of what not to do. "
                    "Positive instructions steer more reliably.",
                )
            )
        key = c.text.strip().lower()
        if key in seen:
            f.append(
                Finding("W801", "warning", c.line,
                        f"constraint[{i}] repeats constraint on line {seen[key]}")
            )
        seen[key] = c.line

    # --- context budget ----------------------------------------------------
    for s in intent.context:
        if s.budget is None:
            f.append(
                Finding("E302", "error", s.line,
                        f"context slot `{s.name}` has no budget",
                        "Unbounded context cannot be packed or degraded safely.")
            )

    # Fixed cost is measured, not guessed: role text and examples occupy a real
    # number of tokens. Declared slots are the budget the author controls.
    fixed = 0.0
    breakdown: list[str] = [
        f"{s.name} {int((s.budget or 0) * 100)}" for s in intent.context
    ]
    if intent.role and intent.role.text:
        share = (len(intent.role.text) / 4) / CONTEXT_WINDOW
        fixed += share
        breakdown.append(f"role {share * 100:.1f}")
    if intent.example_data:
        import json as _json

        chars = len(_json.dumps(intent.example_data, ensure_ascii=False))
        share = (chars / 4) / CONTEXT_WINDOW
        fixed += share
        breakdown.append(f"examples {share * 100:.1f}")

    total = intent.budget_total() + fixed
    if total > 1.0:
        f.append(
            Finding(
                "E310", "error", intent.line,
                f"context budget {total * 100:.1f}% ({', '.join(breakdown)})",
                "Nothing can be dropped safely. Reduce a budget or decompose.",
            )
        )

    # --- task complexity ---------------------------------------------------
    if intent.task:
        n = _clauses(intent.task)
        if n > CLAUSE_LIMIT:
            f.append(
                Finding(
                    "W402", "warning", intent.line,
                    f"task statement contains {n} independent clauses (limit: {CLAUSE_LIMIT})",
                    "Modern models handle multistep reasoning internally; the risk "
                    "here is an unclear task, not missing orchestration. Split only "
                    "if you need to inspect or gate the intermediate output.",
                )
            )

    # --- output + examples -------------------------------------------------
    if intent.output and intent.schema is None:
        f.append(
            Finding("E701", "error", intent.line,
                    f"output schema `{intent.output}` not found",
                    f"Expected schemas/{intent.output}.json")
        )

    non_trivial = bool(intent.schema and (intent.schema.get("properties") or {}))
    declared = intent.examples.minimum if intent.examples else 0
    minimum = max(declared, EXAMPLES_MIN) if non_trivial else declared
    count = len(intent.example_data)
    ex_line = intent.examples.line if intent.examples else intent.line

    if non_trivial and count < minimum:
        f.append(
            Finding(
                "E104", "error", ex_line,
                f"{count} examples found, minimum {minimum} "
                f"for a non-trivial output schema",
                "Published guidance is 3-5 examples, relevant and diverse.",
            )
        )
    elif count > EXAMPLES_MAX:
        f.append(
            Finding(
                "W105", "warning", ex_line,
                f"{count} examples found, above the recommended {EXAMPLES_MAX}",
                "Beyond five, examples invite unintended pattern-matching. "
                "Prefer diversity over volume.",
            )
        )

    if intent.schema:
        for i, ex in enumerate(intent.example_data, 1):
            payload = ex.get("output", ex)
            for err in _validate(payload, intent.schema):
                f.append(
                    Finding("E501", "error",
                            intent.examples.line if intent.examples else intent.line,
                            f"example[{i}] violates {intent.output} — {err}")
                )

    # --- criteria ----------------------------------------------------------
    if not intent.criteria:
        f.append(
            Finding("E601", "error", intent.line,
                    "intent declares no success criteria",
                    "You cannot ship a prompt you have not specified.")
        )
    elif not any(c.weight == "critical" for c in intent.criteria):
        f.append(
            Finding("W602", "warning", intent.line,
                    "no criterion is marked `critical`")
        )

    # --- agentic controls ---------------------------------------------------
    if intent.policy.autonomy in ("propose", "act") and not intent.controls.declared():
        f.append(
            Finding(
                "W603", "warning", intent.line,
                f"autonomy is `{intent.policy.autonomy}` but no `controls` block "
                f"is declared",
                "Long-running work fails in four documented ways: advising instead "
                "of acting, irreversible actions, over-engineering, and gaming the "
                "tests. Declare action / destructive / complexity / tests.",
            )
        )

    return sorted(f, key=lambda x: (not x.is_error, x.line, x.code))


def report(intent: Intent, findings: list[Finding], color: bool = True) -> str:
    def c(code: str, s: str) -> str:
        return f"\033[{code}m{s}\033[0m" if color else s

    if not findings:
        return f"{c('32', '✓')} intent {intent.name}\n\n  no findings\n"

    errors = sum(1 for x in findings if x.is_error)
    warns = len(findings) - errors
    mark = c("31", "✗") if errors else c("33", "!")
    out = [f"{mark} intent {intent.name}", ""]
    for x in findings:
        tag = c("31", x.code) if x.is_error else c("33", x.code)
        out.append(f"  {tag}  {x.message}")
        if x.detail:
            out.append(f"        {c('90', x.detail)}")
        out.append("")
    out.append(f"  {errors} error(s), {warns} warning(s)")
    out.append("")
    return "\n".join(out)
