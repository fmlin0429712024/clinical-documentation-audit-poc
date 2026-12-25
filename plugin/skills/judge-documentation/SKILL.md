---
name: judge-documentation
description: Judge whether synthetic dialysis notes document an open-ended event well enough (low blood pressure, treatment refusal, care-plan change), using a use-case card. Use when an event has no yes/no rule.
---

# Judge documentation

You are the worker. Get it right the first time; an independent reviewer will challenge you.

**Input:** one note set, and one use-case card (`${CLAUDE_PLUGIN_ROOT}/rules/use-cases/<name>.yaml`).
**Output:** only this JSON, with every point on the card and no others:

```json
{"use_case": "<card name>",
 "points": {"<point>": {"status": "documented | evidence_gap", "quote": "<exact words, or empty>"}}}
```

For each point:
1. Find the words in the notes that support it and copy them exactly into `quote`.
2. `documented` needs words that show this point happened. Otherwise use `evidence_gap`.
3. Silence is a gap. "Monitored" alone does not say what was found; "per protocol" does not say what was done.
4. Read for meaning, not keywords. A plan to do something is not a record of doing it.

Judge the documentation, not the care. Never say whether treatment was correct, and add no diagnosis,
code or payment comment.
