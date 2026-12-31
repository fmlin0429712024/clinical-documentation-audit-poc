"""Checks the wiring. What the rules should say is tested in evals/rules.yaml, not here."""
import json
import re
import subprocess
import zipfile
from pathlib import Path

import build_plugin
import cdi_audit
import pytest
import run_evals
import yaml

ROOT = Path(__file__).resolve().parents[1]
GOLD = yaml.safe_load((ROOT / "evals/gold/judgment.yaml").read_text())
CARD = cdi_audit.load_cards()["hypotension"]


def answers(case, **changes):
    return {**run_evals.statuses({"items": case["answers"]}), **changes}


def by_id(name):
    return next(c for c in GOLD["cases"] if c["id"] == name)


def test_gate_blocks_a_regression_and_a_deleted_case():
    good = run_evals.run_rules(held_out=False)
    first = next(iter(good))
    assert run_evals.gate(good) == []
    assert run_evals.gate({**good, first: False}) == [first]
    assert run_evals.gate({k: v for k, v in good.items() if k != first}) == [first]


@pytest.mark.parametrize("case", GOLD["cases"], ids=lambda c: c["id"])
def test_reference_result_follows_from_its_answers(case):
    sheet = answers(case)
    assert list(sheet) == list(CARD["items"]) and set(sheet.values()) <= cdi_audit.STATUSES
    assert all(a["why"] for a in case["answers"].values())
    for item, status in sheet.items():
        assert status != "excused" or "excused" in CARD["items"][item], f"the card has no excuse for {item}"
    assert cdi_audit.score("hypotension", sheet, sheet)["result"] == case["result"]
    assert cdi_audit.evidence_sets({"clinical_treatments": [case["treatment"]]})


def test_the_exam_is_balanced():
    for locked in (False, True):
        results = [c["result"] for c in GOLD["cases"] if c["locked"] == locked]
        assert results.count("pass") == results.count("finding") > 0
    assert {(c["phase"], c["locked"]) for c in GOLD["cases"]} == {(p, x) for p in ("before", "during", "after") for x in (False, True)}
    assert len({c["id"] for c in GOLD["cases"]}) == len(GOLD["cases"])


def test_code_picks_the_treatments_to_judge():
    record = json.loads((ROOT / "data/synthetic-record.json").read_text())
    picked = [e["treatment"]["treatment_date"] for e in cdi_audit.evidence_sets(record)]
    assert picked == ["2026-03-02", "2026-03-06", "2026-03-09"]


def test_scorecard_rules():
    good = {i: "done" for i in CARD["items"]}

    def result(worker=None, reviewer=None):
        return cdi_audit.score("hypotension", {**good, **(worker or {})}, {**good, **(reviewer or {})})
    assert result() == {"result": "pass", "agreement": 1.0, "disputed": [], "problems": []}
    bad = {"response": "not_done", "physician": "not_done", "cause": "not_done"}
    assert result(bad, bad)["result"] == "finding", "a serious case they agree on is settled"
    assert result(bad, bad)["agreement"] == 1.0, "the score grades the audit, not the nurse"
    assert result({}, {"physician": "not_done"})["result"] == "nurse", "worker missed it, reviewer caught it"
    assert result({"physician": "not_done"}, {})["result"] == "nurse"
    assert result({"physician": "excused"})["result"] == "pass", "done or excused, it is fine either way"
    assert result({"cause": "not_done"}) == {"result": "pass", "agreement": 0.875, "disputed": ["cause"], "problems": []}
    assert result({"cause": "not_done"}, {"handoff": "not_done"})["result"] == "nurse", "two ordinary disputes"
    assert result({"response": "90% sure"})["result"] == "nurse", "an unusable status counts as a dispute"
    assert cdi_audit.score("hypotension", good, {})["result"] == "nurse"
    assert cdi_audit.score("fall", good, good)["result"] == "nurse"


