# Prompt engineering is engineering in name only. We built the missing compiler.

*Praxis is an opinionated, open-source framework for prompt engineering. You author intent; it writes the prose, per model. It ships a linter and a compiler, has no dependencies, and its central claim is not yet proven — which is the honest place to start.*

Every frontier lab publishes a prompting guide. Anthropic's runs to roughly fifty thousand words, with separate advice per model and a migration section for when that advice changes. You are expected to read it, remember it, and apply it by hand — to every prompt, and to relearn it every time a model ships.

That is not an engineering discipline. It is oral tradition with a URL.

Look at what a prompt actually is and the reason becomes obvious: **a prompt is simultaneously source code and compiled output.** You hand-write the final artifact. You make every low-level formatting decision yourself — XML tags or Markdown headers, role in the system message or restated in the user turn, examples before the instructions or after — and you re-make all of them for every model, in every prompt, forever. We stopped hand-writing assembly per processor fifty years ago, not because compilers were pleasant, but because hand-authoring stops scaling the moment you have more targets than you can hold in your head. If you run Claude and GPT and an open model, you are already past that line.

Meanwhile the entire tooling ecosystem — versioning, tracing, evaluation, registries, observability — is *downstream of a prompt you already wrote*. Every one of those tools assumes you arrived with something that works. None of them help you write it.

Praxis is for the step everyone skipped.

## Author intent, not prose

In Praxis you don't write the sentences a model reads. You declare a typed **intent**: a role, a task, context slots with budgets, constraints that each carry a rationale, a typed output schema, a policy, success criteria, and examples. Here is the showcase example, in full:

```praxis
intent contract.summarize {

  role: @roles/legal-analyst        // defined once, org-wide, versioned

  task: "Summarize a commercial contract for a non-lawyer executive."

  context {
    contract : Document("the agreement under review")   budget: 40%
    playbook : Retrieval("negotiation-rules")           budget: 15%
  }

  constraints {
    - "Report only what the contract states, and route legal conclusions to counsel."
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

  criteria {
    - "every flagged risk cites a clause id"   weight: critical
    - "no legal conclusions stated"            weight: critical
  }

  examples: @examples/contract.summarize   min: 5
}
```

Nowhere in that file did you choose XML over Markdown. Nowhere did you decide what goes in the system message. You never wrote a sentence for a model to read. Then:

```bash
python -m praxis compile examples/contract.summarize.praxis -t claude
python -m praxis compile examples/contract.summarize.praxis -t gpt
python -m praxis compile examples/contract.summarize.praxis -t llama
```

One source, three renderings. For Claude the compiler emits XML structure, keeps the role in the system message, puts documents first, and adds a quote-grounding instruction. For Llama it emits Markdown headers, restates the role in the user turn, and repeats the critical constraints at the end for recency. Those are not preferences — they are published, sourced guidance per model family, encoded in one table (`praxis/targets.py`) with the reason attached. When the guidance changes, that file changes, not two hundred of your intents.

## The before and after

The argument for a compiler is easiest to see in what it refuses to compile. Here is the same intent written the way people actually write prompts — one blob, no criteria, a duplicated rule, a budget over 100%:

```praxis
intent contract.summarize.broken {

  role: @roles/legal-analyst

  task: "Summarize a commercial contract for an executive, flag every risk, and recommend a negotiation position."

  context {
    contract : Document("the agreement under review")   budget: 60%
    playbook : Retrieval("negotiation-rules")           budget: 40%
  }

  constraints {
    - "Never state a legal conclusion."
      because: "Readers act on summaries without counsel review."

    - "Be thorough and use good judgement."

    - "Never state a legal conclusion."
      because: "Readers act on summaries without counsel review."
  }

  output: ContractSummary
  policy { uncertainty: declare  autonomy: read-only }
  examples: @examples/contract.summarize.broken   min: 5
}
```

