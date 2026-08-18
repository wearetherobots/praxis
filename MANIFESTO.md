# Praxis

**An opinionated framework for prompt engineering.**

*Theory enforced as practice.*

---

## Prompt engineering is engineering in name only.

There is no standard structure. No canonical format — Markdown, JSON, XML, nobody has decided. No principled rule for what belongs in the system message versus the human message. No linter, no type checker, no compiler, no build step.

What we have instead is a growing library of excellent documentation. Every frontier lab publishes a best-practices guide: be clear and direct, add context, use examples, structure with XML tags, assign a role, chain complex prompts, set autonomy bounds, manage state across context windows. Anthropic's runs to roughly fifty thousand words, with separate guidance per model and a migration section for when the guidance changes.

You are expected to read it. Remember it. Apply it by hand, to every prompt. And relearn it every time a model ships.

That is not an engineering discipline. That is oral tradition with a URL.

Meanwhile the entire tooling ecosystem — versioning, tracing, evaluation, registries, observability — is **downstream of a prompt you have already written**. Every one of those tools assumes you arrived with something that works. None of them help you write it.

Praxis is for the step everyone skipped.

---

## The diagnosis

**A prompt is simultaneously source code and compiled output.**

That is the whole disease. You hand-write the final artifact. You make every low-level formatting decision yourself — tags or headers, system or human, examples before instructions or after — and you re-make all of them for every model, in every prompt, forever.

No other engineering discipline does this. We stopped hand-writing assembly per processor fifty years ago, and not because compilers were more pleasant. We stopped because hand-authoring stops scaling the moment you have more targets than you can hold in your head.

If you run Claude and GPT and an open model, you are already past that line.

---

## What we believe

**1. A prompt is a build artifact, not source code.**
You should author intent. The toolchain should author prose. What you commit and what the model receives are different things, and conflating them is the root of every problem below.

**2. Structure is not formatting.**
A role, a task, a constraint, an example, an output contract and a refusal policy are *different kinds of things*. Today they are undifferentiated prose in one blob, which is why no tool can reason about them. Give them types and everything else becomes possible.

**3. If you cannot say what "correct" means, you do not have a prompt. You have a wish.**
Success criteria are not a testing concern to be added later. They are part of the definition. Praxis will not compile an intent that lacks them.

**4. Best practices belong in the compiler, not in your memory.**
"Use XML tags" is not wisdom. It is a target-specific formatting decision with published empirical backing. It belongs in a lookup table that a machine consults, alongside the fact that Markdown is safer for models with less XML in their instruction tuning. When the guidance changes, the table changes — not two hundred of your prompts.

**5. Portability is a property of intent, never of prose.**
A prompt string is the least portable artifact in software. A declared intent with a contract and examples compiles anywhere. This is what makes a shared ecosystem possible: packages ship the recipe, not the dish.

**6. The framework should refuse.**
An opinionated framework earns its name by saying no. Praxis fails builds. A constraint with no rationale, an example that violates its own schema, a task doing four things at once, a context budget over 100% — these are errors, not style preferences.

**7. Escape hatches must exist, and must be ugly.**
Sometimes you need the exact words. Praxis gives you a raw block. It is deliberately conspicuous, the same way `DB::raw` is conspicuous — available, unmistakable, and never the path of least resistance.

---

## What authoring feels like

```praxis
intent contract.summarize {

  role: @roles/legal-analyst        // defined once, org-wide, versioned

  task: "Summarize a commercial contract for a non-lawyer executive."

  context {
    contract  : Document                        budget: 40%
    playbook  : Retrieval("negotiation-rules")  budget: 15%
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
    - "every flagged risk cites a clause id"        weight: critical
    - "no legal conclusions stated"                 weight: critical
    - "executive can act without reading contract"  weight: high
  }

  examples: @examples/contract.summarize   min: 5
}
```

Nowhere in that file did you decide between XML and Markdown. Nowhere did you decide what goes in the system message. You never wrote a sentence of prose for a model to read.

```
$ praxis compile --target claude-opus-5     → XML-structured, role in system, docs first
$ praxis compile --target llama-4           → Markdown-structured, constraints restated
```

One source. Many renderings. Each one built from published, measured guidance for that target.

---

## A framework's philosophy is clearest in what it refuses to compile

