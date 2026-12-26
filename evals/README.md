# Evals (never shipped)

| Layer | File | Graded by | Runs |
|---|---|---|---|
| 1. Rules | `rules.yaml` | code | every PR; a drop below `baseline.json` blocks the merge |
| 2. Judgment | `gold/judgment.yaml` | code, against reference answers | `run_evals.py judge` on your machine, or label `run-judgment-eval` on a PR (costs money) |

The records never change, so the answers are written **once** and every later version is scored against them.

**Who wrote the answers.** Claude did, at the project owner's request. This repo demonstrates the method, not
clinical knowledge. Two consequences: a score here is not clinical accuracy, and it may flatter a Claude model.
In real use a nurse writes the answers; set `answers_by: nurse` in the file and the report drops the warning.

**The numbers that matter in layer 2**

| Number | Meaning |
|---|---|
| Silent miss | Worker and reviewer agree, and both are wrong. Nobody would catch it. The one to drive to zero |
| Escalation rate | Share of cases sent to the nurse. Escalating everything also gives zero misses, so watch both |
| Worker / reviewer accuracy | Shows which role to improve |

A new kind of miss goes into the reviewer's list first. It goes into the worker's skill once it keeps coming back.
