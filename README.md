# Praxis

**An opinionated framework for prompt engineering.**

> You cannot ship a prompt you have not specified.

Prompt engineering is engineering in name only. No standard structure, no canonical format, no principled rule for what belongs in the system message, no linter, no compiler. Every tool in the ecosystem — versioning, tracing, evaluation, registries — is *downstream of a prompt you already wrote*.

Praxis is for the step everyone skipped.

You author **intent**. Praxis writes the prose, per model.

Read [the manifesto](MANIFESTO.md) for the argument. This README is the sixty-second version.

---

## Sixty seconds

No dependencies. Python 3.10+.

```bash
git clone https://github.com/wearetherobots/praxis.git && cd praxis

# the way people actually write prompts
python -m praxis lint examples/contract.summarize.broken.praxis

# the same intent, specified
python -m praxis lint examples/contract.summarize.praxis

# one source, three models
python -m praxis compile examples/contract.summarize.praxis -t claude
python -m praxis compile examples/contract.summarize.praxis -t gpt
python -m praxis compile examples/contract.summarize.praxis -t llama
```

---

## What a prompt looks like when it has a spine

```praxis
intent contract.summarize {

  role: @roles/legal-analyst        // defined once, org-wide, versioned

  task: "Summarize a commercial contract for a non-lawyer executive."

  context {
    contract : Document("the agreement under review")   budget: 40%
    playbook : Retrieval("negotiation-rules")           budget: 15%
  }

  constraints {
    - "Never state a legal conclusion."
      because: "Readers act on summaries without counsel review."

    - "Quote clause text verbatim when flagging risk."
      because: "Paraphrase produced three material misreadings in Q2."
  }

  output: ContractSummary           // typed schema

  policy {
    uncertainty : declare
    refusal     : escalate-to-human
    autonomy    : read-only
  }

  reasoning: adaptive

  criteria {
    - "every flagged risk cites a clause id"   weight: critical
    - "no legal conclusions stated"            weight: critical
  }

  examples: @examples/contract.summarize   min: 5
}
```

Nowhere did you choose XML over Markdown. Nowhere did you decide what goes in the system message. You never wrote a sentence for a model to read.

---

## The philosophy is clearest in what it refuses to compile

```
$ python -m praxis lint examples/contract.summarize.broken.praxis

✗ intent contract.summarize.broken

  E310  context budget 100.1% (contract 60, playbook 40, role 0.0, examples 0.1)
        Nothing can be dropped safely. Reduce a budget or decompose.

  E601  intent declares no success criteria
        You cannot ship a prompt you have not specified.

  E201  constraint[2] has no `because`
        Rules without rationale degrade when the model paraphrases them.

  E104  3 examples found, minimum 5 for a non-trivial output schema

  E501  example[3] violates ContractSummary — `risks[0].risk_level`
        is not in enum [low, medium, high] (got 'critical')

  W402  task statement contains 3 independent clauses (limit: 2)
        Consider `praxis decompose contract.summarize.broken`

  W801  constraint[3] repeats constraint on line 16

  5 error(s), 2 warning(s)
```

Every one of those is a paragraph from a published best-practices guide, converted into something a machine can hold you to.

`praxis compile` exits non-zero and refuses to emit until they are fixed.

---

## The deletion pass

The highest-leverage change to an accumulated prompt estate is **deletion, not addition**. Prompting written to push older models to be thorough, or to use tools aggressively, now makes current models over-eager. Prefill and `budget_tokens` return a 400 error.

Nobody can spot that by eye across two hundred prompts. A linter can.

```
$ python -m praxis lint examples/legacy.scaffolding.praxis

! intent repo.maintain

  W303  role contains anti-laziness prompting: "Be thorough"
  W603  autonomy is `act` but no `controls` block is declared
  W301  constraint[1] contains aggressive emphasis: "CRITICAL"
  W302  constraint[2] contains blanket tool default: "If in doubt"
  W303  constraint[3] contains anti-laziness prompting: "Be very thorough"
  W304  constraint[4] contains self-verification instruction: "verify your work"
  W306  constraint[5] contains prescriptive reasoning plan: "Follow these steps exactly"

  0 error(s), 7 warning(s)
```

