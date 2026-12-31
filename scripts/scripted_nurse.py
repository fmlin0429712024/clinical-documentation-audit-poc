#!/usr/bin/env python3
"""A made-up nurse for dev: audits the batch, then rules on what waits for her. Everything she does is marked as simulated.

  SERVICE_URL=... ID_TOKEN=... python scripts/scripted_nurse.py

She knows one thing: words like "managed per protocol" say that something was done, but not what. So that doesn't count as a documented
first response. Any other dispute she leaves waiting. A script, not an AI, so she rules the same way every time.
"""
import datetime
import json
import os
import re
import urllib.parse
import urllib.request

VAGUE = re.compile(r"standing orders|usual measures|according to|per protocol|managed", re.IGNORECASE)
WHY = "It says something was done, not what. I can't tell from this what she did."


def rule(case: dict) -> dict | None:
    vague = any(VAGUE.search(entry.get("note", "")) for entry in case["log"])
    return {"mark": "not_done", "why": WHY} if case["item"] == "response" and vague else None


def call(path: str, form: dict | None = None) -> bytes:
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    request = urllib.request.Request(os.environ["SERVICE_URL"] + path, data=data, headers={"Authorization": f"Bearer {os.environ['ID_TOKEN']}"})
    return urllib.request.urlopen(request, timeout=600).read()


def main() -> None:
    start = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    call("/audit", {})
    waiting = json.loads(call("/queue"))
    ruled = 0
    for case in waiting:
        if verdict := rule(case):
            call("/decide", {"record": case["record"], "date": case["date"], "item": case["item"], "simulated": "yes", **verdict})
            ruled += 1
    print(f"{len(waiting)} disputes waited for the nurse. She ruled on {ruled}.")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write(f"wait=--wait {ruled} {start}\n")


if __name__ == "__main__":
    main()
