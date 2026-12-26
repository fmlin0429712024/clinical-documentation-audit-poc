# The scorecard: how an open question gets a score

"Did the nurse handle this low blood pressure well?" has no answer key. Two good nurses can disagree.
So we never score the whole question. We split it into small questions that can be answered, and score those.

Simplified on purpose: one situation, eight items, two rules.

Two nurses appear here. The **treating nurse** wrote the log and is being audited. The **audit nurse** decides what the AI cannot.

## 1. Sort the work

| Kind of question | Who answers | Example |
|---|---|---|
| One right answer | Code. Nobody checks it again | Was there a reading every 15 minutes while pressure was low? |
| Needs reading and judgment | Worker, then an independent reviewer | Was the response good enough? |
| The two of them disagree | The audit nurse, with the whole log | One says the physician was reached, the other says he was not |

## 2. Fill in the scorecard, one per treatment

Each item gets one of three marks. No 1 to 10, and no percentages: nobody can say why a 7 is not an 8.

| Mark | Meaning |
|---|---|
| `done` | The log shows it happened |
| `not_done` | The log does not show it |
| `excused` | Not done, for a reason the card accepts. This is where judgment lives |

| Item | Weight |
|---|---|
| response, physician, decision | **critical** |
| symptoms, next_step, orders, cause, handoff | ordinary |

What counts for each mark is written in the [use-case card](../plugin/rules/use-cases/hypotension.yaml), with three taught examples.

## 3. Decide

Two questions, kept apart. **Is something wrong with the treatment?** and **can we trust the AI on it?**
Only the second one brings in the audit nurse.

| Worker | Reviewer | Result |
|---|---|---|
| fine | fine | **Pass** |
| problem | problem | **Finding.** Settled, however serious |
| fine | problem | **Dispute.** The worker may have missed it |
| problem | fine | **Dispute.** The worker may be too harsh |

`done` and `excused` both count as fine. When there are disputes:

1. **One disputed critical item: to the audit nurse.** No bargaining.
2. **Two disputed ordinary items: to the audit nurse.** One alone is noted and left.

That second number is the **threshold**. It is two of five, not 10%: with five items, 10% would send her every single one.

She always gets the whole log, with the disputed items marked, because no item makes sense alone.
How serious the case is does not matter. A terrible day that both read the same way is settled; a mild one they disagree on is not.

## 4. Score the AI: the scoreboard

The scorecard grades a treatment. The **scoreboard** grades the AI, on [eight exam cases](../evals/gold/judgment.yaml) with written answers and reasons.

| Number | Question | Should be |
|---|---|---|
| **Missed** | In how many treatments were both wrong together, so nobody was told? | close to 0 |
| **Escalated** | In how many did they disagree, so the audit nurse had to read it? | low |

Missed says whether the AI can be trusted. Escalated says how tired the audit nurse is. They pull against each other:
sending her everything makes the first one perfect and the second one useless.

Below them, agreement with the reference **item by item**. That is the confidence we trust: counted, not claimed by the model.

**Taught and tested are separate.** Examples in the card teach. Exam cases are never shown to the AI. When a miss teaches us
something, that case moves into the card and a new, unseen one takes its place.

## How this maps to the Claude Certified Architect exam guide

| Idea in the guide | Here |
|---|---|
| Independent reviewer instance (4.6) | The reviewer runs in a fresh context and never sees the worker's reasoning |
| Explicit escalation criteria; self-reported confidence is a poor guide to how hard a case is (5.2) | Two written rules, applied by code. The prompts ask for no confidence number |
| Confidence calibrated on a labelled validation set, field by field (5.5) | Agreement per item, measured on the exam cases |
| A good overall accuracy can hide a weak field (5.5) | The scoreboard shows every item, not one average |
| Reviewer time is limited, so route it (5.5) | Critical and ordinary weights |
| Stratified sampling of what passed (5.5) | **Not built.** In real use, a nurse would still read a small random sample of passed treatments |

## Words

| Word | Meaning |
|---|---|
| Use-case card | One situation: principles, items, what each mark means, taught examples |
| Rubric | The items and what each mark means. Part of the card |
| Scorecard | The rubric filled in for one treatment |
| Scoreboard | How well the AI fills in scorecards, over all exam cases |
| Reference answers | The marks we compare with, each with a reason. Also called the gold standard |
| Calibration | Checking how often a mark can be trusted, by comparing with the reference |
| Finding | Something wrong that both agree on. The normal output of an audit |
| Dispute | One says fine, the other says problem |
| Threshold | How many disputes it takes to escalate |
| Escalation | Sending a treatment to the audit nurse |
