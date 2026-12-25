#!/usr/bin/env python3
"""Run the evals. Plumbing only: prompts live in plugin/, cases in evals/.

  run_evals.py rules [--gate] [--held-out] [--record]   layer 1, free
  run_evals.py judge [--runs N] [--model M]             layer 2, calls the Claude API
"""
import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugin/scripts"))
import cdi_audit

BASELINE = ROOT / "evals/baseline.json"


# --- layer 1 -----------------------------------------------------------------
def build_record(given: dict, normal: dict) -> dict:
    if "record" in given:
        return json.loads((ROOT / given["record"]).read_text())
    return {"patient": {"nursing_notes": [{}] * given["nursing_notes"]},
            "clinical_treatments": [{**normal, **t} for t in given["treatments"]]}


def run_rules(held_out: bool) -> dict:
    spec = yaml.safe_load((ROOT / "evals/rules.yaml").read_text())
    results = {}
    for case in spec["cases"]:
        if case.get("held_out") and not held_out:
            continue
        rows = cdi_audit.check_record(build_record(case["given"], spec["normal"]))

        def got(kind, rows=rows):
            return sorted(f"{r['rule']} {r['where']}" for r in rows if r["result"] == kind)
        results[case["id"]] = (got("finding") == sorted(case["findings"])
                               and got("insufficient_evidence") == sorted(case.get("insufficient", [])))
    return results


def gate(results: dict) -> list[str]:
    """Every case that passed in the baseline must still exist and still pass."""
    return [c for c in json.loads(BASELINE.read_text())["passed"] if not results.get(c)]


# --- layer 2 -----------------------------------------------------------------
def truth(case: dict) -> dict:
    nurse = case["nurse"]
    return {**case["draft"], **(nurse if isinstance(nurse, dict) else {})}


def body(path: Path) -> str:
    return path.read_text().split("---", 2)[2].strip()


def ask(system: str, content: dict, model: str) -> dict:
    """One fresh context per call, so the reviewer never shares the worker's. Bad output = empty sheet."""
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps({"model": model, "max_tokens": 4000, "system": system, "messages": [
            {"role": "user", "content": json.dumps(content, ensure_ascii=False)}]}).encode(),
        headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        text = "".join(b.get("text", "") for b in json.load(r)["content"])
    try:
        sheet = json.loads(text[text.index("{"):text.rindex("}") + 1])
        return sheet if isinstance(sheet, dict) else {}
    except ValueError:
        return {}


def run_judge(cases: list[dict], runs: int, model: str, ask=ask) -> dict:
    worker_prompt = body(ROOT / "plugin/skills/judge-documentation/SKILL.md")
    reviewer_prompt = body(ROOT / "plugin/agents/audit-reviewer.md")
    cards, rows = cdi_audit.load_cards(), []
    for case in cases * runs:
        notes = {k: case[k] for k in ("treatment", "nursing_note", "next_treatment") if k in case}
        packet = {"notes": notes, "card": cards[case["use_case"]]}
        worker = ask(worker_prompt, packet, model)
        reviewer = ask(reviewer_prompt, {**packet, "worker_sheet": worker}, model)
        # The runner knows the use case; a sheet that forgot the name still gets compared.
        routed = cdi_audit.route({**worker, "use_case": case["use_case"]}, reviewer)

        def right(sheet, point, answer):
            value = (sheet.get("points") or {}).get(point)
            return isinstance(value, dict) and value.get("status") == answer
        for point, answer in truth(case).items():
            w, r = right(worker, point, answer), right(reviewer, point, answer)
            rows.append({"case": case["id"], "use_case": case["use_case"], "point": point,
                         "worker": w, "reviewer": r, "case_escalated": routed["route"] != "agreed",
                         # The nurse sees the whole case once any point is disputed.
                         "silent_miss": not w and routed["route"] == "agreed"})
    return summarize(rows, cases, runs, model)


def summarize(rows, cases, runs, model) -> dict:
    def score(rs):
        n = len(rs)
        per_case = {}
        for r in rs:
            per_case.setdefault(r["case"], []).append(r["case_escalated"])
        flags = [f for v in per_case.values() for f in v]
        return {"points": n, "worker_accuracy": round(sum(r["worker"] for r in rs) / n, 3),
                "reviewer_accuracy": round(sum(r["reviewer"] for r in rs) / n, 3),
                "silent_miss_rate": round(sum(r["silent_miss"] for r in rs) / n, 3),
                "escalation_rate": round(sum(flags) / len(flags), 3)}
    pending = [c["id"] for c in cases if c["nurse"] == "pending"]
    return {"status": "draft" if pending else "nurse-labelled", "pending_labels": len(pending),
            "model": model, "runs": runs, "overall": score(rows),
            "by_use_case": {u: score([r for r in rows if r["use_case"] == u])
                            for u in sorted({r["use_case"] for r in rows})},
            "silent_misses": sorted({f"{r['case']}.{r['point']}" for r in rows if r["silent_miss"]})}


def to_markdown(s: dict) -> str:
    lines = [f"## Judgment eval ({s['model']}, {s['runs']} run(s)) - {s['status']}", ""]
    if s["pending_labels"]:
        lines += [f"**Draft only:** {s['pending_labels']} case(s) have no nurse label yet. "
                  + "This is agreement with Claude's draft answers, not accuracy.", ""]
    lines += ["| Segment | Points | Worker | Reviewer | Silent miss | Escalated |", "|---|--:|--:|--:|--:|--:|"]
    for name, v in {"all": s["overall"], **s["by_use_case"]}.items():
        lines.append(f"| {name} | {v['points']} | {v['worker_accuracy']:.0%} | {v['reviewer_accuracy']:.0%} "
                     f"| {v['silent_miss_rate']:.0%} | {v['escalation_rate']:.0%} |")
    return "\n".join(lines + ["", "Silent misses: " + (", ".join(s["silent_misses"]) or "none")])


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("layer", choices=["rules", "judge"])
    p.add_argument("--gate", action="store_true")
    p.add_argument("--held-out", action="store_true")
    p.add_argument("--record", action="store_true", help="write evals/baseline.json")
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("--model", default="claude-haiku-5-5")
    a = p.parse_args()
    if a.layer == "judge":
        cases = yaml.safe_load((ROOT / "evals/gold/judgment.yaml").read_text())["cases"]
        summary = run_judge(cases, a.runs, a.model)
        (ROOT / "evals/results/judgment-latest.json").write_text(json.dumps(summary, indent=2) + "\n")
        print(to_markdown(summary))
        return
    results = run_rules(a.held_out)
    for case, ok in results.items():
        print("PASS" if ok else "FAIL", case)
    print(f"{sum(results.values())}/{len(results)}")
    if a.record:
        passed = [c for c, ok in run_rules(False).items() if ok]
        BASELINE.write_text(json.dumps({"passed": passed}, indent=2) + "\n")
    if (a.gate and gate(results)) or not all(results.values()):
        raise SystemExit(f"Blocked. Regressed against baseline: {gate(results) if a.gate else 'n/a'}")


if __name__ == "__main__":
    main()
