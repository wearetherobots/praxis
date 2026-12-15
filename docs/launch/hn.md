# Show HN + Reddit launch kit — Praxis

**What we're driving to:** the public GitHub repo, to collect stars, issues, and —
above all — the one argument that matters: *does enforced structure beat a careful
human with the docs?* Praxis is a framework, not a hosted thing, so the "try it"
is `git clone` (or a `pip install` once the package name is settled — see GATE).

**Hook:** *Prompt engineering is engineering in name only — no linter, no compiler.
So I built one: you author a typed intent, it compiles the prose per model.*

---

## 0. GATE — do NOT post until all of these are true

This kit is written; firing it is blocked on decisions and mechanics that are Ed's call.

- [ ] **Repo is public and the owner is decided.** *(Ed decides.)* The manifesto
      deliberately uses a neutral, project-first voice. Options considered:
      - `watr-inc` / `wearetherobots` (WATR orgs) — ties it to the company; slightly
        contradicts the neutral-project voice.
      - `edbror` (personal) — fine, reads as a personal project.
      - a **dedicated org** (e.g. `praxis-lang` or similar) — most coherent with the
        neutral voice, most work to set up.
      PUBLISH.md flags this same tension. **Pick one before anything else — every
      link in every post below depends on it.**

- [ ] **Install command is fixed and actually works.** This is the sharpest trap.
      - `pyproject.toml` distribution name is **`praxis-prompt`** (verified FREE on
        PyPI: 404).
      - The bare name **`praxis` is already TAKEN** on PyPI by an unrelated package.
      - The import name and CLI are both **`praxis`** (`python -m praxis`, `praxis` script).
      So: **`pip install praxis` would install the WRONG package.** Do not put that
      in any post. Two safe options:
      1. **Don't publish to PyPI yet.** Use the README's `git clone <repo> && cd praxis`
         + `python -m praxis ...` in every post. Zero ambiguity, no failing install.
      2. **Publish to PyPI as `praxis-prompt`** (see below), then the line is
         `pip install praxis-prompt` — but usage is still `python -m praxis` / `praxis`.
         Flag the name split in the README first, or people will `pip install praxis`
         and file confused issues.
      Also update the README quick start: it currently reads literally `git clone <repo>`
      — replace `<repo>` with the real URL.