def test_orders_only_count_when_the_physician_was_reached():
    good = {i: "done" for i in CARD["items"]}
    nobody_called = {**good, "physician": "not_done", "orders": "not_done"}
    assert cdi_audit.score("hypotension", nobody_called, nobody_called)["problems"] == ["physician"]
    ignored = {**good, "orders": "not_done"}
    assert cdi_audit.score("hypotension", ignored, ignored)["problems"] == ["orders"]
    for case in GOLD["cases"]:
        assert cdi_audit.settle(CARD, answers(case)) == answers(case), f"{case['id']}: the key disagrees with the rule"


def test_score_from_the_command_line():
    pairs = [f"{i}=done/done" for i in CARD["items"]]
    assert cdi_audit.score_args("hypotension", pairs)["result"] == "pass"
    assert cdi_audit.score_args("hypotension", pairs[1:])["disputed"] == ["response"]
    assert cdi_audit.score_args("hypotension", ["response=done", *pairs[1:]])["disputed"] == ["response"]


def judge_with(name, worker=None, reviewer=None):
    """Fake model: answers one case correctly, plus the given mistakes."""
    case = by_id(name)

    def fake(system, content, model):
        changes = (reviewer if "worker_sheet" in content else worker) or {}
        return {"items": {i: {"status": s} for i, s in answers(case, **changes).items()}}
    return run_evals.run_judge({**GOLD, "cases": [case]}, 1, "fake", ask=fake)


def test_scoreboard():
    fine = judge_with("message-left")["piles"]["practice"]
    assert fine["missed"]["n"] == fine["escalated"]["n"] == 0, "a correct finding needs no nurse"
    wrong = {"physician": "done"}
    caught = judge_with("message-left", wrong)["piles"]["practice"]
    assert caught["escalated"]["n"] == 1 and caught["missed"]["n"] == 0
    both = judge_with("message-left", wrong, wrong)
    assert both["missed_items"] == ["message-left.physician"] and both["piles"]["practice"]["escalated"]["n"] == 0
    assert both["agreement"]["physician"]["worker"]["rate"] == 0


def test_scoreboard_on_the_whole_exam():
    everything_done = {"items": {i: {"status": "done"} for i in CARD["items"]}}
    out = run_evals.run_judge(GOLD, 1, "fake", ask=lambda *a: everything_done)
    findings = sum(c["result"] == "finding" for c in GOLD["cases"] if not c["locked"])
    assert out["piles"]["practice"]["missed"]["n"] == findings and out["piles"]["practice"]["escalated"]["n"] == 0
    assert "not reviewed by a clinician" in run_evals.to_markdown(out)
    assert "not reviewed" not in run_evals.to_markdown({**out, "answers_by": "nurse"})


def test_the_locked_pile_is_scored_but_never_named():
    out = run_evals.run_judge(GOLD, 1, "fake", ask=lambda *a: {"items": {i: {"status": "done"} for i in CARD["items"]}})
    assert out["piles"]["locked"]["missed"]["n"] > 0 and out["reasons"]
    assert sum(out["piles"][p]["missed"]["of"] for p in ("before", "during", "after")) == 26, "moments are practice only"
    shown = run_evals.to_markdown(out) + json.dumps(out)
    assert not [c["id"] for c in GOLD["cases"] if c["locked"] and c["id"] in shown]


def test_an_unreadable_answer_is_asked_again_but_a_judgment_never_is():
    case = by_id("message-left")
    good = {"items": {i: {"status": s} for i, s in answers(case).items()}}
    replies = iter([{}, good, good])
    out = run_evals.run_judge({**GOLD, "cases": [case]}, 1, "fake", ask=lambda *a: next(replies))
    assert out["unreadable"] == 0 and out["piles"]["practice"]["escalated"]["n"] == 0
    broken = run_evals.run_judge(GOLD, 1, "fake", ask=lambda *a: {})
    assert broken["unreadable"] == len(GOLD["cases"]) and broken["piles"]["practice"]["escalated"]["rate"] == 1


