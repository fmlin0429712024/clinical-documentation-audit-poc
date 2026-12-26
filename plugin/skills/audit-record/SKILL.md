---
name: audit-record
description: Entry point. Audit one synthetic hemodialysis record end to end - rules in code, judgment by a worker, a second opinion from an independent reviewer, a scorecard that decides what the audit nurse has to read. Use when asked to audit a patient record.
---

# Audit a record

**Input:** path to a record JSON (demo: `data/synthetic-record.json`).
**Output:** one report with three parts: findings, scorecards, audit nurse queue.

**The audit is finished when the report in step 6 is on the screen, not before.** Go through all seven steps in one turn, without waiting
for "continue".

Run each command below exactly as written, one per call, with no loops. If it says PyYAML is missing, run `pip install pyyaml` once.

1. **Rules.** Run the `deterministic-rule-audit` skill. If it could not run, stop here and say why.
2. **Evidence.** Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cdi_audit.py evidence <record>`. It prints the treatments that need judgment, and which card to use.
3. **Judge.** For each one, run the `judge-documentation` skill with the treatment and
   `${CLAUDE_PLUGIN_ROOT}/rules/use-cases/<card>.yaml`. Its JSON sheet is a working
   paper: keep it to yourself, never show it, and go straight on to step 4.
4. **Challenge.** Give the treatment, the card and the worker's sheet to the `audit-reviewer` agent.
   Do not pass on your own reasoning: the reviewer has to start fresh.
   Run the reviewers in the foreground and wait for all of them. No progress reports.
5. **Score.** For each treatment, run this with every item on the card, worker's status first:
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cdi_audit.py score <card name> <item>=<worker>/<reviewer> ...`
   For example, the end of the line is `score hypotension response=done/done physician=excused/excused ...`
   Its result is final. If it can't run, say so and use `nurse`.
   - `pass`: both agree nothing is wrong.
   - `finding`: both agree something is wrong. That is settled, however serious it is.
   - `nurse`: they disagree on something that matters. The audit nurse decides.
6. **Report.** Write for a nurse: say "physician call" and "40 minutes without a reading", not item or rule ids. The treating nurse is the one being audited; the audit nurse is the one who decides disputes.
   - **Findings:** from the rules, then from the scorecards, critical items first, each with a short quote. Nobody needs to check them again.
   - **Scorecards:** one table per treatment: item, weight, worker, reviewer. Then the agreement score and the result.
     The score says how far the two auditors agree. Never present it as a grade for the treating nurse.
     A single disputed ordinary item is not settled: list it as "noted, not decided".
   - **Audit nurse queue:** every treatment whose result is `nurse`. Give her the whole log in order, then say where to look
     first: each disputed item, and what each side said.

7. **Note it.** Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cdi_audit.py log <record>`. Then end with one line: "Noted for today's
   summary. If you see something differently, just say so." Whenever she does, or asks to wrap up the day, use the `feedback` skill.

Never settle a dispute yourself, and never make a clinical, coding, billing or payment decision.
Synthetic records only: if a record looks real, stop.
