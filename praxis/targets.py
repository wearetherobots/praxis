"""Compiler targets.

Each target is a table of formatting decisions for one model family, with the
provenance of each decision attached. These are the choices you would otherwise
re-make by hand in every prompt, forever. When published guidance changes, this
file changes — not two hundred of your intents.

Every entry should carry a source. A decision without provenance is folklore,
and folklore is what this project exists to replace. See CONTRIBUTING.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field

SOURCES = {
    "anthropic-bp": (
        "Anthropic — Prompting best practices "
        "https://platform.claude.com/docs/en/build-with-claude/"
        "prompt-engineering/claude-prompting-best-practices"
    ),
}


@dataclass
class Target:
    id: str
    label: str
    structure: str               # "xml" | "markdown"
    role_placement: str          # "system" | "system+restate"
    documents: str               # "first" | "last"
    restate_constraints: bool    # repeat critical rules at the end (recency)
    supports_reasoning: bool
    reasoning_style: str         # "effort" | "budget" | "cot-instruction" | "none"
    examples_inline: bool
    quote_grounding: bool        # ask for relevant passages before answering
    notes: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)


CLAUDE = Target(
    id="claude-opus-5",
    label="Claude (Opus / Sonnet 5)",
    structure="xml",
    role_placement="system",
    documents="first",
    restate_constraints=False,
    supports_reasoning=True,
    reasoning_style="effort",
    examples_inline=True,
    quote_grounding=True,
    notes=[
        "XML tags help parse prompts that mix instructions, context, examples "
        "and variable inputs. Tag names should be consistent and descriptive.",
        "Long-form data goes above the query. Queries at the end are reported to "
        "improve response quality by up to 30% on complex multidocument inputs.",
        "Multiple documents nest: <documents> / <document index=n> / <source> + "
        "<document_content>.",
        "Examples wrap in <example>, multiple in <examples>, so they are "
        "distinguishable from instructions.",
        "Role belongs in the system prompt; a single sentence measurably helps.",
        "Adaptive thinking is the mode; effort and query complexity drive depth. "
        "budget_tokens is deprecated and returns 400 on 4.7+.",
        "Prefill is deprecated from 4.6 onward; do not emit it.",
        "Opus 5 runs longer by default and effort does not reliably shorten it — "
        "ask for concision explicitly when you need it.",
    ],
    sources=["anthropic-bp"],
)

GPT = Target(
    id="gpt-5",
    label="GPT (5 class)",
    structure="markdown",
    role_placement="system",
    documents="first",
    restate_constraints=False,
    supports_reasoning=True,
    reasoning_style="cot-instruction",
    examples_inline=True,
    quote_grounding=True,
    notes=[
        "Markdown headers with light delimiting for bulk data.",
        "Instructions stated once; reasoning models degrade with redundancy.",
        "Output contract stated explicitly as a schema block.",
        "UNVERIFIED: this table is assembled from general practice, not from a "
        "measured comparison. Highest-priority target for correction.",
    ],
    sources=[],
)

LLAMA = Target(
    id="llama-4",
    label="Llama 4 / open weights",
    structure="markdown",
    role_placement="system+restate",
    documents="first",
    restate_constraints=True,
    supports_reasoning=False,
    reasoning_style="cot-instruction",
    examples_inline=True,
    quote_grounding=True,
    notes=[
        "Markdown is the safer default: less XML in instruction tuning.",
        "Restate the role in the user turn; system-prompt adherence is weaker.",
        "Repeat critical constraints at the end to exploit recency.",
        "No native adaptive thinking; emit an explicit reasoning instruction.",
        "UNVERIFIED: assembled from general practice, not measured here.",
    ],
    sources=[],
)


TARGETS: dict[str, Target] = {t.id: t for t in (CLAUDE, GPT, LLAMA)}

ALIASES = {
    "claude": "claude-opus-5",
    "opus": "claude-opus-5",
    "sonnet": "claude-opus-5",
    "gpt": "gpt-5",
    "openai": "gpt-5",
    "llama": "llama-4",
    "open": "llama-4",
}


def resolve(name: str) -> Target:
    key = ALIASES.get(name, name)
    if key not in TARGETS:
        known = ", ".join(sorted(TARGETS) + sorted(ALIASES))
        raise KeyError(f"unknown target '{name}'. known: {known}")
    return TARGETS[key]
