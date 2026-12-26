# cdi-audit plugin (the product)

Everything in this folder ships. Nothing else in the repo does.

| Path | What |
|---|---|
| `skills/audit-record` | Entry point: runs the steps in order |
| `skills/deterministic-rule-audit` | Rules with one right answer; calls the script |
| `skills/feedback` | Notes what the audit nurse changes, and wraps up the day |
| `agents/audit-worker` | The worker: fills in the scorecard for one treatment, in its own context |
| `agents/audit-reviewer` | The reviewer: challenges the worker in a fresh context |
| `rules/deterministic.yaml` | The rules, as data |
| `rules/use-cases/hypotension.yaml` | The use-case card: principles, items, taught examples |
| `scripts/cdi_audit.py` | Rule checks, picking the treatments, scoring. No LLM |
| `scripts/cdi_feedback.py` | The log and the daily summary. No LLM |

**Try it** from the repo root: `pip install pyyaml`, then `claude --plugin-dir ./plugin`, then ask
"Audit data/synthetic-record.json".

**New rule?** Add an entry to `deterministic.yaml`. **New situation?** Add a card. Neither needs a new skill.

Fictional rules and data. Not clinical, coding, billing or compliance guidance.
