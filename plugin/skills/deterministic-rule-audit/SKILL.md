---
name: deterministic-rule-audit
description: Check a synthetic hemodialysis record against every rule that has one right answer (ended early, missed, too few nursing notes). Use for a full rule pass, or when asked which rules a record breaks.
---

# Rule audit

**Input:** path to a record JSON.
**Output:** every finding, any `insufficient_evidence` rows, and a tally (checked / findings).

1. Run `cdi-audit check <record>`. It loops over every rule and
   every treatment, using `${CLAUDE_PLUGIN_ROOT}/rules/deterministic.yaml`.
2. Report its result as is. Never work out a threshold yourself, even an obvious one.
3. If the command fails or is refused, say so and stop the whole audit. Never check the rules by eye instead.
