"""Praxis AST — the typed shape of an intent.

The whole thesis lives here: a prompt is not a string, it is a structure
with distinguishable parts. Everything downstream (lint, compile) is only
possible because these are different kinds of things.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Node:
    line: int = 0


@dataclass
class ContextSlot(Node):
    name: str = ""
    kind: str = ""              # Document | Retrieval | Memory | Value
    arg: str | None = None
    budget: float | None = None  # fraction of the context window, 0..1


@dataclass
class Constraint(Node):
    text: str = ""
    because: str | None = None


@dataclass
class Criterion(Node):
    text: str = ""
    weight: str = "medium"      # critical | high | medium | low


@dataclass
class Policy(Node):
    uncertainty: str | None = None   # declare | ignore
    refusal: str | None = None       # escalate-to-human | refuse | answer
    autonomy: str | None = None      # read-only | propose | act


@dataclass
class Controls(Node):
    """The four agentic control blocks.

    Long-running work fails in four documented ways: the model advises when it
    should act, takes irreversible actions, over-engineers, or games the tests.
    Declaring the posture compiles the published counter-instruction.
    """

    action: str | None = None        # implement | advise
    destructive: str | None = None   # guard | allow
    complexity: str | None = None    # minimal | unconstrained
    tests: str | None = None         # authoritative | advisory

    def declared(self) -> bool:
        return any((self.action, self.destructive, self.complexity, self.tests))


@dataclass
class ExampleRef(Node):
    path: str = ""
    minimum: int = 0


@dataclass
class Role(Node):
    name: str = ""
    text: str = ""


@dataclass
class Intent(Node):
    name: str = ""
    task: str | None = None
    role_ref: str | None = None
    role: Role | None = None
    output: str | None = None
    reasoning: str = "none"     # none | adaptive | extended
    context: list[ContextSlot] = field(default_factory=list)
    constraints: list[Constraint] = field(default_factory=list)
    criteria: list[Criterion] = field(default_factory=list)
    policy: Policy = field(default_factory=Policy)
    controls: Controls = field(default_factory=Controls)
    examples: ExampleRef | None = None
    raw: str | None = None      # the deliberately-ugly escape hatch
    source_path: str | None = None

    # resolved at load time
    schema: dict[str, Any] | None = None
    example_data: list[dict[str, Any]] = field(default_factory=list)

    def budget_total(self) -> float:
        return sum(s.budget for s in self.context if s.budget)
