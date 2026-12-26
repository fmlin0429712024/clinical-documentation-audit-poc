# PRD: dialysis documentation audit

Five parts. The first tells the story. The other four are numbers, and where we don't have one yet, it says so.

*Everything here is fictional. This page was written after the first build, so current scores are filled in. In a real project the
audit lead signs it before design starts. Where it is heading: the [vision](vision.md).*

| | Part | The number that matters |
|---|---|---|
| 1 | The story | - |
| 2 | The bets | Missed: 5% or less. Escalated: 20% or less |
| 3 | The proof | 40 exam treatments now, her corrections later |
| 4 | Going live | 85% of audits need no correction before the whole team gets it |
| 5 | The risks | Missed is about 12% today |

## 1. The story
Expert audit nurses read dialysis logs by hand to check that patients were looked after properly. Most checks are simple: was there a
reading, was the treatment missed? A few are not: pressure stayed low for hours, did the nurse do enough? Those take the longest, and
two good auditors can disagree. Doing it all by hand is slow. Letting an AI decide it all is unsafe.

**So the AI audits first, and the audit nurse decides.** She sees its reasons and corrects it. The audit lead reads the numbers below
and says go on, go back or stop. The AI never makes a clinical, coding, billing or payment decision.

**First round:** four rules with one right answer, settled by code, and one open question, low blood pressure. Nothing else, and no
real records.

## 2. The bets

| | Pass | Kill | Why this line | Now (1.4.0, two runs) |
|---|---|---|---|---|
| **H1. Can we trust it?** Missed | 5% or less | 20% or more | Nobody will ever look at a missed case. At one in five, reading by hand is safer | about 12%: pivot |
| **H2. Is it worth having?** Escalated | 20% or less | 50% or more | Above half, she reads nearly as much as before | about 3%: inside the line |

Measured on the locked pile, over at least 3 runs. The lines are our judgment, not an industry benchmark. Tracked in
[#33](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/33) and
[#34](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/34), and as data in [`hypotheses.yaml`](hypotheses.yaml).

## 3. The proof
**Compared with what?** Two numbers from before the AI, because afterwards they can't be recovered:

| Baseline | Why | Now |
|---|---|---|
| Minutes per audit by hand | Without it, "it saves time" is an opinion | not measured |
| How often two expert nurses give the same verdict | It is the ceiling. If they agree on 90%, nobody can ask the AI for 99% | not measured |

**Measured how?** One evaluation loop, in two places, with the same eight items:

| | Before release: the exam | After release: real use |
|---|---|---|
| Who knows the answer | We do. We wrote the cases | Nobody, until the expert nurse rules |
| Its job | A gate: may this version ship? | A watch: is it still good, and what did we not think of? |
| How often | Every version, for ever | Every day |
| Where | [Scoreboard](../../evals/scoreboard.md), [how scoring works](../3-evaluate/scorecard.md) | [Feedback](../5-operate/feedback.md), not built yet |

Her corrections become new exam cases, so the exam gets harder as the product gets better. The gate stays: a new prompt or model can
break what worked yesterday.

## 4. Going live

| Stage | The nurse reads | Gate to enter |
|---|---|---|
| **Exam** (we are here) | - | - |
| Pilot, 5 core nurses | Every audit | Missed under 20% over 3 runs, both baselines measured, safeguards for real records in place |
| Whole team, about 50 | Every audit | **85% of audits need no correction**, over at least 200, and no slower than by hand |
| Exceptions only | Disputes, plus a random sample | **Missed 5% or less, escalated 20% or less**, checked by a second nurse who has not seen the AI's answer |

**Why 85% is enough for the team but not for the last stage:** while she reads everything, an AI mistake costs her a minute. Once nobody
looks, it stays. Below the gate for two weeks, go back one stage. If half the pilot audits need correcting, stop.

*The gates are proposed, not confirmed yet. Team sizes are examples.*

## 5. The risks

| Risk | How we would notice | Now |
|---|---|---|
| Both AIs are wrong together | *Missed* above 5% | about 12% |
| We tune to our own exam | Practice improves, the locked pile doesn't | seen once |
| The exam is too small | Even with no misses, it takes about 60 locked treatments to claim 5% or less | 16 |
| The answer key is wrong | Expert nurses disagree with it | no clinician has reviewed it |
| People stop checking | A second nurse reads a random tenth and finds what the first let through | not started |

## Go, or stop?
**Continue, but not ready for a pilot.** Missed is between the lines and there is no baseline. Next, connect the loop with scripted
nurses. That proves the loop works, not that the AI is good enough. Earlier decisions: [decision log](../decisions.md).
