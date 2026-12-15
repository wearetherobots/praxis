# Contributing to Praxis

Praxis is opinionated, so the interesting arguments are about the opinions. Disagreement is the fastest path to a framework worth using.

## The three contributions that matter most right now

### 1. Target corrections — highest value

`praxis/targets.py` encodes formatting decisions per model family. Every one of them is a claim about how a model behaves, and every claim can be wrong.

**If you have measured evidence that a decision is wrong, that is the most valuable PR in this project.**

Open a [target correction issue](.github/ISSUE_TEMPLATE/target-correction.md) with:

- the target and the specific field (`structure`, `documents`, `restate_constraints`, …)
- what the current value is and what it should be
- **how you measured it** — task, sample size, metric, result

We will not accept target changes on intuition. The whole premise is that these decisions become empirical rather than folkloric. A PR that changes a target without evidence makes Praxis worse than the documentation it replaces.

### 2. Lint rules

A rule is legitimate only if you can cite the practice it enforces. Every rule in `praxis/lint.py` maps to a published prompting guideline.

A good rule proposal states:

- the practice, and where it is published
- the failure mode when it is violated
- why it is checkable statically, without calling a model
- whether it is an error or a warning, and why

Rules that produce false positives on reasonable prompts are worse than no rule. We learned this on day one: the first context-budget heuristic rejected the project's own example.

### 3. Disagreement with the manifesto

[`MANIFESTO.md`](MANIFESTO.md) makes falsifiable claims, including one that could sink the project — that enforced structure produces measurably better prompts than a careful person with the documentation.

If you think a claim is wrong, open an issue. If you have data, open an issue with the data.

## What we are not looking for yet

- New targets before the existing three are validated
- Configuration options — one structure, not configurable, is a design decision
- Integrations with runtimes or providers before `praxis eval` exists
- Syntax bikeshedding without a concrete failure it prevents

## Development

No dependencies. Python 3.10+.

```bash
git clone https://github.com/wearetherobots/praxis.git && cd praxis
python -m tests.test_smoke        # or: pytest
python -m praxis lint examples/contract.summarize.praxis
```

Before opening a PR:

```bash
python -m tests.test_smoke
python -m praxis lint examples/contract.summarize.praxis        # must be clean
python -m praxis lint examples/contract.summarize.broken.praxis # must fail
```

The broken example is a fixture: it must keep failing, with the same rules. If your change makes it pass, you removed a rule's teeth.

## Style

- Standard library only in `praxis/`. Dependencies need a strong argument.
- Every lint rule carries a `detail` explaining *why*, not just *what*.
- Every target field carries a note explaining the evidence behind it.
- Error messages are the user interface. Write them like documentation.

## Licence

MIT. By contributing you agree your contributions are licensed under it.
