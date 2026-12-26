---
name: audit-record
description: Entry point. Audit one synthetic hemodialysis record end to end - rules in code, judgment by a worker, a second opinion from an independent reviewer, disagreements to a nurse. Use when asked to audit a patient record.
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cdi_audit.py" *)
---

# Audit a record

**Input:** path to a record JSON (demo: `data/synthetic-record.json`).
**Output:** one report with four parts: rule findings, agreed findings, nurse queue, not checked.

1. **Rules.** Run the `deterministic-rule-audit` skill.
2. **Evidence.** Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cdi_audit.py" evidence <record>`.
   Use the note sets as printed; the pairing is already done.
3. **Judge.** For each note set, compare it with `applies_when` in the use-case cards in
   `${CLAUDE_PLUGIN_ROOT}/rules/use-cases/`. For each card that applies, run the `judge-documentation`
   skill. If none applies, say so; do not stretch a card to fit.
4. **Challenge.** Give each note set, its card and the worker's sheet to the `audit-reviewer` agent.
   Do not pass on your own reasoning: the reviewer has to start fresh.
5. **Route.** For each sheet, run this with every point on the card, worker's status first:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cdi_audit.py" route <card> <point>=<worker>/<reviewer> ...`
   Its answer is final. If it can't run, say so and treat the sheet as `escalate_to_nurse`.
   - `agreed`: list the finding. No nurse decision needed. Two matching `evidence_gap`s are an agreed gap.
   - `escalate_to_nurse`: show the notes, both sheets and the points in dispute. The nurse decides.
6. **Report.** Write plain sentences a nurse can scan, with a quote from the notes for every claim.

Never settle a disagreement yourself, and never make a clinical, coding, billing or payment decision.
Synthetic records only: if a record looks real, stop.
