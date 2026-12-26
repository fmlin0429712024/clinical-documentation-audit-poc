# In-center Hemodialysis Clinical Documentation Audit

*A portfolio reference implementation, informed by a real clinical documentation audit project I led. Rebuilt independently with fully synthetic data: every patient, note, rule and finding is fictional. It contains no employer or client data, code, or confidential information.*

A governed AI audit of dialysis notes. It ships as a Claude Code plugin and is measured on every change.

## The idea

**Two kinds of audit question need two different mechanisms.**

- **One right answer.** Did treatment end 15 minutes early? Was it missed? Code decides. No LLM.
- **No single right answer.** A patient refuses treatment, or blood pressure drops. Were the notes good enough? An LLM judges, a second LLM challenges it, and **a nurse decides whenever they disagree.**

```mermaid
flowchart LR
  R["Patient record"] --> C["Rules in code"]
  R --> W["Worker<br/>judges the notes"]
  W --> V["Reviewer<br/>looks for mistakes"]
  V --> Q{"Agree?<br/>checked by code"}
  Q -->|yes| A["Agreed finding"]
  Q -->|no| N["Nurse decides"]
  C --> F["Rule finding"]
```

## How it is measured

The records never change, so the answers are written once and every version is scored against them.

| Layer | What it checks | When |
|---|---|---|
| Rules | 9 cases with exact answers, including the edges (14 vs 15 minutes) | Every PR; a drop blocks the merge |
| Judgment | 12 cases, 48 judgment points: silent misses, escalation rate, accuracy per role | On a label, because it calls a paid API |

The key number is the **silent miss**: both models agree and both are wrong, so nobody would notice.

**Status:** the rule layer passes 9/9. The judgment layer has a first baseline on Haiku, over 3 runs: worker 97%, reviewer 99%, silent misses under 1%, and 8% of cases sent to the nurse. See [`docs/decisions.md`](docs/decisions.md).

**Limit:** Claude wrote the judgment answers and no clinician has reviewed them. The scores show whether the method works, not clinical accuracy. In real use a nurse would write them.

## Try it

```bash
pip install pyyaml
python plugin/scripts/cdi_audit.py check data/synthetic-record.json   # rules only, no AI
claude --plugin-dir ./plugin                                          # then: "Audit data/synthetic-record.json"

# the same audit with no conversation (headless)
claude -p "Audit data/synthetic-record.json" --plugin-dir ./plugin --model haiku --allowedTools "Bash(cdi-audit *)"
```

## Where things live

| Path | What |
|---|---|
| [`plugin/`](plugin/) | The product: skills, reviewer agent, rules and use-case cards as YAML |
| [`evals/`](evals/) | Cases, reference answers, hypotheses, baseline |
| [`.github/`](.github/) | When things run: CI, evals, AI review, release |
| [`docs/decisions.md`](docs/decisions.md) | What was measured and decided, and the pattern behind each design choice |
| [`docs/switches.md`](docs/switches.md) | Every manual trigger and its cost |
| [`docs/safety-and-governance.md`](docs/safety-and-governance.md) | What real use would require first |

The earlier version, with separate Skills, Claude API and Agent SDK builds, is frozen in release [`v0.9-legacy`](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/releases/tag/v0.9-legacy).

Part of a family: [supplemental-benefits-scorecard](https://github.com/fmlin0429712024/supplemental-benefits-scorecard) · [ma-bid-pricing-agent](https://github.com/fmlin0429712024/ma-bid-pricing-agent) · [ai-product-starter](https://github.com/fmlin0429712024/ai-product-starter)
