# In-center Hemodialysis Clinical Documentation Audit

*A portfolio reference implementation, informed by a real clinical documentation audit project I led. Rebuilt independently with fully synthetic data: every patient, note, rule and finding is fictional. It contains no employer or client data, code, or confidential information.*

**An AI product whose quality is measured before release, corrected by experts after it, and rehearsed by five scripted nurses in between.**

It audits dialysis notes and ships as a Claude plugin. But the audit is only the example. What this repo shows is the whole life of an AI
product, small enough to read in ten minutes, and built with nothing but GitHub and Claude.

## The whole loop

![The product loop, bet, exam, deliver, feedback, rule, with the engineering loop, issue, PR, CI, merge, inside it](docs/images/loop.svg)

**Blue is the product loop (PDLC). Dashed is the engineering loop (SDLC),** inside it. For an AI product the second is not enough. Code that passes every test can still judge badly, so quality is a number that
has to be earned before release and watched after it.

| Beat | Here | Read |
|---|---|---|
| **Bet** | Two bets, each with a pass line and a kill line set before the result | [PRD](docs/1-inception/prd.md), [vision](docs/1-inception/vision.md) |
| **Build** | Every change through issue, PR, CI and a person. Then an exam, then a release | [how we build](docs/2-build/how-we-build.md), [the exam](docs/3-evaluate/scorecard.md), [release](docs/4-deliver/release.md) |
| **Learn** | Nurses disagree in their own words. AI turns that into an issue; people decide | [feedback](docs/5-operate/feedback.md), [what the first turn found](docs/5-operate/first-turn.md) |

## Three things worth stealing

1. **Feedback without a form.** The nurse just works. When she changes a mark or says "that one's wrong", the assistant notes it and mentions a
   fact she may have missed. At the end of the day one click sends a summary: a row in a [table](feedback/), an issue per
   correction, no patient record.
2. **Five nurses who never get tired.** Lisa agrees with everything, Sherry never explains herself, Maria mixes up the days. In CI each holds a
   whole [scripted conversation](evals/nurses.yaml) with the real product, for under 40 cents a run. They found what trying it by hand had missed.
3. **An exam we can't cheat.** 16 of the 40 exam treatments are locked: we see the score, never the mistakes. That is how we know our own
   first improvement was partly memorising.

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

[How the scoring works, and how it maps to the Claude Certified Architect exam guide](docs/3-evaluate/scorecard.md)

## Where it stands

| Question | Measured by | Now |
|---|---|---|
| Are the exact rules exact? | 13 cases, on every PR | 13 of 13 |
| **Can we trust the judgment?** Missed: both AIs wrong together | Exam, locked pile, 1.4.0 | about 12%, line is 5%: go round again |
| **Is it worth having?** Escalated: sent to the nurse | Exam, locked pile, 1.4.0 | about 3%, line is 20% |
| Does it behave well with a person? | Five scripted nurses, 1.5.2 | 5, 5 and 4 of 5 in three runs |

The judging instructions have not changed since 1.4.0. [Scoreboard](evals/scoreboard.md) · [Decision log](docs/decisions.md)

**Limits:** one situation, simplified on purpose. Claude wrote the reference answers and the nurses. The numbers show that the method works,
not clinical accuracy.

## Try it

Download the zip from [releases](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/releases) and upload it under Plugins in the Claude app. Then attach
[the fictional record](data/synthetic-record.json) and ask: "Audit this record". Or run it from a clone:

```bash
pip install pyyaml
python plugin/scripts/cdi_audit.py check data/synthetic-record.json   # rules only, no AI
claude --plugin-dir ./plugin                                          # then: "Audit data/synthetic-record.json"

# the same audit with no conversation (headless)
claude -p "Audit data/synthetic-record.json" --plugin-dir ./plugin --model haiku --allowedTools "Bash(python3 *cdi_audit.py*)"
```

## Where things live

| Path | What |
|---|---|
| [`plugin/`](plugin/) | The product: skills, reviewer agent, rules and the use-case card as YAML |
| [`evals/`](evals/) | Exam cases, reference answers, scoreboard, the nurses' scripts |
| [`feedback/`](feedback/) | What comes back from use: a daily table, and an issue per correction |
| [`.github/`](.github/) | When things run: CI, exam, scripted nurses, feedback, AI review, release |
| [`docs/`](docs/) | The product, step by step: bet, build, learn |
| [`docs/decisions.md`](docs/decisions.md) | What was measured and decided, and the pattern behind each design choice |

The earlier version, with separate Skills, Claude API and Agent SDK builds, is frozen in release [`v0.9-legacy`](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/releases/tag/v0.9-legacy).

Part of a family: [supplemental-benefits-scorecard](https://github.com/fmlin0429712024/supplemental-benefits-scorecard) · [ma-bid-pricing-agent](https://github.com/fmlin0429712024/ma-bid-pricing-agent) · [ai-product-starter](https://github.com/fmlin0429712024/ai-product-starter)
