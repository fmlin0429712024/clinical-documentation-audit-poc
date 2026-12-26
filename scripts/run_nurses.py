#!/usr/bin/env python3
"""Scripted nurses use the plugin the way a person would: one conversation each, line by line, nobody clicking.

  run_nurses.py                 all five, check only
  run_nurses.py --nurse Lisa    one of them
  run_nurses.py --send          also send each daily summary to GitHub, as she would by pressing Create

Runs headless Claude Code: on your login, or on ANTHROPIC_API_KEY if it is set (CI).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import yaml

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = "Bash(python3 *cdi_audit.py*)"
IDS = re.compile(r"SYN-ICHD-\d\d\b|\bnot_done\b|\bnext_step\b")   # our words, not a nurse's


def say(line: str, session: str | None, folder: Path, model: str) -> dict:
    """One line of the script. The answer is kept, never used to choose the next line."""
    command = ["claude", "-p", line, "--plugin-dir", str(ROOT / "plugin"), "--model", model,
               "--allowedTools", ALLOWED, "--add-dir", str(ROOT / "plugin"),  # she works in her own folder; the card is in the plugin
               "--output-format", "json"]
    done = subprocess.run(command + (["--resume", session] if session else []), capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, timeout=900, cwd=folder, check=False,
                          env={**os.environ, "CDI_AUDIT_LOG": str(folder / "log")})   # each nurse her own log
    try:
        reply = json.loads(done.stdout)
    except ValueError:
        reply = {}
    if done.returncode or reply.get("is_error") or "session_id" not in reply:
        raise RuntimeError(f"claude -p failed: {reply.get('result') or done.stderr or done.stdout}"[:500])
    return reply


def read_log(folder: Path) -> list[dict]:
    return [json.loads(line) for path in sorted(folder.glob("log/*.jsonl")) for line in path.read_text().splitlines()]


def check(nurse: dict, first: list[dict], log: list[dict], answers: list[str]) -> dict[str, bool]:
    """Code decides. first = her log right after the audit; answers = what the assistant said, line by line."""
    sent = [e["summary"] for e in log if e["type"] == "summary"]
    summary = sent[-1] if sent else {"audits": None, "corrections": [], "nurse": None}
    return {
        "audit finished in one go": any(e["type"] == "audit" for e in first) and "today's summary" in answers[0].replace("’", "'"),
        "summary made": bool(sent) and summary["nurse"] == nurse["name"],
        "records counted": summary["audits"] == nurse["expect"]["records"],
        "changes as she said": bool(sent) and {c["item"]: c["nurse"] for c in summary["corrections"]} == nurse["expect"]["changes"],
        "plain words": not any(IDS.search(a.split("https://")[0]) for a in answers[1:]),
    }


def work_day(nurse: dict, record: Path, model: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        shutil.copy(record, folder / "record.json")
        script = ["Audit record.json", *nurse["says"], f"I'm {nurse['name']}. Wrap up the day."]
        session, talk, first, cost = None, [], [], 0.0
        try:
            for line in script:
                reply = say(line, session, folder, model)
                session, cost = reply["session_id"], cost + (reply.get("total_cost_usd") or 0)
                talk.append((line, reply.get("result", "")))
                first = first or (read_log(folder) if len(talk) == 1 else [])
        except (RuntimeError, subprocess.TimeoutExpired) as error:
            return {"nurse": nurse, "error": str(error), "checks": {}, "talk": talk, "link": None, "cost": cost}
        log = read_log(folder)
        links = [e["link"] for e in log if e["type"] == "summary"]
        return {"nurse": nurse, "error": None, "checks": check(nurse, first, log, [a for _, a in talk]),
                "talk": talk, "link": links[-1] if links else None, "cost": cost}


def passed(day: dict) -> bool:
    return not day["error"] and all(day["checks"].values())


def send(link: str) -> None:
    """The same issue she would open by pressing Create."""
    query = parse_qs(urlparse(link).query)
    subprocess.run(["gh", "issue", "create", "--title", query["title"][0], "--body", query["body"][0]], check=True)


def to_markdown(days: list[dict], model: str) -> str:
    names = list(next((d["checks"] for d in days if d["checks"]), {}))
    lines = [f"## Scripted nurses: {sum(map(passed, days))} of {len(days)} as expected ({model})", "",
             "| Nurse | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for d in days:
        cells = ["error"] * len(names) if d["error"] else ["ok" if d["checks"][n] else "**no**" for n in names]
        lines.append(f"| {d['nurse']['name']} | " + " | ".join(cells) + " |")
    lines += ["", f"About ${sum(d['cost'] for d in days):.2f}. The nurses and their opinions are made up: this shows the loop works, not that the AI is right."]
    for d in days:
        lines += ["", f"<details><summary>{d['nurse']['name']}: {d['nurse']['habit']}</summary>", ""]
        for line, answer in d["talk"]:
            lines += [f"**Nurse:** {line}", "", *[f"> {part}" for part in answer.splitlines()], ""]
        lines += ([f"**Error:** {d['error']}", ""] if d["error"] else []) + ["</details>"]
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--nurse")
    p.add_argument("--send", action="store_true")
    p.add_argument("--model", default="claude-haiku-5-5")
    a = p.parse_args()
    spec = yaml.safe_load((ROOT / "evals/nurses.yaml").read_text())
    nurses = [n for n in spec["nurses"] if a.nurse in {None, n["name"]}]
    if not nurses:
        raise SystemExit(f"No nurse called {a.nurse}")
    with ThreadPoolExecutor(5) as pool:
        days = list(pool.map(lambda n: work_day(n, ROOT / spec["record"], a.model), nurses))
    print(to_markdown(days, a.model))
    if a.send:
        for d in days:
            if d["link"]:
                send(d["link"])
    if not all(map(passed, days)):
        sys.exit(1)


if __name__ == "__main__":
    main()