Lint it:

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

  E501  example[3] violates ContractSummary — risks[0].risk_level
        is not in enum [low, medium, high] (got 'critical')

  W402  task statement contains 3 independent clauses (limit: 2)

  W203  constraint[1] is phrased negatively: "Never state a legal conclusion."

  W801  constraint[3] repeats constraint on line 16
```

Every one of those is a paragraph from a published best-practices guide, converted into something a machine can hold you to. `praxis compile` exits non-zero and refuses to emit until they are fixed. That is the whole thesis in one command: **you cannot ship a prompt you have not specified.**

## The deletion pass

There is a second thing a linter catches that no human catches at scale. The highest-leverage change to an accumulated prompt estate is usually *deletion, not addition*. Prompting written to push older models to be thorough, or to use tools aggressively, now makes current models over-eager. Prefill and `budget_tokens` return a 400 error on current models. Nobody can spot that by eye across two hundred prompts. A linter can:

```
$ python -m praxis lint examples/legacy.scaffolding.praxis

  W303  role contains anti-laziness prompting: "Be thorough"
  W603  autonomy is `act` but no `controls` block is declared
  W301  constraint[1] contains aggressive emphasis: "CRITICAL"
  W302  constraint[2] contains blanket tool default: "If in doubt"
  W304  constraint[4] contains self-verification instruction: "verify your work"
  W306  constraint[5] contains prescriptive reasoning plan: "Follow these steps exactly"
```

Every line in that prompt was good practice when it was written. The repo ships the same intent after a deletion pass: five constraints removed rather than rewritten, and what they were compensating for is now declared as an agentic `controls` block that compiles to the published counter-instruction — instead of each engineer improvising it per prompt.

## What is honest to say about maturity

Praxis v0.1 is a spike. It compiles and it lints, with zero dependencies, on Python 3.10+. The full smoke suite passes and CI runs the linter and compiler across Python 3.10–3.13. That is the real extent of it. It does **not** yet:

- run the intent against a model (`praxis run`)
- score against declared criteria (`praxis eval`)
- diff behaviour between two compiled versions (`praxis diff`)
- decompose an over-complex task (`praxis decompose`)
- install intents from a registry

And the central claim — that enforced structure produces measurably better prompts than a careful person with the same documentation — **is not yet demonstrated.** It is testable, and the test is the next thing worth building: take one real intent, write it as Praxis source, compile it for three models, and measure it against the hand-written prompt it replaces, on data that matters to someone. If it ties, Praxis is a nicer text editor and we will say so publicly.

Two smaller things worth admitting in the same breath. The context-window figure is a single global constant, not per-target yet. And the per-model formatting table is both the moat and the treadmill: if it cannot be kept current at the pace models ship, the compiler is worse than a human who read the changelog. Of the three targets, only the Claude one is grounded in measured, published guidance; the GPT and Llama tables are marked *unverified* in `praxis targets`, assembled from general practice. A decision without provenance is folklore, and folklore is what the project exists to replace — so we label it rather than hide it.

Building against Anthropic's published guide corrected four things in the repo, including a lint rule that was simply wrong (it demanded five examples where the guidance says three to five) and a constraint in the project's own showcase example that violated published advice. That is the argument for the project, made against the project.

## A layer, not a competitor

POML proved the notation. DSPy proved compilation but needs a dataset before you can begin. BAML typed the boundary. LangSmith, Braintrust and Langfuse are excellent at everything downstream. Praxis is the authoring spine above them, and it should be able to use any of them as a backend. Nobody has to abandon their tools.

The framework is opinionated on purpose, which means the interesting arguments are about the opinions. If you have measured evidence that a formatting decision in the target table is wrong, that is the single most valuable contribution to the project. If you think a claim in the manifesto is wrong, open an issue — a framework nobody argues with is a framework nobody uses.

Read [the manifesto](../../MANIFESTO.md) for the full argument. The repo, the linter, and the three examples are the sixty-second version.

MIT licensed. Built by [WATR](https://watr.mx).
