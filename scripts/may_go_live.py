#!/usr/bin/env python3
"""May this code go to production? Only if exactly this code has taken the exam, with this model, and scored well enough.

The exam writes a fingerprint of the files that decide a mark next to its score. Here it is taken again. If one letter changed, it differs.

  python scripts/may_go_live.py gemini-3.8-flash
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# How much may be missed on the locked pile. The demo holds fictional records only, so its line is wider.
# With real records it is 5%, see docs/1-inception/hypotheses.yaml. No version is there yet.
DEMO_LINE, REAL_LINE = 15, 5
# Whatever can change a mark: the prompts, the card, the scoring, the harness, the model's connection and its library.
DECIDES_A_MARK = ["plugin/agents/*.md", "plugin/rules/use-cases/*.yaml", "plugin/scripts/cdi_audit.py",
                  "service/audit.py", "service/gemini.py", "service/requirements.txt"]


def fingerprint(root: Path = ROOT) -> str:
    seal = hashlib.sha256()
    for pattern in DECIDES_A_MARK:
        files = sorted(root.glob(pattern))
        if not files:
            raise SystemExit(f"Nothing matches {pattern}. Was it moved? Then DECIDES_A_MARK has to follow.")
        for file in files:
            seal.update(f"{file.relative_to(root).as_posix()}\0".encode() + file.read_bytes() + b"\0")
    return seal.hexdigest()[:12]


def decide(board: str, code: str, model: str) -> tuple[bool, str]:
    rows = [[c.strip() for c in line.strip("| \n").split("|")] for line in board.splitlines() if line.startswith("| 20")]
    mine = [r for r in rows if r[2] == model and r[-1] == code]
    if not mine:
        return False, f"This code ({code}) has not taken the exam with {model}. Score it first."
    missed = int(mine[-1][5].rstrip("%"))
    real = "under" if missed <= REAL_LINE else "over"
    return missed <= DEMO_LINE, (f"This code ({code}) with {model} missed {missed}% on the locked pile. Line for the demo, fictional records only: "
                                 f"{DEMO_LINE}%. It is {real} the {REAL_LINE}% line for real records.")


def main() -> None:
    ok, reason = decide((ROOT / "evals/scoreboard.md").read_text(), fingerprint(), sys.argv[1])
    print(reason)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
