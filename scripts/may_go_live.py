#!/usr/bin/env python3
"""May this version go to production? Reads the newest score on the scoreboard. No score for this version and model: no.

  python scripts/may_go_live.py gemini-3.8-flash
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# How much may be missed on the locked pile. The demo holds fictional records only, so its line is wider.
# With real records it is 5%, see docs/1-inception/hypotheses.yaml. No version is there yet.
DEMO_LINE, REAL_LINE = 15, 5


def decide(board: str, version: str, model: str) -> tuple[bool, str]:
    rows = [[c.strip() for c in line.strip("| \n").split("|")] for line in board.splitlines() if line.startswith("| 20")]
    mine = [r for r in rows if r[1] == version and r[2] == model]
    if not mine:
        return False, f"Version {version} with {model} has not taken the exam. Score it first."
    missed = int(mine[-1][5].rstrip("%"))
    real = "under" if missed <= REAL_LINE else "over"
    return missed <= DEMO_LINE, (f"Version {version} with {model} missed {missed}% on the locked pile. Line for the demo, fictional records only: "
                                 f"{DEMO_LINE}%. It is {real} the {REAL_LINE}% line for real records.")


def main() -> None:
    version = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())["version"]
    ok, reason = decide((ROOT / "evals/scoreboard.md").read_text(), version, sys.argv[1])
    print(reason)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
