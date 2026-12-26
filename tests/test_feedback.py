"""The way back: a correction, the daily summary, one row, one issue."""
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import cdi_audit
import cdi_feedback
import intake_feedback
import pytest

RECORD = {"record_id": "R", "patient": {"synthetic_patient_id": "PT-SYN-2071"}, "clinical_treatments": []}
ITEMS = cdi_audit.known_items()


@pytest.fixture
def record(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cdi_feedback, "LOG", tmp_path / "log")
    (tmp_path / "secret-name.json").write_text(json.dumps(RECORD))
    return "secret-name.json"


def correct(record, ai="not_done", nurse="done", reason="She called, and wrote it in the handoff", kind="ai_error", item="physician"):
    return cdi_feedback.log_correction(record, "2026-03-06", item, ai, nurse, kind, reason, "my exact words", items=ITEMS)


def arrives(link):
    """What GitHub hands to the workflow after she presses Create."""
    return parse_qs(urlparse(link).query)["body"][0]


def test_a_correction_travels_from_her_chat_to_an_issue(record, tmp_path):
    cdi_feedback.log_audit(record)
    correct(record)
    out = cdi_feedback.wrap_up("https://github.com/o/r", "1.5.0", "Lisa")
    for private in ("secret-name", "my exact words", "2026-03-06", "PT-SYN"):
        assert private not in arrives(out["link"])
    s = intake_feedback.parse(arrives(out["link"]))
    table = tmp_path / "feedback/daily.csv"
    assert intake_feedback.add_row(table, s)
    assert not intake_feedback.add_row(table, s), "the same summary counts once"
    header, row = table.read_text().splitlines()
    assert header.startswith("date,nurse,records_audited,records_changed,marks_changed") and ",Lisa,1,1,1,1.5.0," in row
    title, text = intake_feedback.correction_issue(s["corrections"][0], s, "7")
    assert title == "Lisa corrected physician: AI said not_done, she said done"
    assert "She called" in text


def test_a_quiet_day_is_a_row_and_no_issue(record):
    cdi_feedback.log_audit(record)
    s = intake_feedback.parse(arrives(cdi_feedback.wrap_up("https://github.com/o/r", "1.5.0")["link"]))
    assert (s["audits"], s["changed"], s["corrections"]) == (1, 0, [])


def test_wrapping_up_twice_never_counts_twice(record):
    cdi_feedback.log_audit(record)
    first = cdi_feedback.wrap_up("https://github.com/o/r", "1.5.0")
    assert cdi_feedback.wrap_up("https://github.com/o/r", "1.5.0") == first


def test_her_last_word_counts_and_a_change_taken_back_is_none(record):
    cdi_feedback.log_audit(record)
    correct(record)
    correct(record, ai="not_done", nurse="not_done")   # the AI's own mark again: taken back
    assert cdi_feedback.wrap_up("https://github.com/o/r", "1.5.0")["summary"]["changed"] == 0


@pytest.mark.parametrize("bad", [
    {"reason": "On 2026-03-06 she called"}, {"reason": "6 March, she called"}, {"reason": "PT-SYN-2071 was fine"},
    {"item": "mood"}, {"kind": "other"}, {"nurse": "not_done"}, {"reason": "x" * 201}])
def test_a_bad_note_is_refused(record, bad):
    cdi_feedback.log_audit(record)
    with pytest.raises(SystemExit):
        correct(record, **bad)


def test_a_blood_pressure_is_not_a_date(record):
    cdi_feedback.log_audit(record)
    assert correct(record, reason="Pressure was 88/50 and the call is in the notes")


def test_many_corrections_go_through_a_file(record):
    cdi_feedback.log_audit(record)
    for item in ITEMS:
        correct(record, item=item, reason="Å" * 190)
    out = cdi_feedback.wrap_up("https://github.com/o/r", "1.5.0")
    assert len(out["link"]) < cdi_feedback.MAX_LINK
    assert intake_feedback.parse(Path(out["paste"]).read_text())["changed"] == 1


@pytest.mark.parametrize("change", [
    {"report": "../../x"}, {"nurse": "a,b"}, {"audits": -1}, {"changed": 5}, {"audits": True},
    {"corrections": [{"case": 1, "item": "x", "ai": "done", "nurse": "done", "kind": "ai_error", "reason": ""}], "changed": 1}])
def test_the_intake_trusts_nothing(change):
    good = {"report": "abc123", "date": "2026-12-26", "nurse": "Lisa", "plugin": "1.5.0", "audits": 3, "changed": 0, "corrections": []}
    assert intake_feedback.parse(cdi_feedback.body(good)) == good
    with pytest.raises(ValueError):
        intake_feedback.parse(cdi_feedback.body({**good, **change}) if "corrections" not in change
                              else f"```json {cdi_feedback.MARKER}\n{json.dumps({**good, **change})}\n```")


def test_someone_elses_text_cannot_format_or_mention():
    c = {"case": 1, "item": "physician", "ai": "done", "nurse": "not_done", "kind": "unknown", "reason": "`x`\n@everyone # hi"}
    s = {"nurse": "Lisa", "plugin": "1.5.0"}
    assert "**Reason:** `x @everyone # hi`" in intake_feedback.correction_issue(c, s, "1")[1]


def issue(number, login="fmlin", association="OWNER", title="Daily audit summary: Lisa, 2026-12-26", **summary):
    s = {"report": f"{number:06x}", "date": "2026-12-26", "nurse": "Lisa", "plugin": "1.5.1", "audits": 1, "changed": 0,
         "corrections": [], **summary}
    return {"number": number, "title": title, "body": cdi_feedback.body(s), "author_association": association, "user": {"login": login}}


def test_one_run_takes_every_waiting_summary_and_ignores_strangers(tmp_path, monkeypatch, capsys):
    change = [{"case": 1, "item": "physician", "ai": "not_done", "nurse": "done", "kind": "unknown", "reason": "x"}]
    waiting = [issue(5, "stranger", "NONE"), issue(4, "github-actions[bot]", "NONE", changed=1, corrections=change),
               {**issue(3), "body": "nonsense"}, issue(2), issue(1, title="A normal issue")]
    calls = []

    def gh(*args):
        calls.append(args)
        return json.dumps(waiting) if args[0] == "api" else ""
    monkeypatch.setattr(intake_feedback, "gh", gh)
    monkeypatch.setenv("GH_REPO", "o/r")
    intake_feedback.main(str(tmp_path / "daily.csv"))
    assert capsys.readouterr().out.split() == ["2", "4"]
    opened = [c for c in calls if c[:2] == ("issue", "create")]
    assert len(opened) == 1 and "simulated" in opened[0]
    assert len((tmp_path / "daily.csv").read_text().splitlines()) == 3
