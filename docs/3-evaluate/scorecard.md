# How an open question gets a score

"Did the nurse handle this low blood pressure well?" has no answer key. Two good nurses can disagree.
So we split it into eight small questions that can be answered, and ask two AIs to answer them separately.

**What we score is the audit, not the nurse.** Whether she did well is the audit's *result*. The score tells us whether to
believe that result.

| | Covers | Question it answers |
|---|---|---|
| **Scorecard** | one treatment | Do the two AIs agree, or must a person decide? |
| **Scoreboard** | the whole system | How good are the AIs, and are they getting better? |

This page is the [offline](two-evals.md) half: how one treatment is scored, and how the scores are checked against the gold set.

Simplified on purpose: one situation, eight items, two rules, two numbers.

The whole audit in one picture. This page is about the lower half.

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

## Who is who

| Role | Does |
|---|---|
| Treating nurse | Wrote the log. The one being audited |
| Worker (AI) | Audits the log first |
| Reviewer (AI) | Audits it again, trying to prove the worker wrong |
| Audit nurse | Decides what the two AIs cannot settle |

## Step 1. Code takes what has one right answer

Was there a reading every 15 minutes while pressure was low? That is a yes or no. Code decides, and nobody checks it again.
Everything below is about the rest.

## Step 2. Two AIs fill in the same eight items

Each item gets one mark. No 1 to 10: nobody can say why a 7 is not an 8.

| Mark | Meaning |
|---|---|
| `done` | The log shows it happened |
| `not_done` | The log does not show it |
| `excused` | Not done, for a reason the card accepts. "Came late, I was with a patient who had fallen" lives here |

Three items are **critical**: response, physician, decision. Five are **ordinary**: symptoms, next_step, orders, cause, handoff.
The [use-case card](../../plugin/rules/use-cases/hypotension.yaml) says what counts for each mark, with three taught examples.

## Step 3. The scorecard: compare the two

| Item | Weight | Worker | Reviewer | |
|---|---|---|---|---|
| response | critical | done | done | agree |
| physician | critical | **done** | **not_done** | **dispute** |
| decision | critical | done | done | agree |
| symptoms | ordinary | done | done | agree |
| next_step | ordinary | done | done | agree |
| orders | ordinary | excused | excused | agree |
| cause | ordinary | not_done | not_done | agree |
| handoff | ordinary | done | done | agree |

*An illustration, not a real run. `done` and `excused` both mean the item is fine, so those two never dispute.*

**Agreement score: 7 of 8, 88%.** Now two rules, applied by code:

1. **A disputed critical item goes to the audit nurse.** No bargaining, whatever the score.
2. **A score under 85% goes to the audit nurse.** With eight items, one dispute is tolerated and two are not.

Here `physician` is critical, so she gets it. She reads the whole log, because no item makes sense alone.

Otherwise the AIs have settled it. Nothing wrong: **pass**. Something wrong that both saw, like `cause` above: **finding**,
straight into the report. A terrible day that both read the same way is settled. A mild one they dispute is not.

## Step 4. The scoreboard: check the AIs against an answer key

Two AIs can agree and both be wrong. The scorecard cannot see that. So we keep [forty exam treatments](../../evals/gold/judgment.yaml)
whose marks were written in advance, each with its reason, and run the AIs on them.

| Number | Counts | Tells you | Should be |
|---|---|---|---|
| **Missed** | Both wrong together, so nobody was told | Can we trust it? | close to 0 |
| **Escalated** | Sent to the audit nurse | How tired is she? | low |

They pull against each other. Send her everything and nothing is missed, but then why have the AI?

**Confidence** is built from the bottom up: for each item, how often does the AI match the answer key? It is counted, never
asked for. A model that says "90% sure" is often wrong. An item that matched 23 times out of 24 has earned some trust.

**The story over time** is on the [scoreboard](../../evals/scoreboard.md), one row per recorded run. Escalated should fall while missed
stays near zero. If missed rises while escalated falls, the two AIs are only learning to make the same mistakes.

**The card and the answer key are different things.** Same eight items, different jobs:

| | Use-case card | Answer key |
|---|---|---|
| Says | How to judge any low blood pressure | How this one treatment was judged, and why |
| How many | One | One per exam treatment |
| Starts from | The method | The facts of the day: was this patient safe, and does the log show it? |
| Who reads it | Worker and reviewer | Only the scoring code. No AI ever sees it, the reviewer included |

When the two do not fit together, the card may be unclear or the key may be wrong. Either way we learned something.

**Three piles, so the score can be trusted.** In machine learning these are the development set and the held-out test set.
Nothing is trained here: the model stays the same, and what improves is the card.

| Pile | Used for |
|---|---|
| 3 taught examples, in the card | Teaching. The AI sees them |
| 25 practice treatments | Finding out what goes wrong. We read every mistake and improve the card |
| 16 locked treatments | Checking. We see the score, never which ones were missed |

Practice improves and locked does not? Then we fitted the card to the cases (overfitting) instead of teaching the idea.
It happened on our first lap: practice went from 29% missed to 8%, and locked stayed at 19%. On the second lap we moved one item
from judgment into code. One run said locked had fallen to 6%. The next run, with nothing changed, said 19% again.

**One run is not a trend.** The same AI on the same cases gives different answers from run to run, and on a small pile that
moves the score a lot. Compare versions over at least three runs.

All forty are the same situation, low blood pressure, at different moments: before, during and after the treatment. Half are
fine and half have a finding.

## How this maps to the Claude Certified Architect exam guide

| Idea in the guide | Here |
|---|---|
| Independent reviewer instance (4.6) | The reviewer runs in a fresh context and never sees the worker's reasoning |
| Explicit escalation criteria; self-reported confidence is a poor guide to how hard a case is (5.2) | Two written rules, applied by code. The prompts ask for no confidence number |
| Confidence calibrated on a labelled validation set, field by field (5.5) | Agreement with the answer key, per item |
| A good overall accuracy can hide a weak field (5.5) | The report lists every item, not one average |
| Reviewer time is limited, so route it (5.5) | Critical items and the pass mark |
| Stratified sampling of what was settled (5.5) | The exam is spread over before, during and after. **Not built:** in real use, the audit nurse would still read a small random sample |

## Words

| Word | Meaning |
|---|---|
| Use-case card | One situation: principles, items, what each mark means, taught examples |
| Rubric | The items and what each mark means. Part of the card |
| Scorecard | Both AIs' marks for one treatment, side by side |
| Agreement score | Share of items on which the two AIs agree |
| Pass mark (threshold) | The lowest agreement score that is settled without a person |
| Dispute | One AI says the item is fine, the other says it is a problem |
| Finding | A problem both AIs see. The normal output of an audit |
| Escalation | Sending a treatment to the audit nurse |
| Gold set | The 41 exam treatments together with their answers. The usual name for it; "the exam" in these pages is the same thing |
| Answer key | Marks written in advance, each with a reason. Also called reference answers, or the gold standard |
| Scoreboard | Missed and escalated, over all exam treatments, run after run |
| Overfitting | Doing well on the cases we studied and badly on new ones. The locked pile shows it |
| Calibration | Finding out how far a mark can be trusted, by comparing with the answer key |
