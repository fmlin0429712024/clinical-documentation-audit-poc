# The scorecard: how an open question gets a score

"Did the nurse handle this low blood pressure well?" has no answer key. Two good nurses can disagree.
So we never score the whole question. We split it into small questions that can be answered, and score those.

Simplified on purpose: one situation, eight items, two rules.

## 1. Sort the work

| Kind of question | Who answers | Example |
|---|---|---|
| One right answer | Code. Nobody checks it again | Was there a reading every 15 minutes while pressure was low? |
| Needs reading and judgment | Worker, then an independent reviewer | Was the response good enough? |
| Still in doubt | The nurse, with the whole log | The scorecard says so |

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

An item is a **problem** if the worker or the reviewer says `not_done`. One voice is enough.

1. **One critical problem: to the nurse.** No bargaining.
2. **Two or more ordinary problems: to the nurse.**

Everything else passes. The nurse always gets the whole log, with the problem items marked, because no item makes sense alone.
A single ordinary slip does not reach her. If every slip did, she would not need the AI.

## 4. Score the AI: the scoreboard

The scorecard grades a treatment. The **scoreboard** grades the AI, on [eight exam cases](../evals/gold/judgment.yaml) with written answers and reasons.

| Number | Question | Should be |
|---|---|---|
| **Missed** | Of the treatments that needed the nurse, how many passed? | close to 0 |
| **Sent for nothing** | Of the treatments that were fine, how many went to her? | low |

The two pull against each other: sending everything makes the first one perfect and the second one useless.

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
| Escalation | Sending a treatment to the nurse |