Every line in that prompt was good practice when it was written. Compare `examples/legacy.scaffolding.praxis` with `examples/repo.maintain.praxis`: five constraints removed rather than rewritten, and what they were compensating for is now declared.

## Agentic controls

Long-running work fails in four documented ways: the model advises when it should act, takes irreversible actions, over-engineers, or games the tests. Declare the posture and the framework compiles the counter-instruction — instead of each engineer improvising it per prompt.

```praxis
controls {
  action      : implement       // or: advise
  destructive : guard
  complexity  : minimal
  tests       : authoritative
}
```

`W603` fires when an intent declares `autonomy: act` or `propose` without them.

---

## One source, many renderings

The same intent, compiled for two targets:

| | `claude-opus-5` | `llama-4` |
|---|---|---|
| Structure | XML tags | Markdown headers |
| Role | system only | system **and** restated in user turn |
| Reasoning | adaptive effort | explicit `<scratchpad>` instruction |
| Critical constraints | stated once | repeated at the end for recency |

Those are not preferences. They are published guidance per model family, encoded in [`praxis/targets.py`](praxis/targets.py) with the reason attached. When the guidance changes, that file changes — not two hundred of your intents.

```bash
python -m praxis targets     # see every decision and why
python -m praxis explain E201
```

---

## Rules

| Code | Rule |
|---|---|
| `E101` | An intent must state a task. |
| `E104` | Examples are required for a non-trivial output schema (3 minimum). |
| `E201` | Every constraint must carry a rationale. |
| `E302` | Every context slot must declare a budget. |
| `E310` | Context budget must not exceed 100%. |
| `E501` | Every example must satisfy its own output schema. |
| `E601` | An intent must declare success criteria. |
| `E701` | A declared output schema must resolve. |
| `E305` | Prefill and `budget_tokens` are removed on current models. |
| `W105` | More than five examples invites unintended pattern-matching. |
| `W203` | State what to do, not what not to do. |
| `W301` | Aggressive emphasis causes over-triggering. |
| `W302` | Blanket tool defaults cause over-triggering. |
| `W303` | Anti-laziness prompting makes current models over-eager. |
| `W304` | Self-verification instructions cause over-verification. |
| `W306` | Prescriptive step plans underperform general instruction. |
| `W402` | A task should do one thing. |
| `W602` | Criteria should include at least one critical. |
| `W603` | An acting intent should declare its agentic controls. |
| `W801` | Constraints should not repeat. |

Every rule maps to a published prompting practice. `W203` and the 3–5 example range come straight from Anthropic's [prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices), which is also the source for the `claude-opus-5` target table.

> Reading that document closely corrected four things in this repo — including a rule that was wrong, and a constraint in this project's own showcase example that violated published guidance. That is the argument for the project, made against the project.

---

## What this is not, yet

Praxis v0.1 is a **spike**. It compiles and it lints. It does not yet:

- run the intent against a model (`praxis run`)
- score against declared criteria (`praxis eval`)
- diff behaviour between two compiled versions (`praxis diff`)
- decompose an over-complex task (`praxis decompose`)
- install intents from a registry

And the central claim — that enforced structure produces measurably better prompts than a careful person with the documentation — **is not yet demonstrated.** It is testable, and the test is the next thing worth building. See the manifesto's *What we do not know yet*.

If it turns out to tie, we will say so publicly.

---

## Praxis is a layer, not a competitor

POML proved the notation. DSPy proved compilation. BAML proved typed interfaces. LangSmith, Braintrust and Langfuse are excellent at everything downstream. Praxis is the authoring spine above them, and it should be able to use any of them as a backend.

Nobody has to abandon their tools.

---

## Contributing

The framework is opinionated, so the interesting arguments are about the opinions. The most useful contributions right now:

1. **Target tables.** If you have measured evidence that a formatting decision in `targets.py` is wrong, that is the highest-value PR in the project.
2. **Lint rules.** A rule is only legitimate if you can cite the practice it enforces.
3. **Disagreement with the manifesto.** Open an issue. A framework nobody argues with is a framework nobody uses.

MIT licensed.
