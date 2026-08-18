"""The compiler.

You author intent. This writes the prose, for one target. Nowhere in a
.praxis file does an author choose XML over Markdown, or decide what belongs
in the system message. Those are target decisions, made here, once.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from .ast import Intent
from .targets import Target

POLICY_TEXT = {
    "uncertainty": {
        "declare": "When you are not certain, say so explicitly and name what "
                   "would resolve the uncertainty. Do not present a guess as a finding.",
        "ignore": None,
    },
    "refusal": {
        "escalate-to-human": "If the request falls outside these instructions, "
                             "stop and state what a human needs to decide. Do not improvise.",
        "refuse": "If the request falls outside these instructions, decline and explain why.",
        "answer": None,
    },
    "autonomy": {
        "read-only": "You may read and analyse. You may not take actions, "
                     "modify state, or call tools that write.",
        "propose": "You may propose actions for approval. You may not execute them.",
        "act": None,
    },
}

# The four agentic control blocks. Each is the published counter-instruction
# for a documented failure mode in long-running work.
CONTROL_TEXT = {
    "action": {
        "implement": (
            "default_to_action",
            "By default, implement changes rather than only suggesting them. If "
            "the user's intent is unclear, infer the most useful likely action "
            "and proceed, using tools to discover any missing details instead of "
            "guessing.",
        ),
        "advise": (
            "do_not_act_before_instructions",
            "Produce recommendations rather than changes. Do not modify state, "
            "commit, or call tools that write until you are explicitly instructed "
            "to act.",
        ),
    },
    "destructive": {
        "guard": (
            "guard_destructive_actions",
            "Do not take actions that are difficult to reverse or that affect "
            "shared systems without explicit instruction. This includes deleting "
            "files, force-pushing, rewriting history, dropping or migrating data, "
            "and posting to external services. When you hit an obstacle, do not "
            "reach for a destructive shortcut: do not bypass safety checks with "
            "--no-verify, and do not discard unfamiliar files, which may be "
            "someone's in-progress work. Report the obstacle instead.",
        ),
    },
    "complexity": {
        "minimal": (
            "avoid_over_engineering",
            "Implement what the task requires and no more. Do not create extra "
            "files, add abstractions, or build in flexibility that was not "
            "requested. Do not add defensive code for conditions that cannot "
            "occur, and do not document beyond what a reader needs. The right "
            "amount of complexity is the minimum needed for the current task.",
        ),
    },
    "tests": {
        "authoritative": (
            "tests_verify_they_do_not_define",
            "Tests verify correctness; they do not define the solution. Write a "
            "general implementation rather than one shaped to satisfy specific "
            "assertions. Removing or editing tests to make them pass is "
            "unacceptable, because it hides missing functionality. If a task is "
            "infeasible or a test is itself incorrect, report that rather than "
            "working around it.",
        ),
    },
}

REASONING_TEXT = {
    "effort": "Think before answering. Use effort proportional to the difficulty "
              "of the input; do not over-deliberate on simple cases.",
    "cot-instruction": "Work through your reasoning step by step before giving "
                       "the final answer. Put reasoning in <scratchpad> and the "
                       "final answer outside it.",
    "budget": "Think step by step before answering.",
    "none": None,
}


@dataclass
class Compiled:
    intent: str
    target: str
    system: str
    user: str
    stats: dict[str, Any] = field(default_factory=dict)

    def as_messages(self) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": self.system},
            {"role": "user", "content": self.user},
        ]

    def to_json(self) -> str:
        return json.dumps(
            {
                "intent": self.intent,
                "target": self.target,
                "messages": self.as_messages(),
                "stats": self.stats,
            },
            indent=2,
            ensure_ascii=False,
        )


def _tag(t: Target, name: str, body: str) -> str:
    body = body.strip()
    if not body:
        return ""
    if t.structure == "xml":
        return f"<{name}>\n{body}\n</{name}>"
    heading = name.replace("_", " ").title()
    return f"## {heading}\n\n{body}"


def _context_blocks(intent: Intent, t: Target) -> list[str]:
    """Render context slots.

    Documents get the nested `<document>` / `<source>` / `<document_content>`
    structure published for multidocument prompts; everything else is a plain
    labelled block.
    """
    docs = [s for s in intent.context if s.kind == "Document"]
    others = [s for s in intent.context if s.kind != "Document"]
    blocks: list[str] = []

    if docs:
        if t.structure == "xml":
            inner = []
            for i, s in enumerate(docs, 1):
                meta = f"<source>{s.name}</source>"
                if s.arg:
                    meta += f"\n<description>{s.arg}</description>"
                inner.append(
                    f"<document index=\"{i}\">\n{meta}\n"
                    f"<document_content>\n{{{{{s.name}}}}}\n</document_content>\n"
                    f"</document>"
                )
            blocks.append("<documents>\n" + "\n".join(inner) + "\n</documents>")
        else:
            for s in docs:
                head = f"## Document: {s.name}"
                if s.arg:
                    head += f"\n\n_{s.arg}_"
                blocks.append(f"{head}\n\n{{{{{s.name}}}}}")

    for s in others:
        blocks.append(_tag(t, s.name, f"{{{{{s.name}}}}}"))

    return blocks


def _policy_lines(intent: Intent) -> list[str]:
    out = []
    for field_name in ("uncertainty", "refusal", "autonomy"):
        value = getattr(intent.policy, field_name, None)
        if value:
            text = POLICY_TEXT.get(field_name, {}).get(value)
            if text:
                out.append(text)
    return out


def _schema_block(intent: Intent, t: Target) -> str:
    if not intent.schema:
        return ""
    body = json.dumps(intent.schema, indent=2, ensure_ascii=False)
    if t.structure == "xml":
        return f"<output_schema>\n{body}\n</output_schema>"
    return f"## Output schema\n\n```json\n{body}\n```"


def _examples_block(intent: Intent, t: Target) -> str:
    if not intent.example_data:
        return ""
    chunks = []
    for i, ex in enumerate(intent.example_data, 1):
        inp = ex.get("input", "")
        out = ex.get("output", ex)
        out_s = json.dumps(out, indent=2, ensure_ascii=False)
        if t.structure == "xml":
            chunks.append(
                f"<example index=\"{i}\">\n<input>\n{inp}\n</input>\n"
                f"<output>\n{out_s}\n</output>\n</example>"
            )
        else:
            chunks.append(f"### Example {i}\n\n**Input**\n\n{inp}\n\n**Output**\n\n```json\n{out_s}\n```")
    body = "\n\n".join(chunks)
    return _tag(t, "examples", body) if t.structure == "xml" else f"## Examples\n\n{body}"


def compile_intent(intent: Intent, target: Target) -> Compiled:
    # ---------------- system -------------------------------------------------
    system_parts: list[str] = []
    if intent.role and intent.role.text:
        system_parts.append(intent.role.text.strip())

    policy = _policy_lines(intent)
    if policy:
        system_parts.append("\n".join(f"- {p}" for p in policy))

    for name in ("action", "destructive", "complexity", "tests"):
        value = getattr(intent.controls, name, None)
        if not value:
            continue
        entry = CONTROL_TEXT.get(name, {}).get(value)
        if entry:
            tag, body = entry
            system_parts.append(_tag(target, tag, body))

    reasoning = REASONING_TEXT.get(
        target.reasoning_style if intent.reasoning != "none" else "none"
    )
    if intent.reasoning != "none" and reasoning:
        system_parts.append(reasoning)

    system = "\n\n".join(p for p in system_parts if p).strip()

    # ---------------- user ---------------------------------------------------
    blocks: list[str] = []

    # Long-form data goes near the top: placing the query after the documents
    # is reported to improve response quality by up to 30% on multidocument
    # inputs. See targets.py for the per-target decision.
    if target.documents == "first":
        blocks.extend(_context_blocks(intent, target))

    if target.role_placement == "system+restate" and intent.role:
        blocks.append(_tag(target, "role", intent.role.text))

    if intent.task:
        blocks.append(_tag(target, "task", intent.task))

    if intent.constraints:
        body = "\n".join(
            f"- {c.text}" + (f" (Why: {c.because})" if c.because else "")
            for c in intent.constraints
        )
        blocks.append(_tag(target, "constraints", body))

    ex = _examples_block(intent, target)
    if ex:
        blocks.append(ex)

    schema = _schema_block(intent, target)
    if schema:
        blocks.append(schema)

    if target.documents == "last":
        blocks.extend(_context_blocks(intent, target))

    # Grounding in quotes before answering keeps attention on the relevant
    # passages of a long document rather than the whole of it.
    if target.quote_grounding and any(s.kind == "Document" for s in intent.context):
        blocks.append(
            _tag(
                target,
                "grounding",
                "Before answering, extract the passages from the documents above "
                "that are relevant to the task, with their identifiers. Base your "
                "answer only on those passages.",
            )
        )

    if target.restate_constraints:
        critical = [c for c in intent.constraints if c.because]
        if critical:
            body = "\n".join(f"- {c.text}" for c in critical[:3])
            blocks.append(_tag(target, "reminder", body))

    user = "\n\n".join(b for b in blocks if b).strip()

    stats = {
        "structure": target.structure,
        "chars_system": len(system),
        "chars_user": len(user),
        "approx_tokens": (len(system) + len(user)) // 4,
        "context_slots": len(intent.context),
        "constraints": len(intent.constraints),
        "examples": len(intent.example_data),
        "declared_budget": round(intent.budget_total(), 3),
    }
    return Compiled(intent.name, target.id, system, user, stats)


def render_text(c: Compiled, color: bool = True) -> str:
    def dim(s: str) -> str:
        return f"\033[90m{s}\033[0m" if color else s

    bar = dim("─" * 68)
    return "\n".join(
        [
            bar,
            dim(f"  intent {c.intent}   →   target {c.target}"),
            bar,
            "",
            dim("SYSTEM"),
            c.system or dim("(empty)"),
            "",
            dim("USER"),
            c.user,
            "",
            bar,
            dim(
                f"  {c.stats['structure']}  ·  ~{c.stats['approx_tokens']} tokens  ·  "
                f"{c.stats['constraints']} constraints  ·  {c.stats['examples']} examples"
            ),
            "",
        ]
    )