```
✗ intent contract.summarize

  E201  constraint[2] has no `because`
        Rules without rationale degrade when the model paraphrases them.

  E104  0 examples found — minimum 5 for a non-trivial output schema

  E310  context budget 108% (contract 40 + playbook 15 + role 8 + examples 45)
        Nothing can be dropped safely. Reduce a budget or decompose.

  W402  task statement contains 3 independent clauses (limit: 2)
        Consider `praxis decompose contract.summarize`

  E501  example[3] violates ContractSummary — `risk_level` is not in enum
```

Every one of those errors is a paragraph from a best-practices document, converted into something a machine can hold you to.

---

## What Praxis enforces

| The documentation says | Praxis enforces |
|---|---|
| Be clear and direct | Typed slots. You cannot write a blob. Vagueness surfaces as an empty field, not as a bad answer three weeks later. |
| Add context, explain why | Every constraint requires a rationale. |
| Use examples effectively | Examples required, and type-checked against their own schema. |
| Structure with XML tags | Never authored. Compiler target. |
| Give the model a role | Roles are importable modules, defined once, not retyped across forty prompts. |
| Put long documents first | The context assembler owns ordering and budget. |
| Chain complex prompts | Complexity budget enforced at lint. Past the threshold, you must decompose. |
| Set autonomy bounds | A declared policy field with safe defaults. |
| Migration considerations | `praxis upgrade --target sonnet-5` — a codemod, not a reading assignment. |

---

## What Praxis refuses

- **No free-text prompts.** The escape hatch exists and is ugly on purpose.
- **One structure.** Not configurable. Arguing about it is not a feature.
- **No intent without success criteria.** `make:intent` generates the criteria file; compile fails without it.
- **No untyped examples.**
- **No hand-authored model-specific formatting.** Ever.
- **No configuration where a convention will do.**

---

## Praxis is not a competitor to what exists. It is the layer above it.

- **POML** proved the notation. It is markup with a styling layer — and it stops there. It gives you a knob; it does not know what to set it to, and it enforces nothing.
- **DSPy** proved compilation. It optimizes what you already specified, and it requires a dataset before you can begin. It does not help you specify.
- **BAML** proved typed interfaces. It types the boundary, not the prompt.
- **LangSmith, Braintrust, Langfuse** are prompt-ops. All excellent. All downstream.
- **Tessl** proved there is appetite for a registry. Its packages ship prompt files, so portability remains unsolved.

Praxis can use any of them as a backend. DSPy as an optimizer. Langfuse for traces. POML as an emission target. **We are not asking anyone to abandon their tools. We are asking what happens when the authoring step finally has a spine.**

---

## What we do not know yet

A manifesto that only makes claims is marketing. Here is what is genuinely unproven:

**1. Whether enforced structure beats a careful human with the docs.** This is the central claim and it is not yet demonstrated. It is testable: same task, same people, Praxis versus documentation, measured on real data. If it ties, Praxis is a nicer text editor and should not exist.

**2. Whether the per-model formatting table can be maintained at the pace models ship.** This is both the moat and the treadmill. If it cannot be kept current, the compiler is worse than a human who read the changelog.

**3. Whether developers will accept losing control of exact wording.** ORMs faced this and mostly won, but "mostly" took a decade and the escape hatch was load-bearing the whole time.

**4. Whether the substrate should be a new language or a layer on POML.** We lean toward building on POML. We are not certain.

**5. Whether the frontier labs make this irrelevant.** They ship capability modules and tool standards, free, with better model access than we will ever have. Our bet is narrow and specific: **no lab will ever build a compiler that optimizes for a competitor's model.** Cross-model is the one lane that stays open.

---

## Where to start

The first thing worth building is not the registry and not the optimizer. It is the smallest honest experiment:

**Take one real intent. Write it as Praxis source. Compile it for three models. Measure it against the hand-written prompt it replaces, on data that matters to someone.**

If the compiled versions win, there is a category here. If they tie, we learned something cheaply and we say so publicly.

---

## The philosophy, in one line

> **You cannot ship a prompt you have not specified.**

Laravel did not teach anyone good practice. It made bad practice inconvenient. You do not choose dependency injection — the container makes it the path of least resistance. You do not remember to validate — the framework makes validation the shape of the thing.

Praxis makes the good prompt the easy prompt, and the unspecified prompt impossible to build.

---

*Praxis is an open-source project. It is early, it is opinionated, and the claims above are meant to be argued with. Disagreement is the fastest path to a framework worth using.*
