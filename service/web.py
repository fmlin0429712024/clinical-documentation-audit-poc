"""One page: audit a batch of records, and show the audit nurse only what needs her.

  .venv/bin/python service/web.py        then open http://localhost:8080

What is on the page lives in memory, so a restart clears it. What must last goes to the log: one JSON line per event on
standard output, which Cloud Run keeps by itself.
"""
import datetime
import json
import os
from pathlib import Path

import audit
from flask import Flask, abort, redirect, render_template, request

BATCH = Path(__file__).resolve().parents[1] / "data/batch"
MARKS = {"done": "done", "not_done": "not done", "excused": "excused"}
app = Flask(__name__)
results: dict[str, dict] = {}     # record id -> audit result
decisions: dict[tuple, dict] = {}  # (record, treatment date, item) -> what the nurse decided


def log(event: str, **fields) -> None:
    print(json.dumps({"event": event, "at": datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), **fields}), flush=True)


def connect():
    import gemini
    return gemini.connect(), gemini.MODEL


@app.get("/")
def page():
    judged = [{"record": r, "date": j["treatment"]["treatment_date"], **j} for r, res in results.items() for j in res["judged"]]
    rules = [{"record": r, **row} for r, res in results.items() for row in res["rules"] if row["result"] == "finding"]
    return render_template("page.html", waiting=len(list(BATCH.glob("*.json"))), results=results, rules=rules, judged=judged,
                           queue=[j for j in judged if j["result"] == "nurse"], names=audit.NAMES, marks=MARKS, decisions=decisions)


@app.post("/audit")
def run():
    ask, model = connect()
    for path in sorted(BATCH.glob("*.json")):
        record = json.loads(path.read_text())
        result = audit.audit(record, ask)
        results[result["record"]] = result
        for j in result["judged"]:
            log("audited", record=result["record"], treatment=j["treatment"]["treatment_date"], model=model, result=j["result"],
                agreement=j["agreement"], disputed=j["disputed"], problems=j["problems"],
                worker=audit.marks({"items": j["worker"]}), reviewer=audit.marks({"items": j["reviewer"]}))
    return redirect("/", 303)


@app.post("/decide")
def decide():
    f = request.form
    key = (f.get("record"), f.get("date"), f.get("item"))
    case = next((j for j in results.get(key[0], {}).get("judged", []) if j["treatment"]["treatment_date"] == key[1]), None)
    if case is None or key[2] not in case["card"]["items"] or f.get("mark") not in MARKS:
        abort(400)
    decisions[key] = {"mark": f["mark"], "why": f.get("why", "")[:200]}
    log("decided", record=key[0], treatment=key[1], item=key[2], nurse=f["mark"], why=decisions[key]["why"],
        worker=audit.marks({"items": case["worker"]}).get(key[2]), reviewer=audit.marks({"items": case["reviewer"]}).get(key[2]))
    return redirect("/", 303)


@app.get("/health")
def health():
    return {"ok": True}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "8080")))
