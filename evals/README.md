# Evals (never shipped)

| Layer | File | Graded by | Runs |
|---|---|---|---|
| 1. Rules | `rules.yaml` | code | every PR; a drop below `baseline.json` blocks the merge |
| 2. Judgment | `gold/judgment.yaml` | code, against the nurse's labels | label `run-judgment-eval` on a PR (costs money) |

The records never change, so the nurse labels each case **once** and every later version is scored
against the same answers. No repeat checking.

**Labelling a case.** Read the notes. If the draft answers are right, set `nurse: agree`. If not, list only
the points you would change: `nurse: {physician: evidence_gap}`. Until then the case says `nurse: pending`
and its score is reported as **draft**, never as accuracy.

**The numbers that matter in layer 2**

| Number | Meaning |
|---|---|
| Silent miss | Worker and reviewer agree, and both are wrong. Nobody would catch it. The one to drive to zero |
| Escalation rate | Share of cases sent to the nurse. Escalating everything also gives zero misses, so watch both |
| Worker / reviewer accuracy | Shows which role to improve |

A new kind of miss goes into the reviewer's list first. It goes into the worker's skill once it keeps coming back.
