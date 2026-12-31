"""The page, with a pretend model."""
import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("flask")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "service"))
import web


@pytest.fixture
def client(monkeypatch):
    """The reviewer disputes the physician call, in one record only."""
    def ask(system, content, schema):
        items = {i: {"status": "done", "why": "<b>quote</b>"} for i in schema["properties"]["items"]["required"]}
        if "worker_sheet" in content and content["treatment"]["treatment_date"] == "2026-04-07":
            items["physician"]["status"] = "not_done"
        return {"items": items}
    monkeypatch.setattr(web, "connect", lambda: (ask, "pretend"))
    web.results.clear()
    web.decisions.clear()
    return web.app.test_client()


def lines(capsys):
    return [json.loads(line) for line in capsys.readouterr().out.splitlines()]


def test_only_the_dispute_reaches_the_nurse(client, capsys):
    assert client.post("/audit").status_code == 303
    page = client.get("/").text
    waiting, settled = page.split("Settled without you")
    assert "For you to decide: 1 of 7" in waiting and "SYN-ICHD-0102, 2026-04-07" in waiting
    assert "Physician call" in waiting and "SYN-ICHD-0101" in settled
    assert "<b>quote</b>" not in page   # what the model writes is shown as text, never run
    assert [e["result"] for e in lines(capsys)] == ["pass", "nurse"] + ["pass"] * 5


@pytest.mark.parametrize(("mark", "side"), [("done", "worker"), ("not_done", "reviewer"), ("excused", "neither")])
def test_one_ruling_leaves_three_marks_and_whose_side_she_took(client, capsys, mark, side):
    client.post("/audit")
    lines(capsys)
    form = {"record": "SYN-ICHD-0102", "date": "2026-04-07", "item": "physician", "mark": mark, "why": "A message is not a call."}
    client.post("/decide", data=form)
    (entry,) = lines(capsys)
    assert (entry["event"], entry["worker"], entry["reviewer"], entry["nurse"]) == ("ruled", "done", "not_done", mark)
    assert entry["sided_with"] == side
    assert entry["nurse_why"] and entry["worker_why"] and entry["reviewer_why"] and entry["version"]
    assert f"You: {web.MARKS[mark]}." in client.get("/").text


def test_a_made_up_decision_is_refused(client):
    client.post("/audit")
    assert client.post("/decide", data={"record": "x", "date": "y", "item": "physician", "mark": "done"}).status_code == 400


def test_a_finding_reads_like_a_sentence(monkeypatch):
    def ask(system, content, schema):
        items = {i: {"status": "done", "why": "x"} for i in schema["properties"]["items"]["required"]}
        return {"items": {**items, "physician": {"status": "not_done", "why": "x"}}}
    monkeypatch.setattr(web, "connect", lambda: (ask, "pretend"))
    client = web.app.test_client()
    client.post("/audit")
    assert "Low blood pressure: physician call missing" in client.get("/").text


def test_every_audit_keeps_the_reason_for_every_mark(client, capsys):
    """Not only the disputed ones: somebody may ask in a year why this record passed."""
    client.post("/audit")
    for entry in lines(capsys):
        assert set(entry["worker_whys"]) == set(entry["worker_marks"]) == set(audit_items())
        assert all(entry["reviewer_whys"].values())


def audit_items():
    return web.audit.NAMES
