"""What the audit nurse changed, and the daily summary. No LLM. Called through cdi_audit.py.

The log stays where the audit ran. The summary carries counts, marks and short reasons: no record, no names, no dates of treatment.
"""
import datetime
import json
import os
import re
import secrets
from pathlib import Path
from urllib.parse import urlencode

LOG = Path(os.environ.get("CDI_AUDIT_LOG") or Path.home() / "cdi-audit-log")   # one place, whatever folder a command runs in
KINDS = {
    "ai_error": "The card is clear, the AI did not follow it",
    "card_gap": "The card says nothing about this situation",
    "standard_disputed": "She disagrees with the card itself",
    "rule_exception": "The rule was broken, but she says the care was good",
    "unknown": "No reason found",
}
MARKS = {"done", "not_done", "excused", "finding", "clean", "accepted"}
MAX_REASON, MAX_LINK = 200, 7500
MARKER = "cdi-audit-summary"
NURSE = r"[A-Za-z][A-Za-z0-9-]{0,19}"
DATE = re.compile(r"\d{4}|\b(0?[1-9]|1[0-2])[/-](0?[1-9]|[12]\d|3[01])\b"   # 88/50 is a blood pressure, 3/6 is a date
                  r"|\d+ ?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)|(jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d", re.IGNORECASE)


def today() -> str:
    return datetime.datetime.now().astimezone().date().isoformat()


def entries() -> list[dict]:
    path = LOG / f"{today()}.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def write(entry: dict) -> dict:
    LOG.mkdir(parents=True, exist_ok=True)
    with (LOG / f"{today()}.jsonl").open("a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def log_audit(record: str) -> dict:
    """One line per audit. The same record again keeps its case number: it usually means the case was hard."""
    seen = {e["record"]: e["case"] for e in entries() if e["type"] == "audit"}
    name = Path(record).name
    return write({"type": "audit", "record": name, "case": seen.get(name, len(seen) + 1)})


def identifies(reason: str, record: dict) -> bool:
    known = [str(v) for v in record.get("patient", {}).values() if isinstance(v, str) and 2 < len(v) < 40]
    return bool(DATE.search(reason)) or any(v.lower() in reason.lower() for v in known)


def log_correction(record: str, treatment: str, item: str, ai: str, nurse: str, kind: str, reason: str, words: str,
                   items: set[str]) -> dict:
    problems = []
    if item not in items:
        problems.append(f"unknown item {item}; use one of {sorted(items)}")
    if ai not in MARKS or nurse not in MARKS:
        problems.append(f"marks must be among {sorted(MARKS)}")
    changed_before = any(e["type"] == "correction" and (e["treatment"], e["item"]) == (treatment, item) for e in entries())
    if ai == nurse and not changed_before:
        problems.append("both marks are the same, so there is nothing to change")
    if kind not in KINDS:
        problems.append(f"kind must be one of {sorted(KINDS)}")
    if len(reason) > MAX_REASON:
        problems.append(f"reason is over {MAX_REASON} characters")
    if identifies(reason, json.loads(Path(record).read_text())):
        problems.append("reason names a patient, a record or a date; say it without")
    cases = [e["case"] for e in entries() if e["type"] == "audit" and e["record"] == Path(record).name]
    if not cases:
        problems.append("log the audit of this record first")
    if problems:
        raise SystemExit("Not logged: " + "; ".join(problems))
    return write({"type": "correction", "case": cases[-1], "treatment": treatment, "item": item, "ai": ai, "nurse": nurse,
                  "kind": kind, "reason": reason, "words": words})


def summary(log: list[dict], report: str, version: str, nurse: str) -> dict:
    """The only thing that is sent. Her words, the record name and the treatment stay in the log."""
    final = {}   # her last word on each item counts; the AI's first mark is kept
    for e in log:
        if e["type"] == "correction":
            key = (e["case"], e["treatment"], e["item"])
            final[key] = {**e, "ai": final.get(key, e)["ai"]}
    changed = [{k: e[k] for k in ("case", "item", "ai", "nurse", "kind", "reason")} for e in final.values()
               if e["ai"] != e["nurse"]]
    return {"report": report, "date": today(), "nurse": nurse, "plugin": version,
            "audits": len({e["case"] for e in log if e["type"] == "audit"} | {c["case"] for c in changed}),
            "changed": len({c["case"] for c in changed}), "corrections": changed}


def body(s: dict) -> str:
    lines = [f"**{s['nurse']}: {s['audits']} audited, {s['changed']} with changes, {len(s['corrections'])} marks changed.** Plugin {s['plugin']}.", ""]
    if s["corrections"]:
        lines += ["| Case | Item | AI | Nurse | Kind | Reason |", "|---|---|---|---|---|---|"]
        lines += [f"| {c['case']} | {c['item']} | {c['ai']} | {c['nurse']} | {c['kind']} | {c['reason'].replace('|', '/')} |"
                  for c in s["corrections"]]
    return "\n".join([*lines, "", f"```json {MARKER}", json.dumps(s, ensure_ascii=False, separators=(",", ":")), "```"])


def wrap_up(repository: str, version: str, nurse: str = "unnamed") -> dict:
    """Everything since the last summary. Nothing new: the last link again, in case it was never used."""
    if not re.fullmatch(NURSE, nurse):
        raise SystemExit("Use a first name or a number like nurse-3.")
    log = entries()
    sent = [i for i, e in enumerate(log) if e["type"] == "summary"]
    fresh = log[sent[-1] + 1:] if sent else log
    if not fresh:
        return log[sent[-1]] if sent else {"type": "summary", "summary": None, "link": None}
    s = summary(fresh, secrets.token_hex(3), version, nurse)
    query = {"title": f"Daily audit summary: {s['nurse']}, {s['date']}", "body": body(s)}
    link = f"{repository}/issues/new?{urlencode(query)}"
    out = {"type": "summary", "summary": s, "link": link}
    if len(link) > MAX_LINK:   # GitHub refuses very long links
        page = LOG / f"summary-{s['report']}.md"
        page.write_text(body(s))
        out.update(link=f"{repository}/issues/new?{urlencode({'title': query['title']})}", paste=str(page))
    return write(out)
