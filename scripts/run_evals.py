#!/usr/bin/env python3
"""Run the evals. Plumbing only: prompts live in plugin/, cases in evals/.

  run_evals.py rules [--gate] [--held-out] [--record]   layer 1, free
  run_evals.py judge [--via claude|api|gemini] [--runs N] [--record]   layer 2, calls a model
"""
import argparse
import datetime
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
from may_go_live import fingerprint

BASELINE = ROOT / "evals/baseline.json"
HISTORY = ROOT / "evals/scoreboard.md"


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
    """Bad output = empty sheet, which scores as wrong and goes to the nurse."""
    try:
        sheet = json.loads(text[text.index("{"):text.rindex("}") + 1])
        return sheet if isinstance(sheet, dict) else {}
    except ValueError:
        return {}


# Three ways to reach a model, same prompts, one fresh context per call. A failed call stops the run:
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


def ask_gemini():
    """The service's own connection, so the exam tests what will be deployed: Gemini, held to the card by a schema."""
    sys.path.insert(0, str(ROOT / "service"))
    import audit
    import gemini
    lines = {}

    def ask(system: str, content: dict, model: str) -> dict:
        line = lines.setdefault(model, gemini.connect(model))
        return line(system, content, audit.sheet_schema(content["card"]))
    return ask


def statuses(sheet: dict) -> dict:
    items = sheet.get("items")
    return {k: v.get("status") for k, v in items.items() if isinstance(v, dict)} if isinstance(items, dict) else {}


def run_judge(gold: dict, runs: int, model: str, ask) -> dict:
    worker_prompt = body(ROOT / "plugin/agents/audit-worker.md")
    reviewer_prompt = body(ROOT / "plugin/agents/audit-reviewer.md")
    card = cdi_audit.load_cards()[gold["card"]]

    def ask_twice(prompt: str, content: dict) -> dict:
        """An unreadable answer is a formatting slip, not a judgment, so ask once more. Judgments are never re-asked."""
        sheet = ask(prompt, content, model)
        return sheet if statuses(sheet) else ask(prompt, content, model)

    def judge(case: dict) -> dict:
        packet = {"treatment": case["treatment"], "card": card}
        sheet = ask_twice(worker_prompt, packet)
        worker = statuses(sheet)
        second = ask_twice(reviewer_prompt, {**packet, "worker_sheet": sheet})
        reviewer = statuses(second)
        readable = bool(worker and reviewer)
        worker, reviewer = cdi_audit.settle(card, worker), cdi_audit.settle(card, reviewer)
        scored = cdi_audit.score(gold["card"], worker, reviewer)
        answers = statuses({"items": case["answers"]})
        # Both agreed, nobody was told, and both were wrong.
        unseen = [] if scored["result"] == "nurse" else [
            i for i, a in answers.items() if i not in scored["disputed"]
            and cdi_audit.verdict(worker.get(i)) != cdi_audit.verdict(a)]
        def wrong(sheet: dict, marks: dict, who: str) -> list[str]:
            """Why it said so. Reading the reason beats guessing at the fix."""
            why = {i: v.get("why", "") for i, v in (sheet.get("items") or {}).items() if isinstance(v, dict)}
            return [f"`{case['id']}.{i}` key: {a}. {who}: {marks.get(i)}, \"{why.get(i, '')}\"" for i, a in answers.items()
                    if cdi_audit.verdict(marks.get(i)) != cdi_audit.verdict(a)]
        return {"case": case["id"], "phase": case["phase"], "locked": case["locked"],
                "unreadable": not readable, "expected": case["result"], "got": scored["result"], "unseen": unseen,
                "reasons": wrong(sheet, worker, "worker") + wrong(second, reviewer, "reviewer"),
                "worker": {i: cdi_audit.verdict(worker.get(i)) == cdi_audit.verdict(a) for i, a in answers.items()},
                "reviewer": {i: cdi_audit.verdict(reviewer.get(i)) == cdi_audit.verdict(a) for i, a in answers.items()}}

    with ThreadPoolExecutor(4) as pool:
        trials = list(pool.map(judge, gold["cases"] * runs))
    return summarize(trials, card, runs, model, gold["answers_by"])


def rate(hits) -> dict:
    hits = list(hits)
    return {"n": sum(hits), "of": len(hits), "rate": round(sum(hits) / len(hits), 3) if hits else 0.0}


