"""Parser for .praxis source.

Line-oriented, brace-delimited, no dependencies. The grammar is deliberately
small: there is one way to write an intent, and it is not configurable.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .ast import (
    Constraint,
    ContextSlot,
    Controls,
    Criterion,
    ExampleRef,
    Intent,
    Policy,
    Role,
)


class PraxisSyntaxError(Exception):
    def __init__(self, message: str, line: int, path: str | None = None):
        self.message, self.line, self.path = message, line, path
        loc = f"{path}:{line}" if path else f"line {line}"
        super().__init__(f"{loc}: {message}")


_COMMENT = re.compile(r"(^|\s)(//|#)(\s.*)?$")
_ATTR = re.compile(r"(\w+)\s*:\s*(\"[^\"]*\"|[^\s,]+)")
_SLOT = re.compile(r"^(\w+)\s*:\s*(\w+)\s*(?:\(\s*\"?([^\")]*)\"?\s*\))?\s*(.*)$")


def _strip(line: str) -> str:
    return _COMMENT.sub("", line).rstrip()


def _unquote(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def _percent(v: str) -> float | None:
    v = v.strip()
    if v.endswith("%"):
        try:
            return float(v[:-1]) / 100.0
        except ValueError:
            return None
    return None


def _attrs(tail: str) -> dict[str, str]:
    return {k: _unquote(v) for k, v in _ATTR.findall(tail or "")}


def parse(text: str, path: str | None = None) -> Intent:
    intent: Intent | None = None
    stack: list[str] = []
    pending_list: list | None = None   # constraints / criteria being filled
    raw_lines: list[str] | None = None

    for lineno, original in enumerate(text.splitlines(), 1):
        # raw block passes through untouched until its closing brace
        if raw_lines is not None:
            if original.strip() == "}":
                assert intent is not None
                intent.raw = "\n".join(raw_lines).strip("\n")
                raw_lines = None
                stack.pop()
                continue
            raw_lines.append(original)
            continue

        line = _strip(original).strip()
        if not line:
            continue

        if line == "}":
            if not stack:
                raise PraxisSyntaxError("unexpected '}'", lineno, path)
            stack.pop()
            pending_list = None
            continue

        # --- intent header -------------------------------------------------
        m = re.match(r"^intent\s+([\w.\-]+)\s*\{$", line)
        if m:
            if intent is not None:
                raise PraxisSyntaxError(
                    "one intent per file; split into separate files", lineno, path
                )
            intent = Intent(line=lineno, name=m.group(1), source_path=path)
            stack.append("intent")
            continue

        if intent is None:
            raise PraxisSyntaxError(
                f"expected 'intent <name> {{', got: {line}", lineno, path
            )

        # --- section headers -----------------------------------------------
        m = re.match(r"^(context|constraints|criteria|policy|controls|raw)\s*\{$", line)
        if m:
            section = m.group(1)
            stack.append(section)
            if section == "constraints":
                pending_list = intent.constraints
            elif section == "criteria":
                pending_list = intent.criteria
            elif section == "raw":
                raw_lines = []
            else:
                pending_list = None
            continue

        section = stack[-1] if stack else ""

        # --- list items ----------------------------------------------------
        if line.startswith("-"):
            body = line[1:].strip()
            m = re.match(r"^(\"[^\"]*\"|'[^']*')\s*(.*)$", body)
            if not m:
                raise PraxisSyntaxError(
                    "list item must start with a quoted string", lineno, path
                )
            text_val, tail = _unquote(m.group(1)), m.group(2)
            attrs = _attrs(tail)
            if section == "constraints":
                intent.constraints.append(
                    Constraint(line=lineno, text=text_val, because=attrs.get("because"))
                )
                pending_list = intent.constraints
            elif section == "criteria":
                intent.criteria.append(
                    Criterion(
                        line=lineno,
                        text=text_val,
                        weight=attrs.get("weight", "medium"),
                    )
                )
                pending_list = intent.criteria
            else:
                raise PraxisSyntaxError(
                    f"list item not valid inside '{section}'", lineno, path
                )
            continue

        # --- context slots ---------------------------------------------------
        if section == "context":
            m = _SLOT.match(line)
            if not m:
                raise PraxisSyntaxError(f"malformed context slot: {line}", lineno, path)
            name, kind, arg, tail = m.groups()
            attrs = _attrs(tail)
            budget = _percent(attrs.get("budget", "")) if "budget" in attrs else None
            intent.context.append(
                ContextSlot(
                    line=lineno,
                    name=name,
                    kind=kind,
                    arg=arg or None,
                    budget=budget,
                )
            )
            continue

        # --- key: value ------------------------------------------------------
        m = re.match(r"^([\w\-]+)\s*:\s*(.*)$", line)
        if not m:
            raise PraxisSyntaxError(f"cannot parse: {line}", lineno, path)
        key, rest = m.group(1), m.group(2).strip()

        # attribute continuation for the previous list item
        if pending_list and key in ("because", "weight") and pending_list:
            item = pending_list[-1]
            if key == "because":
                item.because = _unquote(rest)
            else:
                item.weight = _unquote(rest)
            continue

        if section == "policy":
            setattr(intent.policy, key.replace("-", "_"), _unquote(rest))
            intent.policy.line = lineno
            continue

        if section == "controls":
            field_name = key.replace("-", "_")
            if not hasattr(intent.controls, field_name):
                raise PraxisSyntaxError(
                    f"unknown control '{key}'; expected one of "
                    "action, destructive, complexity, tests", lineno, path
                )
            setattr(intent.controls, field_name, _unquote(rest))
            intent.controls.line = lineno
            continue

        if key == "task":
            intent.task = _unquote(rest)
        elif key == "role":
            intent.role_ref = _unquote(rest)
        elif key == "output":
            intent.output = _unquote(rest)
        elif key == "reasoning":
            intent.reasoning = _unquote(rest)
        elif key == "examples":
            parts = rest.split()
            attrs = _attrs(rest)
            intent.examples = ExampleRef(
                line=lineno,
                path=_unquote(parts[0]) if parts else "",
                minimum=int(attrs.get("min", 0) or 0),
            )
        else:
            raise PraxisSyntaxError(f"unknown key '{key}'", lineno, path)

    if intent is None:
        raise PraxisSyntaxError("empty source: no intent found", 1, path)
    if stack:
        raise PraxisSyntaxError(f"unclosed block '{stack[-1]}'", lineno, path)
    return intent


def load(path: str | Path) -> Intent:
    """Parse an intent and resolve its role, schema and examples."""
    path = Path(path)
    intent = parse(path.read_text(encoding="utf-8"), str(path))
    root = path.parent

    if intent.role_ref:
        ref = intent.role_ref.lstrip("@")
        candidate = root / f"{ref}.praxis"
        if candidate.exists():
            body = candidate.read_text(encoding="utf-8")
            m = re.search(r"text\s*:\s*\"([^\"]*)\"", body, re.S)
            intent.role = Role(
                name=Path(ref).name,
                text=(m.group(1).strip() if m else body.strip()),
            )

    if intent.output:
        schema_file = root / "schemas" / f"{intent.output}.json"
        if schema_file.exists():
            intent.schema = json.loads(schema_file.read_text(encoding="utf-8"))

    if intent.examples and intent.examples.path:
        ref = intent.examples.path.lstrip("@")
        for ext in (".json",):
            f = root / f"{ref}{ext}"
            if f.exists():
                intent.example_data = json.loads(f.read_text(encoding="utf-8"))
                break

    return intent
