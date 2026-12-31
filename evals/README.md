# Evals (never shipped)

| Layer | File | Graded by | Runs |
|---|---|---|---|
| 1. Rules | `rules.yaml` | code | every PR; a drop below `baseline.json` blocks the merge |
| 2. Judgment | `gold/judgment.yaml` | code, against reference answers | `run_evals.py judge` on your machine, or label `run-judgment-eval` on a PR (costs money) |

Results over time: [`scoreboard.md`](scoreboard.md). How the scoring works, and what the words mean: [`docs/3-evaluate/scorecard.md`](../docs/3-evaluate/scorecard.md).

**The exam:** forty-two fictional treatments with low blood pressure, before, during and after dialysis. Half are fine, half have a
finding. Each tests one idea, named in `tests`, and every answer carries its reason. 26 are for practice; 16 are locked:
the report gives their score but never names them.

**Who wrote the answers.** Claude did, at the project owner's request. This repo demonstrates the method, not clinical
knowledge. A score here is not clinical accuracy, and it may flatter a Claude model. In real use a nurse writes the answers;
set `answers_by: nurse` and the report drops the warning.

**After a miss on the practice pile:** fix the reviewer's list first, the worker's skill only when the mistake keeps coming back. If the card was
unclear, move the case into the card as an example and write a new exam case. Never change an answer to make a score go up.