def summarize(trials, card, runs, model, answers_by) -> dict:
    """Two numbers per pile. Details come from the practice pile only, so nobody can tune on the locked one."""
    def two(pile):
        return {"missed": rate(bool(t["unseen"]) for t in pile), "escalated": rate(t["got"] == "nurse" for t in pile)}
    practice = [t for t in trials if not t["locked"]]
    piles = {"practice": practice, "locked": [t for t in trials if t["locked"]],
             **{phase: [t for t in practice if t["phase"] == phase] for phase in ("before", "during", "after")}}
    return {"answers_by": answers_by, "model": model, "runs": runs,
            "unreadable": sum(t["unreadable"] for t in trials),
            "piles": {name: two(pile) for name, pile in piles.items() if pile},
            "agreement": {i: {"critical": bool(card["items"][i].get("critical")),
                              **{who: rate(t[who][i] for t in practice) for who in ("worker", "reviewer")}}
                          for i in card["items"]},
            "missed_items": sorted({f"{t['case']}.{i}" for t in practice for i in t["unseen"]}),
            "escalated_cases": sorted({t["case"] for t in practice if t["got"] == "nurse"}),
            "wrong_items": {who: sorted({f"{t['case']}.{i}" for t in practice for i, ok in t[who].items() if not ok})
                            for who in ("worker", "reviewer")},
            "reasons": sorted(r for t in practice for r in t["reasons"])}


NAMES = {"practice": "**Practice pile**", "locked": "**Locked pile**", "before": "Practice, before treatment",
         "during": "Practice, during treatment", "after": "Practice, after treatment"}


def to_markdown(s: dict) -> str:
    def show(r):
        return f"{r['rate']:.0%} ({r['n']} of {r['of']})"
    lines = [f"## Scoreboard ({s['model']}, {s['runs']} run(s))", ""]
    if s["answers_by"] != "nurse":
        lines += [f"Reference answers written by {s['answers_by']}, not reviewed by a clinician.", ""]
    lines += ["**Missed:** both were wrong together, so nobody was told. **Escalated:** the audit nurse has to decide.", "",
              "| | Missed | Escalated |", "|---|--:|--:|"]
    lines += [f"| {NAMES[name]} | {show(v['missed'])} | {show(v['escalated'])} |" for name, v in s["piles"].items()]
    lines += ["", "Practice pile, item by item: how often each AI matches the answer key. This is the measured confidence.", "",
              "| Item | Weight | Worker | Reviewer |", "|---|---|--:|--:|"]
    for item, v in s["agreement"].items():
        weight = "critical" if v["critical"] else "ordinary"
        lines.append(f"| {item} | {weight} | {show(v['worker'])} | {show(v['reviewer'])} |")
    lines += ["", "- Missed: " + (", ".join(s["missed_items"]) or "none"),
              "- Escalated: " + (", ".join(s["escalated_cases"]) or "none")]
    lines += [f"- {who.capitalize()} items to look at: " + (", ".join(v) or "none") for who, v in s["wrong_items"].items()]
    lines += [f"- Unreadable answers, even after asking again: {s['unreadable']}"]
    if s["reasons"]:
        lines += ["", "Why, on the practice pile:", "", *[f"- {r}" for r in s["reasons"]]]
    return "\n".join(lines)


def add_to_history(s: dict) -> None:
    """One row per recorded run, newest last, so the trend is easy to see."""
    version = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())["version"]
    piles = [s["piles"].get(p) for p in ("practice", "locked")]
    cells = [f"{p[k]['rate']:.0%}" if p else "-" for k in ("missed", "escalated") for p in piles]
    trials = sum(p["missed"]["of"] for p in piles if p)
    with HISTORY.open("a") as f:
        f.write(f"| {datetime.datetime.now().astimezone().date()} | {version} | {s['model']} | {trials // s['runs']} x {s['runs']} "
                f"| {' | '.join(cells)} | {s['answers_by']} | {s['code']} |\n")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("layer", choices=["rules", "judge"])
    p.add_argument("--gate", action="store_true")
    p.add_argument("--held-out", action="store_true")
    p.add_argument("--record", action="store_true", help="rules: write baseline.json; judge: add a row to scoreboard.md")
    p.add_argument("--via", choices=["claude", "api", "gemini"], default="claude",
                   help="claude = your login, api = paid key, gemini = your Google Cloud project")
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("--model", help="default: claude-haiku-5-5, or gemini-3.8-flash with --via gemini")
    a = p.parse_args()
    if a.layer == "judge":
        gold = yaml.safe_load((ROOT / "evals/gold/judgment.yaml").read_text())
        model = a.model or ("gemini-3.8-flash" if a.via == "gemini" else "claude-haiku-5-5")
        ask = ask_gemini() if a.via == "gemini" else {"claude": ask_claude, "api": ask_api}[a.via]
        code = fingerprint()  # before the first question, so an edit during the run is not covered by its score
        summary = {**run_judge(gold, a.runs, model, ask), "code": code}
        (ROOT / "evals/results/judgment-latest.json").write_text(json.dumps(summary, indent=2) + "\n")
        print(to_markdown(summary))
        if a.record:
            add_to_history(summary)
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
