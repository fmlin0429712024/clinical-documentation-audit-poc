#!/usr/bin/env python3
"""The part of the audit that has one right answer. No LLM. Needs PyYAML.

  cdi-audit check RECORD.json       every deterministic rule against the whole record
  cdi-audit evidence RECORD.json    the treatments with low blood pressure, ready for the judgment skill
  cdi-audit score CARD ITEM=WORKER/REVIEWER ...    the scorecard: pass, or to the nurse
      e.g. score hypotension response=done/done physician=excused/not_done ...
"""
import json
import sys
from pathlib import Path

import yaml

RULES = Path(__file__).resolve().parents[1] / "rules"
STATUSES = {"done", "not_done", "excused"}
ORDINARY_LIMIT = 2  # this many ordinary problems send the record to the nurse


def load_rules() -> dict:
    return yaml.safe_load((RULES / "deterministic.yaml").read_text())


def load_cards() -> dict[str, dict]:
    cards = (yaml.safe_load(p.read_text()) for p in sorted((RULES / "use-cases").glob("*.yaml")))
    return {c["name"]: c for c in cards}


def systolic(entry: dict) -> int:
    return int(entry["bp"].split("/")[0])


def readings(treatment: dict) -> list[dict]:
    return [e for e in treatment.get("log") or [] if e.get("bp")]


def longest_low_gap(treatment: dict, low: int) -> int:
    """Longest wait after a low reading, until the next reading or the end of treatment."""
    log = readings(treatment)
    ends = [e["minute"] for e in log[1:]] + [treatment["completed_minutes"]]
    return max((end - e["minute"] for e, end in zip(log, ends) if systolic(e) < low), default=0)


def triggered(check: dict, item: dict, low: int) -> bool | None:
    """True / False, or None when a field the rule needs is missing. Never guesses."""
    if "low_gap" in check:
        if item.get("log") is None or item.get("completed_minutes") is None:
            return None
        return longest_low_gap(item, low) > check["gt"]
    keys = check.get("minus") or [check.get("field") or check.get("count")]
    if any(item.get(k) is None for k in keys):
        return None
    if "minus" in check:
        return item[keys[0]] - item[keys[1]] >= check["gte"]
    if "count" in check:
        return len(item[keys[0]]) < check["lt"]
    return item[keys[0]] == check["eq"]


def check_record(record: dict) -> list[dict]:
    """One row per (rule, item) pair, so a clean audit proves every pair was looked at."""
    book, rows = load_rules(), []
    for rule in book["rules"]:
        items = record["clinical_treatments"] if rule["scope"] == "treatment" else [record["patient"]]
        for item in items:
            hit = triggered(rule["check"], item, book["low_systolic"])
            rows.append({
                "rule": rule["id"],
                "where": item.get("treatment_date", "patient"),
                "result": {True: "finding", False: "clean", None: "insufficient_evidence"}[hit],
                **({"finding": rule["finding"]} if hit else {}),
            })
    return rows


def evidence_sets(record: dict) -> list[dict]:
    """Which treatments had low blood pressure is a number, so code picks them."""
    low = load_rules()["low_systolic"]
    return [{"card": "hypotension", "treatment": t} for t in record["clinical_treatments"]
            if any(systolic(e) < low for e in readings(t))]


def score(card_name: str, worker: dict, reviewer: dict) -> dict:
    """The scorecard. worker and reviewer map each item to a status.

    An item is a problem when either of them says not_done, or gives no usable status.
    One critical problem, or ORDINARY_LIMIT ordinary ones, sends the whole record to the nurse.
    """
    card = load_cards().get(card_name)
    if card is None:
        return {"result": "nurse", "score": None, "critical": ["unknown card"], "ordinary": [], "disputed": []}

    def problem(item: str) -> bool:
        return any(s.get(item) not in STATUSES or s[item] == "not_done" for s in (worker, reviewer))
    problems = [i for i in card["items"] if problem(i)]
    critical = [i for i in problems if card["items"][i].get("critical")]
    ordinary = [i for i in problems if i not in critical]
    total = len(card["items"])
    return {"result": "nurse" if critical or len(ordinary) >= ORDINARY_LIMIT else "pass",
            "score": f"{total - len(problems)}/{total}", "critical": critical, "ordinary": ordinary,
            "disputed": [i for i in card["items"] if worker.get(i) != reviewer.get(i)]}


def score_args(card: str, pairs: list[str]) -> dict:
    """Plain arguments, so a headless run needs no temporary file."""
    worker, reviewer = {}, {}
    for pair in pairs:
        item, _, statuses = pair.partition("=")
        worker[item], _, reviewer[item] = statuses.partition("/")
    return score(card, worker, reviewer)


def main(argv: list[str]) -> None:
    if len(argv) >= 2 and argv[0] == "score":
        out = score_args(argv[1], argv[2:])
    elif len(argv) == 2 and argv[0] in {"check", "evidence"}:
        record = json.loads(Path(argv[1]).read_text())
        out = check_record(record) if argv[0] == "check" else evidence_sets(record)
    else:
        raise SystemExit(__doc__)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
