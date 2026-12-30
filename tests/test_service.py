"""The harness, with a pretend model. How good Gemini's judgment is, only the offline evals can say."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "service"))
import audit

RECORD = json.loads((ROOT / "data/synthetic-record.json").read_text())


def pretend(change=None, seen=None):
    """Every item done, unless change(role, date) says otherwise."""
    def ask(system, content, schema):
        role = "reviewer" if "worker_sheet" in content else "worker"
        if seen is not None:
            seen.append((role, system))
        items = {i: {"status": "done", "why": f"{role} on {i}"} for i in schema["properties"]["items"]["required"]}
        for item, status in (change(role, content["treatment"]["treatment_date"]) if change else {}).items():
            items[item]["status"] = status
        return {"items": items}
    return ask


def test_each_treatment_gets_a_worker_and_a_reviewer_with_the_plugins_prompts():
    seen = []
    result = audit.audit(RECORD, pretend(seen=seen))
    assert sorted(r for r, _ in seen) == ["reviewer"] * 3 + ["worker"] * 3
    assert all("You are the " + role in system for role, system in seen)
    assert [j["result"] for j in result["judged"]] == ["pass"] * 3
    assert "Treatment was missed" in audit.report(result)


def test_agreed_problem_is_a_finding_and_a_critical_dispute_goes_to_the_nurse():
    def change(role, date):
        if date == "2026-03-06":
            return {"physician": "not_done"}
        return {"physician": "not_done"} if date == "2026-03-09" and role == "reviewer" else {}
    result = audit.audit(RECORD, pretend(change))
    assert [j["result"] for j in result["judged"]] == ["pass", "finding", "nurse"]
    findings, queue = audit.report(result).split("## For the audit nurse to decide")
    assert "**2026-03-06:** Physician call. worker on physician" in findings
    assert "Reached Dr. G." in queue and "2026-03-06" not in queue


def test_unreadable_answer_is_asked_once_more_then_goes_to_the_nurse():
    calls = []
    result = audit.audit(RECORD, lambda *a: calls.append(1) or {})
    assert len(calls) == 3 * 2 * 2
    assert {j["result"] for j in result["judged"]} == {"nurse"}
    assert "no answer" in audit.report(result)


def test_an_outage_stops_the_audit():
    def down(*_):
        raise ConnectionError("down")
    with pytest.raises(ConnectionError):
        audit.audit(RECORD, down)


def test_schema_offers_only_the_marks_the_card_allows():
    items = audit.sheet_schema(audit.cdi_audit.load_cards()["hypotension"])["properties"]["items"]["properties"]
    assert set(items) == set(audit.NAMES)
    assert items["symptoms"]["properties"]["status"]["enum"] == ["done", "not_done"]
    assert "excused" in items["physician"]["properties"]["status"]["enum"]


def test_the_evals_ask_gemini_the_way_the_service_does(monkeypatch):
    import types

    import run_evals
    asked = []

    def connect(model):
        return lambda system, content, schema: asked.append((model, schema)) or {}
    monkeypatch.setitem(sys.modules, "gemini", types.SimpleNamespace(connect=connect))
    card = audit.cdi_audit.load_cards()["hypotension"]
    run_evals.ask_gemini()("s", {"card": card}, "some-model")
    assert asked == [("some-model", audit.sheet_schema(card))]
