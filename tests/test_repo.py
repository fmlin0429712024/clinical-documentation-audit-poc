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
GOLD = yaml.safe_load((ROOT / "evals/gold/judgment.yaml").read_text())["cases"]
CARDS = cdi_audit.load_cards()


def sheet(case, **changes):
    points = {**case["answers"], **changes}
    return {"use_case": case["use_case"], "points": {p: {"status": s} for p, s in points.items()}}


def test_gate_blocks_a_regression_and_a_deleted_case():
    good = run_evals.run_rules(held_out=False)
    first = next(iter(good))
    assert run_evals.gate(good) == []
    assert run_evals.gate({**good, first: False}) == [first]
    assert run_evals.gate({k: v for k, v in good.items() if k != first}) == [first]


@pytest.mark.parametrize("case", GOLD, ids=lambda c: c["id"])
def test_gold_case_matches_its_card(case):
    points = set(CARDS[case["use_case"]]["points"])
    assert set(case["answers"]) == points
    assert set(case["answers"].values()) <= cdi_audit.STATUSES


def test_nursing_note_is_paired_with_the_next_treatment():
    record = json.loads((ROOT / "data/synthetic-record.json").read_text())
    pairs = {s["nursing_note"]["note_date"]: s["next_treatment"]["treatment_date"]
             for s in cdi_audit.evidence_sets(record) if s["evidence"] == "nursing_note"}
    assert pairs == {"2026-03-02": "2026-03-04", "2026-03-16": "2026-03-18"}


def test_route():
    case = GOLD[0]
    same = sheet(case)
    assert cdi_audit.route(same, same) == {"route": "agreed", "disagree_on": []}
    assert cdi_audit.route(same, sheet(case, physician="evidence_gap"))["disagree_on"] == ["physician"]
    for broken in ({}, {"points": {"physician": "documented"}}, sheet(case, physician="maybe")):
        assert cdi_audit.route(same, broken)["route"] == "escalate_to_nurse"
        assert cdi_audit.route({**broken, "use_case": case["use_case"]}, broken)["route"] == "escalate_to_nurse"
    assert cdi_audit.route({"use_case": "fall"}, {})["route"] == "escalate_to_nurse"


def test_route_from_the_command_line():
    line = ["recognized=documented/documented", "action=documented/documented", "physician=evidence_gap/evidence_gap"]
    # The real first disagreement, 2026-02-04: the reviewer accepted "monitored" as a reassessment.
    dispute = cdi_audit.route_args("hypotension", [*line, "reassessed=evidence_gap/documented"])
    assert dispute == {"route": "escalate_to_nurse", "disagree_on": ["reassessed"]}
    assert cdi_audit.route_args("hypotension", [*line, "reassessed=evidence_gap/evidence_gap"])["route"] == "agreed"
    for bad in ([], ["reassessed"], ["reassessed=evidence_gap"], ["reassessed=yes/yes"]):
        assert cdi_audit.route_args("hypotension", [*line, *bad])["disagree_on"] == ["reassessed"]


def judge_with(worker_changes, reviewer_changes):
    """Fake model: answers one case with the truth plus the given mistakes."""
    case = next(c for c in GOLD if c["id"] == "hypo-gaps")

    def fake(system, content, model):
        return sheet(case, **(reviewer_changes if "worker_sheet" in content else worker_changes))
    return run_evals.run_judge([case], 1, "fake", "claude", ask=fake)


def test_judge_scoring():
    wrong = {"physician": "documented"}
    assert judge_with({}, {})["overall"]["silent_miss_rate"] == 0
    both = judge_with(wrong, wrong)
    assert both["silent_misses"] == ["hypo-gaps.physician"] and both["overall"]["escalation_rate"] == 0
    caught = judge_with(wrong, {})
    assert caught["silent_misses"] == [] and caught["overall"]["escalation_rate"] == 1


def test_report_says_when_no_clinician_reviewed_the_answers():
    def report(by):
        case = GOLD[0]
        return run_evals.to_markdown(run_evals.run_judge([case], 1, "fake", by, ask=lambda *a: sheet(case)))
    assert "not reviewed by a clinician" in report("claude")
    assert "not reviewed" not in report("nurse")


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


def test_plugin_command_runs_from_any_folder(tmp_path):
    record = ROOT / "data/synthetic-record.json"
    done = subprocess.run([ROOT / "plugin/bin/cdi-audit", "check", record], cwd=tmp_path, capture_output=True, text=True, check=True)
    assert sum(r["result"] == "finding" for r in json.loads(done.stdout)) == 4


def test_skill_frontmatter_and_paths():
    files = [*ROOT.glob("plugin/skills/*/SKILL.md"), *ROOT.glob("plugin/agents/*.md"),
             *ROOT.glob(".claude/skills/*/SKILL.md")]
    for f in files:
        meta = yaml.safe_load(f.read_text().split("---", 2)[1])
        assert meta["name"] == (f.parent.name if f.name == "SKILL.md" else f.stem) and meta["description"]
        for path in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", f.read_text()):
            assert (ROOT / "plugin" / path).exists(), f"{f}: {path}"
