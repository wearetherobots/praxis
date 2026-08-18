# Changelog

## 0.2.0 — unreleased

Added the deletion pass and agentic controls, derived from an internal operator playbook on the current Claude stack.

### Added

- **Stale-scaffolding rules (`W301`–`W306`, `E305`).** Prompting written for older models now degrades results: aggressive emphasis over-triggers, blanket tool defaults over-trigger, anti-laziness guidance makes current models over-eager, self-verification instructions add tokens and latency, prescriptive step plans underperform a general instruction, and prefill and `budget_tokens` return a 400 error. All statically detectable, none catchable by eye at scale.
- **`controls { }` block** — `action`, `destructive`, `complexity`, `tests`. Compiles to the published counter-instruction for each of the four documented failure modes in long-running work.
- **`W603`** — an intent with `autonomy: act` or `propose` should declare its controls.
- **Two new examples.** `legacy.scaffolding.praxis` is a prompt written two years ago and carried forward untouched; it raises seven findings. `repo.maintain.praxis` is the same intent after a deletion pass: five constraints removed rather than rewritten.

### Fixed

- Parser rejected bare `//` comment lines.


## 0.1.1 — unreleased

Grounded the `claude-opus-5` target and several lint rules in Anthropic's published prompting best practices, rather than recollection. The audit corrected four things.

### Fixed

- **`E104` was wrong.** It required 5 examples minimum. Published guidance is **3–5**. The floor is now 3, or the author's declared `min`, whichever is higher. The old rule would have rejected correct intents.
- **Documents were rendered as bare tags.** They now use the published nesting: `<documents>` / `<document index="n">` / `<source>` + `<document_content>`.
- **`W402`'s rationale was overstated.** Modern models handle multistep reasoning internally; explicit chaining matters when you need to inspect or gate intermediate output, not as a default. The rule stands, the reasoning is now honest.

### Added

- **`W203` — state what to do, not what not to do.** Negatively phrased constraints steer less reliably. This rule immediately flagged a constraint in this project's own showcase example, which has been rewritten.
- **`W105`** — more than five examples invites unintended pattern-matching.
- **Quote grounding.** Intents with a `Document` slot now emit an instruction to extract relevant passages before answering. Controlled per target via `quote_grounding`.
- **Provenance on targets.** `SOURCES` and a `sources` field. `praxis targets` marks `gpt-5` and `llama-4` as **unverified** — they are assembled from general practice, not measured. A decision without provenance is folklore.

## 0.1.0 — unreleased

First spike. It compiles and it lints. Nothing else yet.

### Added

- `.praxis` source format — typed intent with role, task, context budgets, constraints with mandatory rationale, output schema, policy, reasoning mode, success criteria and example references.
- Parser, zero dependencies, one intent per file.
- Linter with 11 rules (`E101`, `E104`, `E201`, `E302`, `E310`, `E501`, `E601`, `E701`, `W402`, `W602`, `W801`). Each maps to a published prompting practice.
- Compiler with three targets — `claude-opus-5`, `gpt-5`, `llama-4` — each a table of formatting decisions with the reasoning attached.
- `praxis compile` refuses to emit while lint errors exist.
- CLI: `lint`, `compile`, `targets`, `explain`.
- Worked example: a specified intent that lints clean, and the same intent written the way people actually write prompts, which does not.

### Known limitations

- `CONTEXT_WINDOW` is a single global constant (200k tokens). It should be per-target.
- Clause counting in `W402` is a blunt heuristic and will produce false positives on prose that legitimately uses commas.
- The JSON Schema validator covers a deliberate subset: `type`, `enum`, `required`, `properties`, `items`.
- No `run`, `eval`, `diff`, `decompose` or registry yet.
- **The central claim is undemonstrated.** Whether enforced structure produces measurably better prompts than a careful person with the documentation has not been tested. See `MANIFESTO.md` → *What we do not know yet*.

### Notes

The first context-budget heuristic charged a flat 9% per example and rejected the project's own clean example at 108%. Replaced with measured token counts. A badly calibrated rule is worse than no rule.
