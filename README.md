# In-center Hemodialysis Clinical Documentation Audit

*A portfolio reference implementation, informed by a real clinical documentation audit project I led. Rebuilt independently with fully synthetic data: every patient, note, rule and finding is fictional. It contains no employer or client data, code, or confidential information.*

A governed AI audit of dialysis notes. It ships as a Claude Code plugin and is measured on every change.

## The idea

**Some questions have one right answer. Some don't. They need different machinery.**

- **One right answer.** Was there a reading every 15 minutes while blood pressure was low? Code decides. Nobody checks it again.
- **No single right answer.** Pressure stayed low for five hours. Was the nurse's response good enough? One AI fills in a
  scorecard, a second one challenges it. Where they agree, it is settled. Where they disagree, an audit nurse decides.

```mermaid
flowchart LR
  R["Treatment log"] --> C["Rules in code"] --> F["Rule findings<br/>settled"]
  R --> W["Worker<br/>fills in the scorecard"]
  W --> V["Reviewer<br/>challenges it"]
  V --> S{"Do they agree?<br/>checked by code"}
  S -->|"yes, all fine"| P["Pass"]
  S -->|"yes, a problem"| G["Finding"]
  S -->|"no: a critical item,<br/>or under 85%"| N["Audit nurse reads<br/>the whole log"]
```

## The scorecard

An open question can't be scored, so it is split into eight small ones. Two AIs mark each one separately: `done`, `not_done`, or
`excused` (not done, for a good reason). **The score is how far the two agree. It grades the audit, not the nurse.**
A dispute on a critical item, or agreement under 85%, goes to a person.

| Example from the demo record | Rules in code | Scorecard |
|---|---|---|
| Low for minutes, one quick action | clean | Should pass |
| Low for four hours, a reading every 15 minutes, notes say only "monitoring" | **clean** | **Should be a finding** |
| Low for hours, physician reached, one 40-minute gap in the readings | gap found | Should pass |

The middle row is why both halves are needed: every box was ticked, and nobody helped the patient.

[How the scoring works, and how it maps to the Claude Certified Architect exam guide](docs/scorecard.md)

## How it is measured

| Layer | What it checks | When |
|---|---|---|
| Rules | 13 cases with exact answers, including the edges (15 vs 16 minutes) | Every PR; a drop blocks the merge |
| Judgment | 40 exam treatments the AI was never taught from, before, during and after dialysis. 16 stay locked, so we can't tune on them | On demand: free of API cost on a laptop, or by label in CI |

[Two numbers](evals/scoreboard.md) decide: how often both AIs were wrong together, so it was **missed**, and how often they disagreed, so it was **escalated**.

**Status:** the rule layer passes 13/13. On the 40-treatment exam, the current version misses 12% of the locked pile (4 of 32, over two runs) and none of the practice pile. The line to pass is 5%, so it is not there yet; [the scoreboard](evals/scoreboard.md) shows each round.

**Limits:** one situation, simplified on purpose. Claude wrote the reference answers and no clinician has reviewed them. The
scores show whether the method works, not clinical accuracy.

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
| [`plugin/`](plugin/) | The product: skills, reviewer agent, rules and the use-case card as YAML |
| [`evals/`](evals/) | Cases, reference answers, hypotheses, baseline |
| [`.github/`](.github/) | When things run: CI, evals, AI review, release |
| [`docs/brief.md`](docs/brief.md) | The problem, who decides what, the scope, and the lines for success |
| [`docs/pdlc.md`](docs/pdlc.md) | The whole product loop on one page, from hypothesis to retirement, and what is still missing |
| [`docs/scorecard.md`](docs/scorecard.md) | How an open question gets a score, and what the words mean |
| [`docs/decisions.md`](docs/decisions.md) | What was measured and decided, and the pattern behind each design choice |
| [`docs/switches.md`](docs/switches.md) | Every manual trigger and its cost |
| [`docs/safety-and-governance.md`](docs/safety-and-governance.md) | What real use would require first |

The earlier version, with separate Skills, Claude API and Agent SDK builds, is frozen in release [`v0.9-legacy`](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/releases/tag/v0.9-legacy).

Part of a family: [supplemental-benefits-scorecard](https://github.com/fmlin0429712024/supplemental-benefits-scorecard) · [ma-bid-pricing-agent](https://github.com/fmlin0429712024/ma-bid-pricing-agent) · [ai-product-starter](https://github.com/fmlin0429712024/ai-product-starter)
