---
name: deterministic-rule-audit
description: Check a synthetic hemodialysis record against every rule that has one right answer (ended early, missed, too few nursing notes). Use for a full rule pass, or when asked which rules a record breaks.
---

# Rule audit

**Input:** path to a record JSON.
**Output:** every finding, any `insufficient_evidence` rows, and a tally (checked / findings).

1. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cdi_audit.py check <record>`. It loops over every rule and
   every treatment, using `${CLAUDE_PLUGIN_ROOT}/rules/deterministic.yaml`.
2. Report its result as is. Never work out a threshold yourself, even an obvious one.
3. If it says PyYAML is missing, run `pip install pyyaml` once and try again.
4. If the command still fails or is refused, say so and stop the whole audit. Never check the rules by eye instead.
