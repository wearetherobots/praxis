"""Smoke tests. Run: python -m tests.test_smoke  (or pytest)"""

from pathlib import Path

from praxis import compile_intent, lint, load, resolve

ROOT = Path(__file__).resolve().parent.parent
GOOD = ROOT / "examples" / "contract.summarize.praxis"
BAD = ROOT / "examples" / "contract.summarize.broken.praxis"
LEGACY = ROOT / "examples" / "legacy.scaffolding.praxis"
MODERN = ROOT / "examples" / "repo.maintain.praxis"


def test_good_intent_parses_fully():
    i = load(GOOD)
    assert i.name == "contract.summarize"
    assert i.role and "legal analyst" in i.role.text
    assert len(i.context) == 2
    assert len(i.constraints) == 3
    assert all(c.because for c in i.constraints)
    assert len(i.criteria) == 3
    assert i.policy.autonomy == "read-only"
    assert i.schema is not None
    assert len(i.example_data) == 5


def test_good_intent_is_clean():
    assert lint(load(GOOD)) == []


def test_broken_intent_fires_expected_rules():
    codes = {f.code for f in lint(load(BAD))}
    for expected in {"E310", "E601", "E201", "E104", "E501", "W402", "W801"}:
        assert expected in codes, f"{expected} did not fire"


def test_targets_render_differently():
    i = load(GOOD)
    claude = compile_intent(i, resolve("claude"))
    llama = compile_intent(i, resolve("llama"))

    assert "<constraints>" in claude.user
    assert "<constraints>" not in llama.user
    assert "## Constraints" in llama.user
    # llama restates the role and repeats critical constraints
    assert "## Role" in llama.user
    assert "## Reminder" in llama.user
    assert "Reminder" not in claude.user
    assert claude.user != llama.user


def test_role_stays_out_of_user_turn_for_claude():
    i = load(GOOD)
    claude = compile_intent(i, resolve("claude"))
    assert "legal analyst" in claude.system
    assert "<role>" not in claude.user


def test_negative_phrasing_is_flagged():
    """Published guidance: tell the model what to do, not what not to do."""
    codes = {(f.code, f.line) for f in lint(load(BAD))}
    assert any(c == "W203" for c, _ in codes)
    # ...and the specified example must not trip it
    assert not any(f.code == "W203" for f in lint(load(GOOD)))


def test_documents_use_the_published_nesting():
    claude = compile_intent(load(GOOD), resolve("claude"))
    for tag in ("<documents>", "<document index=", "<source>", "<document_content>"):
        assert tag in claude.user, f"missing {tag}"


def test_quote_grounding_emitted_when_documents_present():
    claude = compile_intent(load(GOOD), resolve("claude"))
    assert "<grounding>" in claude.user


def test_example_count_respects_published_range():
    from praxis.lint import EXAMPLES_MAX, EXAMPLES_MIN

    assert (EXAMPLES_MIN, EXAMPLES_MAX) == (3, 5)
    assert len(load(GOOD).example_data) <= EXAMPLES_MAX


def test_stale_scaffolding_is_detected():
    """The deletion pass: patterns that were good practice and now hurt."""
    codes = {f.code for f in lint(load(LEGACY))}
    for expected in {"W301", "W302", "W303", "W304", "W306", "W603"}:
        assert expected in codes, f"{expected} did not fire on legacy scaffolding"


def test_modernised_intent_is_clean():
    assert lint(load(MODERN)) == []


def test_controls_compile_to_published_blocks():
    i = load(MODERN)
    assert i.controls.declared()
    system = compile_intent(i, resolve("claude")).system
    for tag in (
        "default_to_action",
        "guard_destructive_actions",
        "avoid_over_engineering",
        "tests_verify_they_do_not_define",
    ):
        assert tag in system, f"missing control block {tag}"


def test_acting_intent_without_controls_is_flagged():
    codes = {f.code for f in lint(load(LEGACY))}
    assert "W603" in codes


def test_verified_targets_carry_a_source():
    assert resolve("claude").sources, "the claude target must cite its provenance"


if __name__ == "__main__":
    passed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"  ok  {name}")
            passed += 1
    print(f"\n{passed} passed")
