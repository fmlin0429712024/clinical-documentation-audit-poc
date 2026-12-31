#!/usr/bin/env python3
"""Once a week: do the nurse's rulings show a pattern? If so, open one issue per item. Code counts, a person decides.

  python scripts/count_rulings.py cdi_audit_dev                 reads the table with bq, opens issues with gh
  python scripts/count_rulings.py cdi_audit_dev --wait 4 TIME   first waits until 4 rulings made since TIME are in the table
"""
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))
from audit import NAMES

ENOUGH, SAME_WAY = 3, 2 / 3
WHERE = {"reviewer": ("She sides with the second AI: the first one keeps making this mistake.", "`plugin/agents/audit-worker.md`"),
         "worker": ("She sides with the first AI: the second one raises false alarms.", "`plugin/agents/audit-reviewer.md`"),
         "neither": ("She sides with neither: both read the card differently from her.", "the card, `plugin/rules/use-cases/`"),
         "split": ("She goes both ways: the card doesn't settle this.", "nothing yet. People agree on the rule first, then it goes into the card")}


def pattern(rulings: list[dict]) -> str | None:
    """Rulings on one item -> whose side she takes, "split", or None if there are too few. One case counts once: the last ruling."""
    last = {(r["record"], r["treatment"]): r["sided_with"] for r in sorted(rulings, key=lambda r: r["at"])}
    if len(last) < ENOUGH:
        return None
    side, n = Counter(last.values()).most_common(1)[0]
    return side if n / len(last) >= SAME_WAY else "split"


def plain(text) -> str:
    return " ".join(str(text or "").replace("`", "'").replace("|", "/").split())


def issue(item: str, side: str, rulings: list[dict]) -> tuple[str, str]:
    last = list({(r["record"], r["treatment"]): r for r in sorted(rulings, key=lambda r: r["at"])}.values())
    means, look = WHERE[side]
    rows = [f"| {r['record']}, {r['treatment']} | {r['worker']} | {r['reviewer']} | **{r['nurse']}** | `{plain(r['nurse_why'])}` | {r['version']} |" for r in last]
    return f"Pattern: {NAMES.get(item, item)}, {len(last)} rulings", "\n".join([
        *(["*Simulated: fictional records and a scripted nurse. It shows that the loop works, not how often this happens.*", ""]
          if all(str(r["simulated"]).lower() == "true" for r in last) else []),
        f"**{means}** Where to look first: {look}.", "",
        "| Case | First AI | Second AI | Nurse | In her words | Version |", "|---|---|---|---|---|---|", *rows, "",
        "**To close this:**", "- [ ] A person agrees that the nurse is right", "- [ ] The fix, and one of these cases in the gold set (practice pile)",
        "- [ ] Offline evals: this is fixed, and nothing else got worse", "", "Closed too early? If the disputes go on, next week's count opens a new one."])


def run(*args: str) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def query(dataset: str, sql: str) -> list[dict]:
    table = f"`{os.environ['PROJECT']}.{dataset}.run_googleapis_com_stdout`"
    return json.loads(run("bq", "query", "--quiet", "--nouse_legacy_sql", "--format=json", "--max_rows=5000", sql.replace("TABLE", table)) or "[]")


def wait(arrived, expected: int, minutes: int = 10, pause=time.sleep) -> None:
    """The log takes seconds or minutes to reach the table. Counting too early would miss some, so wait, or fail loudly."""
    for _ in range(minutes * 3):
        if arrived() >= expected:
            return
        pause(20)
    sys.exit(f"Only {arrived()} of {expected} rulings reached the table within {minutes} minutes. Nothing was counted.")


def main() -> None:
    dataset = sys.argv[1]
    if sys.argv[2:3] == ["--wait"]:
        expected, since = int(sys.argv[3]), sys.argv[4]
        sql = f"SELECT COUNT(*) AS n FROM TABLE WHERE jsonPayload.event = 'ruled' AND timestamp >= TIMESTAMP('{since}')"
        wait(lambda: int(query(dataset, sql)[0]["n"]), expected)
    fields = ["at", "record", "treatment", "item", "nurse", "nurse_why", "sided_with", "worker", "reviewer", "version", "simulated"]
    rulings = query(dataset, f"SELECT {', '.join('jsonPayload.' + f for f in fields)} FROM TABLE WHERE jsonPayload.event = 'ruled'")
    versions = query(dataset, "SELECT jsonPayload.version, MIN(timestamp) AS since, COUNT(*) AS audited, COUNTIF(jsonPayload.result = 'nurse') AS to_nurse "
                              "FROM TABLE WHERE jsonPayload.event = 'audited' GROUP BY 1 ORDER BY since DESC LIMIT 8")
    print("### Is it getting better?\n\n| Version | Treatments audited | Went to the nurse |\n|---|--:|--:|")
    for v in versions:
        print(f"| {v['version']} | {v['audited']} | {v['to_nurse']} ({int(v['to_nurse']) / int(v['audited']):.0%}) |")

    known = json.loads(run("gh", "issue", "list", "--label", "pattern", "--state", "all", "--limit", "200", "--json", "title,state,closedAt"))
    print("\n### Patterns\n")
    for item in sorted({r["item"] for r in rulings}):
        name = NAMES.get(item, item)
        earlier = [k for k in known if k["title"].startswith(f"Pattern: {name},")]
        if any(k["state"] == "OPEN" for k in earlier):
            print(f"- {name}: already has an open issue.")
            continue
        closed = max((k["closedAt"] for k in earlier), default="")   # only rulings since the last fix count as new evidence
        new = [r for r in rulings if r["item"] == item and r["at"][:19] > closed[:19]]
        if side := pattern(new):
            title, body = issue(item, side, new)
            print(f"- {name}: {run('gh', 'issue', 'create', '--title', title, '--body', body, '--label', 'pattern').strip()}")
        else:
            print(f"- {name}: {len({(r['record'], r['treatment']) for r in new})} new, not a pattern yet.")
    if not rulings:
        print("- No rulings yet.")


if __name__ == "__main__":
    main()
