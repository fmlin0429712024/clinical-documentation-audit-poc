#!/usr/bin/env python3
"""Daily summaries arrive as issues. For each open one: add a row to the table, and open one issue per correction.

  intake_feedback.py path/to/daily.csv     prints the numbers of the summaries it has counted

Run by .github/workflows/feedback.yml. The text comes from outside, so nothing in it is trusted before it is checked.
"""
import csv
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugin/scripts"))
import cdi_audit
import cdi_feedback

COLUMNS = ["date", "nurse", "records_audited", "records_changed", "marks_changed", "plugin", "report"]
SHAPES = {"nurse": cdi_feedback.NURSE, "report": r"[0-9a-f]{6}", "date": r"\d{4}-\d{2}-\d{2}", "plugin": r"\d+\.\d+\.\d+"}


def parse(body: str) -> dict:
    found = re.search(rf"```json {cdi_feedback.MARKER}\s*\n(.*?)\n```", body.replace("\r\n", "\n"), re.DOTALL)
    if not found:
        raise ValueError("no summary in this issue")
    s = json.loads(found[1])
    for key, shape in SHAPES.items():
        if not re.fullmatch(shape, str(s[key])):
            raise ValueError(f"bad {key}")
    if not (type(s["audits"]) is type(s["changed"]) is int and 0 <= s["changed"] <= s["audits"] <= 500):
        raise ValueError("counts don't add up")
    if len({c["case"] for c in s["corrections"]}) != s["changed"] or len(s["corrections"]) > 50:
        raise ValueError("corrections don't match the counts")
    items = cdi_audit.known_items()
    for c in s["corrections"]:
        if type(c["case"]) is not int or c["item"] not in items or c["kind"] not in cdi_feedback.KINDS \
                or not {c["ai"], c["nurse"]} <= cdi_feedback.MARKS or len(c["reason"]) > cdi_feedback.MAX_REASON:
            raise ValueError("bad correction")
    return s


def plain(text: str) -> str:
    """Someone else's sentence, shown as text: no mentions, no formatting, one line."""
    return re.sub(r"[`\r\n]+", " ", text).strip()


def correction_issue(c: dict, s: dict, source: str) -> tuple[str, str]:
    title = f"{s['nurse']} corrected {c['item']}: AI said {c['ai']}, she said {c['nurse']}"
    return title, "\n".join([
        "| | |", "|---|---|",
        f"| Item | `{c['item']}` |", f"| AI | `{c['ai']}` |", f"| Audit nurse | `{c['nurse']}` |",
        f"| Kind | {cdi_feedback.KINDS[c['kind']]} |", f"| Plugin | {s['plugin']} |", f"| From | #{source}, case {c['case']} |", "",
        f"**Reason:** `{plain(c['reason']) or 'none given'}`", "",
        "**To decide:** is she right? If so, fix the card or the instructions, and add a fictional case like this to the exam, in one PR.",
        "One nurse's view is evidence, not yet the standard."])


def add_row(table: Path, s: dict) -> bool:
    """False if this report is already in the table."""
    rows = list(csv.reader(table.open()))[1:] if table.exists() else []
    if any(r[-1] == s["report"] for r in rows):
        return False
    table.parent.mkdir(parents=True, exist_ok=True)
    with table.open("w", newline="") as f:
        new = [s["date"], s["nurse"], s["audits"], s["changed"], len(s["corrections"]), s["plugin"], s["report"]]
        csv.writer(f, lineterminator="\n").writerows([COLUMNS, *rows, new])
    return True


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def may_report(issue: dict) -> bool:
    """Anyone can open an issue here. Only people who work on this repo, and its own scripted nurses, feed the table."""
    return issue["author_association"] in {"OWNER", "MEMBER", "COLLABORATOR"} or simulated(issue)


def simulated(issue: dict) -> bool:
    return issue["user"]["login"] == "github-actions[bot]"


def main(table: str) -> None:
    issues = json.loads(gh("api", f"repos/{os.environ['GH_REPO']}/issues?state=open&per_page=100"))
    waiting = [i for i in issues if i["title"].startswith("Daily audit summary:") and "pull_request" not in i and may_report(i)]
    gh("label", "create", "customer", "--force", "--color", "0E8A16", "--description", "From use")
    gh("label", "create", "simulated", "--force", "--color", "C5DEF5", "--description", "From a scripted nurse in CI")
    for issue in reversed(waiting):   # oldest first
        try:
            s = parse(issue["body"] or "")
        except (ValueError, KeyError, TypeError) as error:
            print(f"#{issue['number']} left open: {error}", file=sys.stderr)
            continue
        if add_row(Path(table), s):
            for c in s["corrections"]:
                title, text = correction_issue(c, s, str(issue["number"]))
                gh("issue", "create", "--title", title, "--body", text, "--label", "customer",
                   *(["--label", "simulated"] if simulated(issue) else []))
        print(issue["number"])


if __name__ == "__main__":
    main(sys.argv[1])
