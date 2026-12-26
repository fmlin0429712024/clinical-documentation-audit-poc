#!/usr/bin/env python3
"""The part of the audit that has one right answer. No LLM. Needs PyYAML.

  cdi_audit.py check RECORD.json       every deterministic rule against the whole record
  cdi_audit.py evidence RECORD.json    the treatments with low blood pressure, ready for the judgment skill
  cdi_audit.py score CARD ITEM=WORKER/REVIEWER ...    the scorecard: pass, finding, or nurse
      e.g. score hypotension response=done/done physician=excused/not_done ...

After the audit (cdi_feedback.py):
  cdi_audit.py log RECORD.json         note that this record was audited
  cdi_audit.py correct RECORD.json TREATMENT ITEM AI_MARK NURSE_MARK KIND "REASON" "HER WORDS"
  cdi_audit.py wrapup [NURSE]          today's summary, and a link that opens it as a filled-in GitHub issue
"""
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is missing. Run: pip install pyyaml")

import cdi_feedback

RULES = Path(__file__).resolve().parents[1] / "rules"
STATUSES = {"done", "not_done", "excused"}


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


def verdict(status) -> str | None:
    """done and excused both mean the item is fine. None = no usable status."""
    return {"done": "ok", "excused": "ok", "not_done": "problem"}.get(status)


def settle(card: dict, sheet: dict) -> dict:
    """An item with `only_if` applies only when that other item is done. Otherwise there is nothing to judge: excused."""
    return {i: "excused" if spec.get("only_if") and sheet.get(spec["only_if"]) != "done" else sheet.get(i)
            for i, spec in card["items"].items()}


def score(card_name: str, worker: dict, reviewer: dict) -> dict:
    """The scorecard. worker and reviewer map each item to a status.

    The score is how far the two auditors agree. It does not grade the nurse who wrote the log, and it does not
    care how serious the case is. Two auditors who agree on a bad case have settled it: that is a finding.
    A disputed critical item, or a score under the card's pass mark, goes to the audit nurse.
    """
    card = load_cards().get(card_name)
    if card is None:
        return {"result": "nurse", "agreement": 0.0, "disputed": ["unknown card"], "problems": []}
    items = card["items"]
    worker, reviewer = settle(card, worker), settle(card, reviewer)
    pairs = {i: (verdict(worker.get(i)), verdict(reviewer.get(i))) for i in items}
    disputed = [i for i, (w, r) in pairs.items() if w is None or w != r]
    problems = [i for i, pair in pairs.items() if pair == ("problem", "problem")]
    agreement = 1 - len(disputed) / len(items)
    escalate = agreement < card["pass_mark"] or any(items[i].get("critical") for i in disputed)
    return {"result": "nurse" if escalate else "finding" if problems else "pass",
            "agreement": round(agreement, 3), "disputed": disputed, "problems": problems}


def score_args(card: str, pairs: list[str]) -> dict:
    """Plain arguments, so a headless run needs no temporary file."""
    worker, reviewer = {}, {}
    for pair in pairs:
        item, _, statuses = pair.partition("=")
        worker[item], _, reviewer[item] = statuses.partition("/")
    return score(card, worker, reviewer)


def known_items() -> set[str]:
    return {i for card in load_cards().values() for i in card["items"]} | {r["id"] for r in load_rules()["rules"]}


def main(argv: list[str]) -> None:
    if len(argv) >= 2 and argv[0] == "score":
        out = score_args(argv[1], argv[2:])
    elif len(argv) == 2 and argv[0] in {"check", "evidence"}:
        record = json.loads(Path(argv[1]).read_text())
        out = check_record(record) if argv[0] == "check" else evidence_sets(record)
    elif len(argv) == 2 and argv[0] == "log":
        out = cdi_feedback.log_audit(argv[1])
    elif len(argv) == 9 and argv[0] == "correct":
        out = cdi_feedback.log_correction(*argv[1:], items=known_items())
    elif len(argv) in {1, 2} and argv[0] == "wrapup":
        plugin = json.loads((RULES.parent / ".claude-plugin/plugin.json").read_text())
        out = cdi_feedback.wrap_up(plugin["repository"], plugin["version"], *argv[1:])
    else:
        raise SystemExit(__doc__)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
