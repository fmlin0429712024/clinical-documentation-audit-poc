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
    now = datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds")
    print(json.dumps({"event": event, "at": now, "version": os.environ.get("VERSION", "local"), **fields}), flush=True)


def ruling(case: dict, record: str, item: str, mark: str, why: str) -> dict:
    """What one ruling leaves behind: three marks, three reasons, and whose side she took. She gives only the first two fields."""
    worker, reviewer = (case[who].get(item) or {} for who in ("worker", "reviewer"))
    sides = {worker.get("status"): "worker", reviewer.get("status"): "reviewer"}
    return {"nurse": mark, "nurse_why": why, "sided_with": sides.get(mark, "neither"),
            "worker": worker.get("status"), "worker_why": worker.get("why"),
            "reviewer": reviewer.get("status"), "reviewer_why": reviewer.get("why"),
            "record": record, "treatment": case["treatment"]["treatment_date"], "situation": case["card"]["name"], "item": item}


def whys(items: dict) -> dict:
    return {i: v.get("why") for i, v in items.items() if isinstance(v, dict)}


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
                worker_marks=audit.marks({"items": j["worker"]}), reviewer_marks=audit.marks({"items": j["reviewer"]}),
                worker_whys=whys(j["worker"]), reviewer_whys=whys(j["reviewer"]))
    return redirect("/", 303)


@app.get("/queue")
def queue():
    """What still waits for a ruling, for the scripted nurse."""
    return [{"record": r, "date": j["treatment"]["treatment_date"], "item": i, "log": j["treatment"]["log"]}
            for r, res in results.items() for j in res["judged"] if j["result"] == "nurse"
            for i in j["disputed"] if (r, j["treatment"]["treatment_date"], i) not in decisions]


@app.post("/decide")
def decide():
    f = request.form
    key = (f.get("record"), f.get("date"), f.get("item"))
    case = next((j for j in results.get(key[0], {}).get("judged", []) if j["treatment"]["treatment_date"] == key[1]), None)
    if case is None or key[2] not in case["card"]["items"] or f.get("mark") not in MARKS:
        abort(400)
    decisions[key] = {"mark": f["mark"], "why": f.get("why", "")[:200]}
    log("ruled", simulated=f.get("simulated") == "yes", **ruling(case, key[0], key[2], **decisions[key]))
    return redirect("/", 303)


@app.get("/health")
def health():
    return {"ok": True}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "8080")))
