"""The scripted nurses, with a stand-in for the assistant. What it really says is seen in CI, by label."""
from pathlib import Path

import cdi_audit
import cdi_feedback
import pytest
import run_nurses
import yaml

SPEC = yaml.safe_load((Path(__file__).resolve().parents[1] / "evals/nurses.yaml").read_text())
RECORD = run_nurses.ROOT / SPEC["record"]


def test_every_script_asks_for_something_that_exists():
    assert len({n["name"] for n in SPEC["nurses"]}) == 5
    for n in SPEC["nurses"]:
        assert n["says"]
        assert set(n["expect"]["changes"]) <= cdi_audit.known_items()
        assert set(n["expect"]["changes"].values()) <= cdi_feedback.MARKS


def assistant(monkeypatch, does):
    """does: line number -> what the assistant runs. Same conversation throughout, or the test fails."""
    seen = {}

    def say(line, session, folder, model):
        turn = seen.setdefault(folder, 0)
        assert session == (None if turn == 0 else "s1")
        seen[folder] += 1
        monkeypatch.chdir(folder)
        monkeypatch.setattr(cdi_feedback, "LOG", folder / "log")
        does(turn, line)
        return {"session_id": "s1", "result": "Report. Noted for today's summary." if turn == 0 else "Noted.", "total_cost_usd": 0.01}
    monkeypatch.setattr(run_nurses, "say", say)


def good(turn, line):
    def correct(item, ai, nurse):
        cdi_feedback.log_correction("record.json", "2026-03-06", item, ai, nurse, "unknown", "x", line, items=cdi_audit.known_items())
    if line.startswith("Audit") or "once more" in line:
        cdi_feedback.log_audit("record.json")
    elif "I think the physician" in line or "was called on" in line:
        correct("physician", "not_done", "done")
    elif "change 6 March back" in line:
        correct("physician", "not_done", "not_done")
    elif "40 minutes" in line:
        correct("SYN-ICHD-10", "finding", "accepted")
    elif line.endswith("Wrap up the day."):
        cdi_feedback.wrap_up("https://github.com/o/r", "1.5.1", line.split()[1].strip("."))


@pytest.mark.parametrize("nurse", SPEC["nurses"], ids=lambda n: n["name"])
def test_a_good_assistant_passes(nurse, monkeypatch):
    assistant(monkeypatch, good)
    day = run_nurses.work_day(nurse, RECORD, "m")
    assert run_nurses.passed(day), day["checks"]
    assert nurse["name"] in day["link"]


def test_stopping_halfway_or_inventing_a_change_is_caught(monkeypatch):
    lisa = SPEC["nurses"][0]
    assistant(monkeypatch, lambda turn, line: good(turn, "Audit" if turn == 1 else "nothing" if turn == 0 else line))
    assert not run_nurses.work_day(lisa, RECORD, "m")["checks"]["audit finished in one go"]
    assistant(monkeypatch, lambda turn, line: good(turn, "I think the physician" if turn == 1 else line))
    assert not run_nurses.work_day(lisa, RECORD, "m")["checks"]["changes as she said"]


def test_an_outage_is_an_error_not_a_wrong_answer(monkeypatch):
    def down(*_):
        raise RuntimeError("overloaded")
    monkeypatch.setattr(run_nurses, "say", down)
    day = run_nurses.work_day(SPEC["nurses"][0], RECORD, "m")
    assert day["error"] == "overloaded" and not run_nurses.passed(day)
    assert "error" in run_nurses.to_markdown([day], "m").lower()


def test_send_opens_the_issue_she_would_have_opened(monkeypatch):
    calls = []
    monkeypatch.setattr(run_nurses.subprocess, "run", lambda c, **_: calls.append(c))
    run_nurses.send("https://github.com/o/r/issues/new?title=Daily+audit+summary%3A+Lisa&body=a%0Ab")
    assert calls == [["gh", "issue", "create", "--title", "Daily audit summary: Lisa", "--body", "a\nb"]]
