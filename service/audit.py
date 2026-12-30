"""The harness: the same audit as the plugin, with the order fixed in code instead of in a skill.

  python service/audit.py data/synthetic-record.json

Rules, card, prompts and scoring are read from plugin/. The model is asked two questions per treatment, nothing else.
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "plugin"
sys.path.insert(0, str(PLUGIN / "scripts"))
import cdi_audit

NAMES = {"response": "First response", "physician": "Physician call", "decision": "Reason for the decision",
         "symptoms": "How the patient felt", "next_step": "Next step when the first wasn't enough",
         "orders": "Physician's orders", "cause": "Likely cause", "handoff": "Handoff"}


def prompt(role: str) -> str:
    return (PLUGIN / f"agents/audit-{role}.md").read_text().split("---", 2)[2].strip()


def sheet_schema(card: dict) -> dict:
    """Every item on the card, no others, and only the marks the card allows."""
    def item(spec):
        marks = ["done", "not_done"] + (["excused"] if "excused" in spec else [])
        return {"type": "object", "required": ["status", "why"],
                "properties": {"status": {"type": "string", "enum": marks}, "why": {"type": "string"}}}
    return {"type": "object", "required": ["items"], "properties": {"items": {
        "type": "object", "required": list(card["items"]),
        "properties": {name: item(spec) for name, spec in card["items"].items()}}}}


def marks(sheet: dict) -> dict:
    items = sheet.get("items")
    return {k: v.get("status") for k, v in items.items() if isinstance(v, dict)} if isinstance(items, dict) else {}


def judge(evidence: dict, ask, say=lambda line: None) -> dict:
    """One treatment: the worker fills in the card, the reviewer challenges it, code compares."""
    card, treatment = cdi_audit.load_cards()[evidence["card"]], evidence["treatment"]
    packet, schema = {"treatment": treatment, "card": card}, sheet_schema(card)

    def ask_role(role: str, content: dict) -> dict:
        start = time.monotonic()
        sheet = ask(prompt(role), content, schema)
        if not marks(sheet):  # an unreadable answer is a slip, so ask once more. A judgment is never re-asked.
            sheet = ask(prompt(role), content, schema)
        say(f"{role:<8} {treatment['treatment_date']}  {time.monotonic() - start:.1f}s")
        return sheet if marks(sheet) else {"items": {}}

    worker = ask_role("worker", packet)
    reviewer = ask_role("reviewer", {**packet, "worker_sheet": worker})
    return {"treatment": treatment, "card": card, "worker": worker["items"], "reviewer": reviewer["items"],
            **cdi_audit.score(evidence["card"], marks(worker), marks(reviewer))}


def audit(record: dict, ask, say=lambda line: None) -> dict:
    rules = cdi_audit.check_record(record)
    say(f"rules    {len(rules)} checks, {sum(r['result'] == 'finding' for r in rules)} findings")
    with ThreadPoolExecutor(4) as pool:
        judged = list(pool.map(lambda e: judge(e, ask, say), cdi_audit.evidence_sets(record)))
    return {"record": record["record_id"], "rules": rules, "judged": judged}


def report(result: dict) -> str:
    """Written by code, so every number and quote is the one that was scored."""
    def mark(j, who, item):
        settled = cdi_audit.settle(j["card"], marks({"items": j[who]}))
        return (settled[item] or "no answer").replace("_", " ")

    def why(j, who, item):
        return (j[who].get(item) or {}).get("why", "")
    lines = [f"# Audit of {result['record']}", "", "Fictional data. A draft for the audit nurse, not a clinical, coding or payment decision.",
             "", "## Findings"]
    found = [f"- **{r['where']}:** {r['finding']}." for r in result["rules"] if r["result"] == "finding"]
    gaps = sorted({r["where"] for r in result["rules"] if r["result"] == "insufficient_evidence"})
    found += [f"- **{where}:** some fields are empty, so not every rule could be checked." for where in gaps]
    for j in result["judged"]:
        if j["result"] == "finding":
            for i in sorted(j["problems"], key=lambda i: not j["card"]["items"][i].get("critical")):
                found.append(f"- **{j['treatment']['treatment_date']}:** {NAMES.get(i, i)}. {why(j, 'worker', i)}")
    lines += found or ["None."]
    lines += ["", "## Scorecards", "The score is how far the two auditors agree. It is not a grade for the treating nurse."]
    for j in result["judged"]:
        lines += ["", f"**{j['treatment']['treatment_date']}**: {j['agreement']:.0%} agreement, result: **{j['result']}**", "",
                  "| Item | Weight | Worker | Reviewer |", "|---|---|---|---|"]
        lines += [f"| {NAMES.get(i, i)} | {'critical' if spec.get('critical') else 'ordinary'} | {mark(j, 'worker', i)} "
                  f"| {mark(j, 'reviewer', i)} |" for i, spec in j["card"]["items"].items()]
        if j["result"] != "nurse":
            lines += [f"\nNoted, not decided: {NAMES.get(i, i)}." for i in j["disputed"]]
    lines += ["", "## For the audit nurse to decide"]
    queue = [j for j in result["judged"] if j["result"] == "nurse"]
    for j in queue:
        lines += ["", f"**{j['treatment']['treatment_date']}**, look here first:"]
        for i in j["disputed"]:
            sides = [f"{who.capitalize()}: {mark(j, who, i)}. {why(j, who, i)}" for who in ("worker", "reviewer")]
            lines.append(f"- {NAMES.get(i, i)}. {' '.join(sides)}")
        lines += ["", "The whole log:", ""]
        lines += [f"- {e['minute']} min: {e.get('bp', '')} {e.get('note', '')}".rstrip() for e in j["treatment"]["log"]]
    return "\n".join(lines + ([] if queue else ["Nothing."]))


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    import gemini
    record = json.loads(Path(sys.argv[1]).read_text())

    def say(line: str) -> None:
        print(line, file=sys.stderr, flush=True)
    say(f"model    {gemini.MODEL}")
    try:
        result = audit(record, gemini.connect(), say)
    except gemini.FAILURES as problem:
        sys.exit(f"The audit stopped, nothing was scored. {problem}")
    print("\n" + report(result))


if __name__ == "__main__":
    main()
