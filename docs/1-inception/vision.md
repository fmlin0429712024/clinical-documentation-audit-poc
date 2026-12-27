# Vision

**Every record gets audited, and expert nurses read only the exceptions. The system gets there by learning from their
everyday corrections, collected by AI while they work.**

## The idea: let AI collect the feedback
Most tools collect feedback with a form: a rating, a comment box, a list of reasons. That has two problems. It is extra work for a
busy nurse, and whoever wrote the form had to guess in advance what could go wrong.

Here she just works. She changes a mark, or says what she thinks in her own words. AI then does the tidying:

| Step | Question it answers |
|---|---|
| 1. Listen | What did she change, and what did she say? |
| 2. Add the context | What happened in this treatment? |
| 3. Compare | What do our card and the nearest exam cases say about a situation like this? |
| 4. Sort | Is there something to fix, and where? |

The result is an issue someone can act on, not a comment someone has to interpret. How it works: [feedback](../5-operate/feedback.md).

**Free to speak, strict to file.** What she says has no format. What we file always has one.

**A copilot, not an interviewer.** It speaks up when it has a fact she may have missed. Her answer is the feedback.

## The road

| Stage | The AI | The expert audit nurse |
|---|---|---|
| **1. Human in the loop** (now) | Audits first and gives its reasons | Reads every audit and corrects it |
| 2. Human on the loop (later) | Settles the items that have proved themselves. An evaluator AI flags what looks doubtful | Reads what is flagged, unproven items, and a random few of the rest |

How the two stages are measured: [two kinds of evals](../3-evaluate/two-evals.md).

- **One item at a time.** "Did anyone act?" may be ready long before "was the reason good enough?"
- **It can go back.** If the sample starts to disagree, the item returns to the nurse.
- **People stay responsible.** A person signs off, and makes every clinical, coding, billing and payment decision.

**Where we are: still at the exam.** The [PRD](prd.md) says what has to be true before each step, in numbers.

## The way back comes before the platform
A nurse needs a screen to work on. But a screen only shows the AI's answers; her corrections are what improve them. So we build
the way back first, and let the interface grow around it.

## What this demo shows
An approach, not a finished product: one situation, fictional records, and the whole loop turning once. It should end with one
number that moved because of a correction. A perfect score is not the goal.
