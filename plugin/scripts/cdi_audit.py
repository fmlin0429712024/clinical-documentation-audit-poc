#!/usr/bin/env python3
"""The part of the audit that has one right answer. No LLM. Needs PyYAML.

  cdi_audit.py check RECORD.json     every deterministic rule against the whole record
  cdi_audit.py evidence RECORD.json  the note sets the judgment skill reads, already paired up
  cdi_audit.py route CARD POINT=WORKER/REVIEWER ...    -> agreed | escalate_to_nurse
      e.g. route refusal recognized=documented/documented risks=evidence_gap/documented ...
"""
import json
import sys
from pathlib import Path

import yaml

RULES = Path(__file__).resolve().parents[1] / "rules"
STATUSES = {"documented", "evidence_gap"}


def load_rules() -> list[dict]:
    return yaml.safe_load((RULES / "deterministic.yaml").read_text())["rules"]


def load_cards() -> dict[str, dict]:
    cards = (yaml.safe_load(p.read_text()) for p in sorted((RULES / "use-cases").glob("*.yaml")))
    return {c["name"]: c for c in cards}


def triggered(check: dict, item: dict) -> bool | None:
    """True / False, or None when a field the rule needs is missing. Never guesses."""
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
    rows = []
    for rule in load_rules():
        items = record["clinical_treatments"] if rule["scope"] == "treatment" else [record["patient"]]
        for item in items:
            hit = triggered(rule["check"], item)
            rows.append({
                "rule": rule["id"],
                "where": item.get("treatment_date", "patient"),
                "result": {True: "finding", False: "clean", None: "insufficient_evidence"}[hit],
                **({"finding": rule["finding"], "question": rule["question"]} if hit else {}),
            })
    return rows


def evidence_sets(record: dict) -> list[dict]:
    """Pairing a nursing note with the next treatment is a date lookup, so code does it."""
    keep = ("treatment_date", "treatment_note", "follow_up_note")
    visits = sorted(({k: t.get(k) for k in keep} for t in record["clinical_treatments"]),
                    key=lambda t: t["treatment_date"])
    sets = [{"evidence": "treatment", "treatment": t} for t in visits]
    for note in record["patient"].get("nursing_notes") or []:
        after = [t for t in visits if t["treatment_date"] > note["note_date"]]
        sets.append({"evidence": "nursing_note", "nursing_note": note,
                     "next_treatment": after[0] if after else None})
    return sets


def route(worker: dict, reviewer: dict) -> dict:
    """Compare two finding sheets point by point. Any mismatch, or anything malformed, escalates."""
    card = load_cards().get(worker.get("use_case"))
    if card is None:
        return {"route": "escalate_to_nurse", "disagree_on": ["use_case"]}
    w, r = worker.get("points") or {}, reviewer.get("points") or {}

    def status(sheet: dict, point: str):
        value = sheet.get(point)
        value = value.get("status") if isinstance(value, dict) else None
        return value if value in STATUSES else None

    differ = [p for p in card["points"] if status(w, p) is None or status(w, p) != status(r, p)]
    return {"route": "escalate_to_nurse" if differ else "agreed", "disagree_on": differ}


def route_args(card: str, pairs: list[str]) -> dict:
    """Plain arguments, so a headless run needs no temporary file. Anything unreadable escalates."""
    worker, reviewer = {}, {}
    for pair in pairs:
        point, _, statuses = pair.partition("=")
        worker[point], _, reviewer[point] = statuses.partition("/")

    def sheet(points: dict) -> dict:
        return {"use_case": card, "points": {p: {"status": s} for p, s in points.items()}}
    return route(sheet(worker), sheet(reviewer))


def main(argv: list[str]) -> None:
    if len(argv) >= 2 and argv[0] == "route":
        out = route_args(argv[1], argv[2:])
    elif len(argv) == 2 and argv[0] in {"check", "evidence"}:
        record = json.loads(Path(argv[1]).read_text())
        out = check_record(record) if argv[0] == "check" else evidence_sets(record)
    else:
        raise SystemExit(__doc__)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