- [ ] **PyPI publish (optional, only if going route 2).** Steps, summarized from
      the repo state (there is no automated release workflow yet — it's manual):
      1. `python -m pip install --upgrade build twine`
      2. `python -m build`  → produces `dist/praxis_prompt-0.1.0-*.whl` + `.tar.gz`
      3. `python -m twine check dist/*`
      4. Test install first: `python -m twine upload --repository testpypi dist/*`,
         then `pip install -i https://test.pypi.org/simple/ praxis-prompt` in a clean venv.
      5. Real upload: `python -m twine upload dist/*` (needs a PyPI account + API token).
      Bump `version` in `pyproject.toml` past `0.1.0` if you want the tag to mean
      something; the CHANGELOG currently lists 0.1.0 / 0.1.1 / 0.2.0 all as *unreleased*.

- [ ] **CI is green on the public repo.** The workflow (`.github/workflows/ci.yml`)
      runs the smoke suite + lint/compile gates across Python 3.10–3.13 on every push
      and PR. Confirm the first push goes green before posting. *(Local note: on a dev
      box where some pip package has polluted site-packages with a top-level `tests`
      module, `python -m tests.test_smoke` can be shadowed and fail to import — that's
      a local-env quirk, not a repo bug. Clean CI is unaffected; all 14 tests pass there.)*

- [ ] **Remove or keep PUBLISH.md deliberately.** It's a process note in Spanish that
      says "delete once published." Either delete it before the repo goes public or
      leave it knowingly — but don't let a viewer's first impression be an internal TODO.

- [ ] **Account hygiene (Reddit).** Post from an account with real history/karma. A
      fresh account dropping a GitHub link is auto-removed in most of these subs.

- [ ] **Be online for the 2 hours after each post.** The first hour of comments
      decides everything. Answer fast, humble, technical. This audience is skeptical
      of anything AI-adjacent — earn it.

---

## 1. Cadence — stagger, don't blast

Same link to many communities in one hour = spam-flagged. Spread it, write each fresh.

| Day | Where | Why this order |
|-----|-------|----------------|
| **Day 1** | **Hacker News** (Show HN) | Highest-signal, most skeptical. Lead here — if it lands, everything else is warmer. Post ~14:00–16:00 UTC on a weekday. |
| **Day 2** | **r/PromptEngineering** | Exact-fit audience. They'll argue the opinions, which is the point. |
| **Day 3** | **r/LocalLLaMA** | Technical, cares about the open-model target and cross-model portability. Post after HN/PromptEng answers are polished. |
| **Day 4** | **r/LLMDevs** + **r/MachineLearning** *(as a project, weekend "what I built")* | Broader dev/ML crowd. r/MachineLearning is strict — frame as a tool/discussion, not a paper. |
| **Day 5** | **lobste.rs** *(if you have an invite)* + **dev.to / lm.dev cross-post of the blog** | Long-tail; the blog post does the work here. |

Skip low-fit or hostile-to-self-promo venues (r/artificial tends to bikeshed "is this AGI"). Never crosspost identical bodies — the spam filter and mods both catch duplicates.

---

## 2. The posts

### Hacker News — Day 1

**Title:** `Show HN: Praxis – a linter and compiler for prompts, because prompt engineering isn't`

*(Alt titles if that's too long: `Show HN: Praxis – you author a typed intent, it compiles the prompt per model` / `Show HN: Praxis – a compiler for prompts (author intent, not prose)`)*

**URL:** `<LINK_REPO>`

**First comment (post immediately, as the author):**
> Author here. The itch: every lab publishes a 50k-word prompting guide with per-model advice and a migration section, and you're expected to apply all of it by hand, to every prompt, and relearn it each time a model ships. That's not a discipline — it's oral tradition with a URL.
>
> The framing that made it click for me: a prompt is *simultaneously source code and compiled output*. You hand-write the final artifact and re-make every formatting decision (XML vs Markdown, role in system vs restated, docs first vs last) for every model, forever. So Praxis splits them: you write a typed **intent** (`.praxis`), and it compiles the prose per target from one sourced table of decisions. Same intent → XML for Claude, Markdown + restated constraints for Llama.
>
> Two things fall out that don't exist for prompts today: a **linter** that refuses to compile an intent with no success criteria, a constraint with no rationale, or a context budget over 100%; and a **deletion pass** that flags stale prompting which now hurts (anti-laziness "be thorough", "CRITICAL", prefill/`budget_tokens` that 400 on current models) — the stuff nobody catches by eye across 200 prompts.
>
> Honest status, up front: it's a v0.1 spike. It compiles and lints, zero deps, Python 3.10+. It does **not** yet run the prompt, eval, or diff. And the central claim — that enforced structure beats a careful person with the same docs — **is not demonstrated.** It's testable and it's the next thing I want to build; if it ties, I'll say so. Reading Anthropic's guide closely while building this corrected four things in the repo, including a lint rule that was flat wrong.
>
> What I most want argued: the per-model target table (only the Claude row is grounded in measured guidance; GPT/Llama are marked *unverified*), and whether the whole premise holds. It's MIT, and the manifesto is written to be disagreed with.

---

### r/PromptEngineering — Day 2

**Title:** I built a linter and compiler for prompts — you author a typed intent, it writes the prose per model (open source)

**Body:**
> We all read the same 50k-word prompting guides and apply them by hand, to every prompt, re-learning them each time a model ships. I got tired of that being called engineering when there's no linter, no compiler, no canonical structure — so I built one.
>
> It's called **Praxis**. Instead of writing the sentences a model reads, you declare a typed **intent**: role, task, context slots with budgets, constraints that each *require* a rationale, a typed output schema, success criteria, examples. Then it compiles the prose per target — XML structure + role-in-system for Claude, Markdown + restated constraints for an open model — from a single table of published, sourced decisions. You never choose tags vs headers.
>
> The part this sub will appreciate: it **refuses**. No success criteria → won't compile. Constraint with no `because` → error. Context budget over 100% → error. And a "deletion pass" that flags prompting which was good practice two years ago and now backfires (anti-laziness nudges making models over-eager, prefill that 400s).
>
> Straight up: v0.1, zero deps, Python 3.10+. It compiles and lints — no `run`/`eval`/`diff` yet. And the big claim (structure beats a careful human with the docs) is **not proven yet** — that measurement is the next step, and it's in the README as an open question. I'd rather this crowd attack the opinions before I put numbers on them.
>
> Repo + the manifesto (written to be argued with): `<LINK_REPO>`

---

### r/LocalLLaMA — Day 3

**Title:** A prompt compiler with a cross-model target table — one typed source, compiles to XML for Claude or Markdown for open models (and the open-model row needs your measurements)

**Body:**
> **What it is:** you write a typed **intent** in a `.praxis` file (role, task, context budgets, constraints-with-rationale, output schema, success criteria) and it compiles the actual prompt *per model*. One source → XML-structured with the role in the system message for Claude; Markdown-structured with the role restated in the user turn and critical constraints repeated at the end for an open model like Llama. Those aren't my preferences — they're a table of formatting decisions with the provenance attached, so when guidance changes, one file changes instead of every prompt.
>
> A linter enforces the boring discipline (no success criteria = won't compile; budget over 100% = error) and does a **deletion pass** for stale scaffolding that now hurts current models.
>
> **Why I'm posting it here specifically:** the bet the whole project rests on is that *no lab will ever ship a compiler that optimizes for a competitor's model* — cross-model is the one lane that stays open. But right now only the Claude target is grounded in measured, published guidance; the **Llama/open-model row is marked `unverified`** — assembled from general practice, not measurement. If you have measured evidence that a formatting decision for an open model is wrong, that's the single highest-value contribution to the project.
>
> Honest status: v0.1 spike, zero deps, Python 3.10+, compiles + lints only (no `run`/`eval` yet), and the central "structure beats a careful human" claim is not demonstrated. MIT. Repo: `<LINK_REPO>`
>
> Two questions for this crowd: (1) which per-model formatting decisions do you already *know* differ for open weights vs the hosted frontier models? (2) is the notation something you'd actually author in, or does it need to build on POML?

---

### r/LLMDevs / r/MachineLearning — Day 4 (frame as "what I built", tool + discussion)

**Title:** Praxis: an opinionated open-source framework that treats a prompt as a build artifact — author intent, compile the prose per model

**Body:**
> Premise: a prompt is simultaneously source code and compiled output, and that conflation is the root of the mess. Praxis splits them. You author a typed **intent** (role, task, context budgets, constraints with mandatory rationale, typed output schema, success criteria, examples); a compiler emits the model-specific prose from a sourced per-target table; a linter refuses to compile anything unspecified (no success criteria, budget > 100%, constraint without rationale) and flags stale prompting that now degrades current models.
>
> It's a layer, not a competitor: POML proved the notation, DSPy proved compilation (but needs a dataset first), BAML typed the boundary, LangSmith/Braintrust/Langfuse own everything downstream. Praxis is the authoring spine above them and can use them as backends.
>
> Deliberately honest about maturity: v0.1, zero deps, compiles + lints only, and the central empirical claim — enforced structure beats a careful human with the same docs — is **untested**. The manifesto lists exactly what's unproven. MIT, opinions meant to be argued with. `<LINK_REPO>`

---

## 3. Comment kit — anticipate and seed

**"How is this different from DSPy / POML / BAML?"** → Layered, not competing. POML is notation with a styling knob but enforces nothing and doesn't know what to set the knob to. DSPy optimizes what you already specified and needs a dataset before you can begin — it doesn't help you *specify*. BAML types the I/O boundary, not the prompt's internal structure. Praxis is the authoring step above all of them, and can emit to POML or use DSPy as an optimizer.

**"Does the compiled prompt actually beat a hand-written one?"** → Unknown, and I won't pretend otherwise — it's the central claim and it's not demonstrated. The test is concrete: one real intent, compiled for three models, measured against the hand-written prompt it replaces, on data that matters. If it ties, Praxis is a nicer text editor and I'll say so publicly. That honesty is in the README, not buried.

**"The per-model table will rot the moment models change."** → Correct, and that's the stated risk (it's both the moat and the treadmill). The design bet is that one table is far cheaper to keep current than 200 hand-written prompts, and that a decision with provenance beats folklore. Only the Claude row is currently measured; the rest are labeled `unverified` on purpose.

**"Isn't losing control of the exact wording a dealbreaker?"** → There's a raw escape hatch, and it's deliberately ugly — available, unmistakable, never the path of least resistance (same spirit as `DB::raw`). ORMs faced this exact objection and mostly won, but the escape hatch was load-bearing the whole decade.

**"Is it just for Claude?"** → No — three targets ship (Claude, GPT, Llama), and cross-model is the whole point. But be honest in the thread: only Claude is grounded in measured guidance right now.

**"Why a new DSL instead of building on POML?"** → Genuinely unsettled — the manifesto says we lean toward building on POML and aren't certain. If you have a strong view, that's a real open design question, not a settled one.

**"How do I install it?"** → *(Depends on the GATE decision — use the one that's true at post time.)* Either: "It's `git clone <LINK_REPO> && cd praxis`, then `python -m praxis lint examples/...` — zero dependencies, Python 3.10+." OR, if published: "`pip install praxis-prompt`, then the CLI is `praxis` / `python -m praxis`." **Never** tell anyone to `pip install praxis` — that's a different, unrelated package.

**Don't:** oversell, call it a product, or argue defensively. "It's an opinionated spike, here's what's proven and what isn't, tell me where it's wrong" wins this audience.

---

## 4. After posting

- Save every substantive objection — it's free product feedback and the raw material for the next post and the CONTRIBUTING priorities (target corrections > lint rules > manifesto disagreement).
- If someone brings *measured* evidence a target is wrong, treat it as gold: it's literally the highest-value contribution the project asks for. Point them at the target-correction issue template.
- If HN or one sub pops, a week-later "what I learned shipping an opinionated prompt framework" meta-post often outperforms the original.

---

*Placeholders to fill before firing: `<LINK_REPO>` (owner TBD), the install line (GATE decision), and each sub's current self-promo rules (verify day-of).*
