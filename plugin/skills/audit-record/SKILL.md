---
name: audit-record
description: Entry point. Audit one synthetic hemodialysis record end to end - rules in code, judgment by a worker, a second opinion from an independent reviewer, a scorecard that decides what the nurse has to read. Use when asked to audit a patient record.
---

# Audit a record

**Input:** path to a record JSON (demo: `data/synthetic-record.json`).
**Output:** one report with three parts: rule findings, scorecards, nurse queue.

Run each `cdi-audit` command below exactly as written, one per call: no path, no `python3`, no loops.

1. **Rules.** Run the `deterministic-rule-audit` skill. If it could not run, stop here and say why.
2. **Evidence.** Run `cdi-audit evidence <record>`. It prints the treatments that need judgment, and which card to use.
3. **Judge.** For each one, run the `judge-documentation` skill with the treatment and
   `${CLAUDE_PLUGIN_ROOT}/rules/use-cases/<card>.yaml`. Keep its JSON sheet.
4. **Challenge.** Give the treatment, the card and the worker's sheet to the `audit-reviewer` agent.
   Do not pass on your own reasoning: the reviewer has to start fresh.
5. **Score.** For each treatment, run this with every item on the card, worker's status first:
   `cdi-audit score <card name> <item>=<worker>/<reviewer> ...`, for example `cdi-audit score hypotension response=done/done ...`
   Its result is final. If it can't run, say so and send the record to the nurse.
6. **Report.**
   - **Rule findings:** each one is settled. The nurse does not need to check them.
   - **Scorecards:** one table per treatment: item, critical or ordinary, worker, reviewer, a short quote. Then the score and the result.
   - **Nurse queue:** every treatment whose result is `nurse`. She reads the whole log, so give her the whole log in order,
     then say where to look first: the critical items, the disputed items, and what each side said.

Never settle a dispute yourself, and never make a clinical, coding, billing or payment decision.
Synthetic records only: if a record looks real, stop.
