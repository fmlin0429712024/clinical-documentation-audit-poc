# PRD: dialysis documentation audit

Five parts: one story, then numbers.

*This is a demo. The domain is real, the records are fictional, and one situation, low blood pressure, stands in for many. The lines and
gates are examples: a real audit lead would set her own. What carries over to any domain is the method. Where it is heading: the
[vision](vision.md).*

| | Part | The number that matters |
|---|---|---|
| 1 | The story | - |
| 2 | The hypotheses | Missed: 5% or less. Escalated: 20% or less |
| 3 | The proof | 41 exam treatments now, her corrections later |
| 4 | Going live | 85% of audits need no correction before the whole team gets it |
| 5 | The risks | One early signal for each |

## 1. The story
Expert audit nurses read dialysis logs by hand to check that patients were looked after properly. Most checks are simple: was there a
reading, was the treatment missed? A few are not: pressure stayed low for hours, did the nurse do enough? Those take the longest, and
two good auditors can disagree. By hand, only a sample ever gets checked. Letting an AI decide it all is unsafe.

**So the AI audits first, and the audit nurse decides.** She sees its reasons and corrects it. The audit lead reads the numbers below
and says go on, go back or stop. The AI never makes a clinical, coding, billing or payment decision.

**Why it is worth doing**
- **Expert time goes where it matters:** the hard cases, not the hundredth routine log.
- **Every record is checked, not a sample,** and in the same way, whoever is on duty and however long the day was.
- **Every finding shows its evidence:** a quote and a reason, so the team can act on it or dispute it.

**First round:** four rules with one right answer, settled by code, and one open question, low blood pressure.

## 2. The hypotheses

| | Pass | Kill | Why this line | Now (1.4.0, two runs) |
|---|---|---|---|---|
| **H1. Can we trust it?** Missed | 5% or less | 20% or more | Nobody will ever look at a missed case. At one in five, reading by hand is safer | about 12%: pivot |
| **H2. Is it worth having?** Escalated | 20% or less | 50% or more | Above half, she reads nearly as much as before | about 3%: inside the line |

The lines were set before the result. H1 is not there yet, so we adjust and go round again: that is what the lines are for. Tracked in
[#33](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/33) and
[#34](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/34), and as data in [`hypotheses.yaml`](hypotheses.yaml).

## 3. The proof
**Compared with what?** With today. Before switching anything on, a real project measures two things by hand:
- **Minutes per audit.** Without it, "it saves time" is an opinion.
- **How often two expert nurses give the same verdict.** That is the ceiling. If they agree on 90%, nobody can ask the AI for 99%.

**Measured how?** [Two kinds of evals](../3-evaluate/two-evals.md), with the same eight items:

| | Offline evals, before release | Online evals, after release |
|---|---|---|
| Who knows the answer | We do. We wrote the cases | Nobody, until the expert nurse rules |
| Its job | A gate: may this version ship? | A watch: is it still good, and what did we not think of? |
| How often | Every version, for ever | Every day |
| Where | [Scoreboard](../../evals/scoreboard.md), [how scoring works](../3-evaluate/scorecard.md) | [Feedback](../5-operate/feedback.md) |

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

## 5. The risks

| Risk | How we would notice |
|---|---|
| Both AIs are wrong together | *Missed* goes above 5% |
| We tune to our own exam | Practice improves, the locked pile doesn't. It happened in our first round |
| The exam is too small | Scores jump between runs. Even with no misses, it takes about 60 locked treatments to claim 5% or less |
| The answer key is wrong | Expert nurses disagree with it |
| People stop checking | A second nurse reads a random tenth and finds what the first let through |

## Go, or stop?
**Continue.** Next: close the loop with scripted nurses, then come back to H1. Every round, with its number, is in the
[decision log](../decisions.md).
