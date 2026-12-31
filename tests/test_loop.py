"""From rulings to one issue. Which side the nurse is on decides where to look."""
import pytest
from count_rulings import issue, pattern, wait
from scripted_nurse import rule


def row(n, side="reviewer", at="2026-04-10T10:00:00", why="Not said what."):
    return {"record": f"R{n}", "treatment": "2026-04-08", "item": "response", "sided_with": side, "at": at, "nurse": "not_done", "nurse_why": why,
            "worker": "done", "reviewer": "not_done", "version": "abc", "simulated": "true"}


@pytest.mark.parametrize(("sides", "expected"), [
    (["reviewer"] * 2, None),
    (["reviewer"] * 3, "reviewer"),
    (["reviewer", "worker", "reviewer"], "reviewer"),
    (["neither"] * 4, "neither"),
    (["worker", "worker", "reviewer", "reviewer"], "split")])
def test_when_single_rulings_become_a_pattern(sides, expected):
    assert pattern([row(n, s) for n, s in enumerate(sides)]) == expected


def test_the_same_case_counts_once_with_its_last_ruling():
    assert pattern([row(1), row(1), row(1)]) is None
    assert pattern([row(1, "worker"), row(1, at="2026-04-11T10:00:00"), row(2), row(3)]) == "reviewer"


def test_the_issue_says_where_to_look_and_that_it_is_simulated():
    title, body = issue("response", "reviewer", [row(n, why="Which `one`?\n| @someone") for n in range(3)])
    assert title == "Pattern: First response, 3 rulings"
    assert "audit-worker.md" in body and "Simulated" in body
    assert "`Which 'one'? / @someone`" in body   # her words stay words: no table breaks, no mentions


def test_the_scripted_nurse_rules_only_on_what_she_knows():
    vague = {"item": "response", "log": [{"minute": 90, "bp": "86/50", "note": "Usual measures taken."}]}
    assert rule(vague)["mark"] == "not_done"
    assert rule({**vague, "item": "cause"}) is None
    assert rule({**vague, "log": [{"minute": 90, "bp": "86/50", "note": "200 ml saline."}]}) is None


def test_counting_waits_for_late_rulings_and_never_counts_half():
    arriving = iter([0, 2, 4])
    wait(lambda: next(arriving), 4, pause=lambda _: None)
    with pytest.raises(SystemExit, match="Only 2 of 4"):
        wait(lambda: 2, 4, pause=lambda _: None)
