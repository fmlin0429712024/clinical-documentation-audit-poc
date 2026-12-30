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
    assert "For you to decide: 1 of 3" in waiting and "SYN-ICHD-0102, 2026-04-07" in waiting
    assert "Physician call" in waiting and "SYN-ICHD-0101" in settled
    assert "<b>quote</b>" not in page   # what the model writes is shown as text, never run
    assert [e["result"] for e in lines(capsys)] == ["pass", "nurse", "pass"]


def test_her_decision_is_logged_next_to_what_the_ais_said(client, capsys):
    client.post("/audit")
    lines(capsys)
    form = {"record": "SYN-ICHD-0102", "date": "2026-04-07", "item": "physician", "mark": "not_done", "why": "A message is not a call."}
    client.post("/decide", data=form)
    (entry,) = lines(capsys)
    assert (entry["worker"], entry["reviewer"], entry["nurse"]) == ("done", "not_done", "not_done")
    assert "You: not done." in client.get("/").text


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