def test_recorded_runs_become_rows(tmp_path, monkeypatch):
    monkeypatch.setattr(run_evals, "HISTORY", tmp_path / "board.md")
    run_evals.add_to_history({**judge_with("message-left"), "code": "abc"})
    run_evals.add_to_history({**judge_with("message-left", {"physician": "done"}), "code": "abc"})
    rows = (tmp_path / "board.md").read_text().splitlines()
    assert "| 1 x 1 | 0% | - | 0% | - |" in rows[0] and "| 0% | - | 100% | - |" in rows[1]


def test_teaching_and_exam_do_not_share_a_log():
    exam = json.dumps(GOLD["cases"])
    for example in CARD["examples"]:
        for sentence in re.split(r"[.;]\s", example["log"]):
            assert len(sentence) < 25 or sentence not in exam


def test_headless_call_is_isolated_and_an_outage_is_not_a_wrong_answer(monkeypatch):
    seen = {}

    def fake_run(cmd, **kw):
        seen.update(cmd=cmd, files=list(Path(kw["cwd"]).iterdir()), env=kw["env"])
        return subprocess.CompletedProcess(cmd, 0, json.dumps({"result": 'Here: {"points": {}}'}), "")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "paid")
    monkeypatch.setattr(run_evals.subprocess, "run", fake_run)
    assert run_evals.ask_claude("s", {}, "haiku") == {"points": {}}
    assert seen["files"] == [] and "ANTHROPIC_API_KEY" not in seen["env"]
    assert seen["cmd"][seen["cmd"].index("--tools") + 1] == ""

    down = subprocess.CompletedProcess([], 1, json.dumps({"is_error": True, "result": "limit reached"}), "")
    monkeypatch.setattr(run_evals.subprocess, "run", lambda *a, **k: down)
    with pytest.raises(SystemExit, match="limit reached"):
        run_evals.ask_claude("s", {}, "haiku")


def test_only_the_plugin_ships(tmp_path):
    names = zipfile.ZipFile(build_plugin.build(tmp_path)).namelist()
    assert "cdi-audit/rules/deterministic.yaml" in names
    shipped = {n.removeprefix("cdi-audit/") for n in names if not n.endswith("/")}
    assert all((ROOT / "plugin" / n).is_file() for n in shipped)


def test_script_runs_from_any_folder(tmp_path):
    cmd = ["python3", ROOT / "plugin/scripts/cdi_audit.py", "check", ROOT / "data/synthetic-record.json"]
    done = subprocess.run(cmd, cwd=tmp_path, capture_output=True, text=True, check=True)
    assert sum(r["result"] == "finding" for r in json.loads(done.stdout)) == 2


def test_the_claude_app_will_accept_the_plugin():
    assert not (ROOT / "plugin/bin").exists(), "the app refuses uploaded plugins that ship a bin/ folder"


def test_skill_frontmatter_and_paths():
    files = [*ROOT.glob("plugin/skills/*/SKILL.md"), *ROOT.glob("plugin/agents/*.md"),
             *ROOT.glob(".claude/skills/*/SKILL.md")]
    for f in files:
        meta = yaml.safe_load(f.read_text().split("---", 2)[1])
        assert meta["name"] == (f.parent.name if f.name == "SKILL.md" else f.stem) and meta["description"]
        for path in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", f.read_text()):
            assert (ROOT / "plugin" / path).exists(), f"{f}: {path}"


def test_every_link_between_pages_works():
    for page in [p for p in ROOT.rglob("*.md") if not {"dist", ".git"} & set(p.parts)]:
        for link in re.findall(r"\]\(([^)#\s]+)", page.read_text()):
            if not link.startswith(("http", "mailto")):
                assert (page.parent / link).exists(), f"{page.relative_to(ROOT)}: {link}"
