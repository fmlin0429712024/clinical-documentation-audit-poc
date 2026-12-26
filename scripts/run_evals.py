#!/usr/bin/env python3
"""Run the evals. Plumbing only: prompts live in plugin/, cases in evals/.

  run_evals.py rules [--gate] [--held-out] [--record]   layer 1, free
  run_evals.py judge [--via claude|api] [--runs N]      layer 2, calls a model
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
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
def body(path: Path) -> str:
    return path.read_text().split("---", 2)[2].strip()


def parse(text: str) -> dict:
    """Bad output = empty sheet, which scores as wrong and escalates."""
    try:
        sheet = json.loads(text[text.index("{"):text.rindex("}") + 1])
        return sheet if isinstance(sheet, dict) else {}
    except ValueError:
        return {}


# Two ways to reach the model, same prompts, one fresh context per call. A failed call stops the run:
# an outage must never be scored as a wrong answer.
def ask_api(system: str, content: dict, model: str) -> dict:
    """CI: the Claude API, paid with ANTHROPIC_API_KEY."""
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps({"model": model, "max_tokens": 4000, "system": system, "messages": [
            {"role": "user", "content": json.dumps(content, ensure_ascii=False)}]}).encode(),
        headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return parse("".join(b.get("text", "") for b in json.load(r)["content"]))


def ask_claude(system: str, content: dict, model: str) -> dict:
    """Your machine: headless Claude Code, on your own login. No tools and an empty folder, so it can't see the answers."""
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}  # use the login, not a paid key
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(
            ["claude", "-p", "--model", model, "--system-prompt", system, "--tools", "", "--safe-mode",
             "--no-session-persistence", "--output-format", "json"],
            input=json.dumps(content, ensure_ascii=False), capture_output=True, text=True, timeout=300,
            cwd=empty, env=env, check=False)
    try:
        reply = json.loads(done.stdout)
    except ValueError:
        reply = {}
    if done.returncode or reply.get("is_error") or "result" not in reply:
        raise SystemExit(f"claude -p failed: {reply.get('result') or done.stderr or done.stdout}")
    return parse(reply["result"])


def run_judge(cases: list[dict], runs: int, model: str, answers_by: str, ask) -> dict:
    worker_prompt = body(ROOT / "plugin/skills/judge-documentation/SKILL.md")
    reviewer_prompt = body(ROOT / "plugin/agents/audit-reviewer.md")
    cards = cdi_audit.load_cards()

    def judge(case: dict) -> list[dict]:
        rows = []
        notes = {k: case[k] for k in ("treatment", "nursing_note", "next_treatment") if k in case}
        packet = {"notes": notes, "card": cards[case["use_case"]]}
        worker = ask(worker_prompt, packet, model)
        reviewer = ask(reviewer_prompt, {**packet, "worker_sheet": worker}, model)
        # The runner knows the use case; a sheet that forgot the name still gets compared.
        routed = cdi_audit.route({**worker, "use_case": case["use_case"]}, reviewer)

        def right(sheet, point, answer):
            value = (sheet.get("points") or {}).get(point)
            return isinstance(value, dict) and value.get("status") == answer
        for point, answer in case["answers"].items():
            w, r = right(worker, point, answer), right(reviewer, point, answer)
            rows.append({"case": case["id"], "use_case": case["use_case"], "point": point,
                         "worker": w, "reviewer": r, "case_escalated": routed["route"] != "agreed",
                         # The nurse sees the whole case once any point is disputed.
                         "silent_miss": not w and routed["route"] == "agreed"})
        return rows

    with ThreadPoolExecutor(4) as pool:
        rows = [row for case_rows in pool.map(judge, cases * runs) for row in case_rows]
    return summarize(rows, runs, model, answers_by)


def summarize(rows, runs, model, answers_by) -> dict:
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

    def misses(test) -> list[str]:
        return sorted({f"{r['case']}.{r['point']}" for r in rows if test(r)})
    return {"answers_by": answers_by, "model": model, "runs": runs, "overall": score(rows),
            "by_use_case": {u: score([r for r in rows if r["use_case"] == u])
                            for u in sorted({r["use_case"] for r in rows})},
            "worker_misses": misses(lambda r: not r["worker"]),
            "reviewer_misses": misses(lambda r: not r["reviewer"]),
            "silent_misses": misses(lambda r: r["silent_miss"])}


def to_markdown(s: dict) -> str:
    lines = [f"## Judgment eval ({s['model']}, {s['runs']} run(s))", ""]
    if s["answers_by"] != "nurse":
        lines += [f"Reference answers written by {s['answers_by']}, not reviewed by a clinician.", ""]
    lines += ["| Segment | Points | Worker | Reviewer | Silent miss | Escalated |", "|---|--:|--:|--:|--:|--:|"]
    for name, v in {"all": s["overall"], **s["by_use_case"]}.items():
        lines.append(f"| {name} | {v['points']} | {v['worker_accuracy']:.0%} | {v['reviewer_accuracy']:.0%} "
                     f"| {v['silent_miss_rate']:.0%} | {v['escalation_rate']:.0%} |")
    lines.append("")
    for kind in ("silent", "worker", "reviewer"):
        lines.append(f"- {kind.capitalize()} misses: " + (", ".join(s[f"{kind}_misses"]) or "none"))
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("layer", choices=["rules", "judge"])
    p.add_argument("--gate", action="store_true")
    p.add_argument("--held-out", action="store_true")
    p.add_argument("--record", action="store_true", help="write evals/baseline.json")
    p.add_argument("--via", choices=["claude", "api"], default="claude", help="claude = your login, api = paid key")
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("--model", default="claude-haiku-5-5")
    a = p.parse_args()
    if a.layer == "judge":
        gold = yaml.safe_load((ROOT / "evals/gold/judgment.yaml").read_text())
        summary = run_judge(gold["cases"], a.runs, a.model, gold["answers_by"],
                            ask={"claude": ask_claude, "api": ask_api}[a.via])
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
