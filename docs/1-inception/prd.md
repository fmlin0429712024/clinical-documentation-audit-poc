# PRD: dialysis documentation audit

**How to read it:** nine questions, always in this order. Each answer ends with a number, or says plainly that we don't have one yet.
If a sentence can't be proved wrong later, it doesn't belong here. Where it is heading: the [vision](vision.md).

*Everything is fictional, and this page was written after the first build, so current scores are filled in. In a real project the
audit lead signs it before design starts.*

| | Question | Answer in one line | Number |
|---|---|---|---|
| 1 | What is the problem? | Expert nurses read every record by hand | Time per audit: **not measured** |
| 2 | Who decides what? | AI drafts, the audit nurse decides | 0 clinical, coding or payment decisions by AI |
| 3 | What is in the first round? | Four rules and one open question | 4 rules, 1 situation |
| 4 | What do we bet on? | We can trust it, and it saves her reading | Missed 5% or less, escalated 20% or less |
| 5 | What do we compare with? | Two nurses auditing by hand | **Not measured** |
| 6 | How do we know it works? | One evaluation loop, before and after release | 40 exam treatments, then real use |
| 7 | How does it go live? | Four stages, a gate before each | 85% of audits need no correction, before the whole team gets it |
| 8 | Why this design? | The simplest one that fits the constraints | 2 AI calls per judged treatment |
| 9 | What could go wrong? | Five risks, each with a signal | See below |

## 1. The problem
Audit nurses read dialysis logs to check that patients were looked after properly. Most checks are simple: was there a reading, was the
treatment missed? A few are not: pressure stayed low for hours, did the nurse do enough? Those take the longest, and two good
auditors can disagree. Reading everything by hand is slow. Letting an AI decide everything is unsafe.

## 2. Who it is for, and who decides

| Role | Gets | Decides |
|---|---|---|
| Audit nurse, an expert inside the company | An audit that is already done, with reasons | Every audit during the pilot. Later, the exceptions |
| Audit lead | Two numbers per version | The gates in section 7: go on, go back or stop |
| Treating nurse | A finding with a quote and a reason | Nothing here. Her care is audited; the score is not about her |

## 3. Scope of the first round

| In | Out |
|---|---|
| Four rules with one right answer | Every other rule |
| One open question: low blood pressure | Treatment refusal, care-plan changes, falls |
| Fictional records, on a laptop and in CI | Real records, integration with a records system |

## 4. The two bets

| | Pass | Kill | Why this line | Now (1.4.0, two runs) |
|---|---|---|---|---|
| **H1. Can we trust it?** Missed | 5% or less | 20% or more | Nobody will ever look at a missed case. At one in five, reading by hand is safer | about 12%: pivot |
| **H2. Is it worth having?** Escalated | 20% or less | 50% or more | Above half, she reads nearly as much as before | about 3%: inside the line |

Measured on the locked pile, over at least 3 runs. The lines are our judgment, not an industry benchmark.
As data: [`hypotheses.yaml`](hypotheses.yaml).

## 5. The baseline we still need
Two numbers, measured **before** anything is switched on, because afterwards the "before" can't be recovered:

| Baseline | Why it matters |
|---|---|
| Minutes per audit by hand | Without it, "it saves time" is an opinion |
| How often two expert nurses give the same verdict | It is the ceiling. If they agree on 90% of audits, nobody can ask the AI for 99% |

**Value = audits per month x minutes saved per audit, minus the cost of running it.** No figure until both sides are measured.

## 6. One evaluation loop, in two places
Evaluation doesn't end at release. The same eight items and the same two numbers are used on both sides.

| | Before release: the exam | After release: real use |
|---|---|---|
| Cases | Written by us, answers known | New, nobody knows the answer yet |
| Who gives the answer | The answer key | The expert nurse |
| Job | A gate: may this version ship? | A watch: is it still good, and what did we not think of? |
| How often | **Every** version, for ever | Every day |

Her corrections become new exam cases, so the exam gets harder as the product gets better. This is one loop, but the gate never goes
away: a changed prompt or a new model can break what worked yesterday. How the corrections come back: [feedback](../5-operate/feedback.md).

## 7. Going live in stages

| Stage | Who | The nurse reads | Gate to enter |
|---|---|---|---|
| **0. Exam** (we are here) | Nobody | - | - |
| 1. Pilot | 5 core nurses | Every audit | Missed is under the 20% kill line over 3 runs, both baselines are measured, and the safeguards for real records are in place |
| 2. Whole team | About 50 nurses | Every audit | **85% of audits need no correction**, over at least 200 pilot audits, and she is not slower than by hand |
| 3. Exceptions | About 50 nurses | Disputes, plus a random sample | **Missed 5% or less and escalated 20% or less**, on audits that a second nurse read without seeing the AI's answer |

- **Why 85% is enough for stage 2 but not for stage 3.** In stages 1 and 2 she still reads everything, so an AI mistake costs her a
  minute. In stage 3 nobody looks, so a mistake stays.
- **"No correction" is not proof.** She may have been in a hurry. A second nurse reads a random tenth.
- **Going back is normal.** Under the gate for two weeks, the team returns to the stage before.
- **Stop** if half the pilot audits or more need correcting.

*The gates in this section are proposed and not confirmed yet. Team sizes are examples.*

## 8. Constraints that shaped the design

| Constraint | So we chose |
|---|---|
| Some answers must be exact and repeatable | Rules in code, with no AI |
| The order of the steps is always known | A fixed workflow, not a free-running agent |
| An AI tends to agree with itself | A second AI in a fresh context, looking for mistakes |
| A nurse's time is the scarce part | Two written rules for when she is needed |
| Patient records should stay where they are | A plugin on the user's side, not a hosted service. The price: we only see what they send back |
| Low cost per audit | The small model first: two calls per judged treatment |

## 9. Risks, and how we would notice

| Risk | What we do | The signal |
|---|---|---|
| Both AIs are wrong together | The exam counts it as *missed* | Missed above 5%. **It is: about 12%** |
| We tune to our own exam | A locked pile we never study | Practice improves and locked doesn't. **Seen once** |
| The exam is too small | More cases before we claim a pass | 16 locked treatments. Even with no misses, it takes about 60 to claim 5% or less |
| The answer key is wrong | Every answer has a reason | Expert nurses disagree with it. **No clinician has reviewed it yet** |
| People stop checking | Quotes and disputes in the report, second reader on a random tenth | The second reader finds what the first let through |

## From need to proof

Every need can be followed to the thing that meets it and the number that checks it.

| Need | Tracked in | Built in | Proof |
|---|---|---|---|
| Exact checks are always exact | [`rules.yaml`](../../evals/rules.yaml) | [`deterministic.yaml`](../../plugin/rules/deterministic.yaml), [`cdi_audit.py`](../../plugin/scripts/cdi_audit.py) | 13 of 13 cases, on every PR |
| H1. Trust what the AI settles | [#33](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/33) | [use-case card](../../plugin/rules/use-cases/hypotension.yaml), [worker](../../plugin/skills/judge-documentation/SKILL.md), [reviewer](../../plugin/agents/audit-reviewer.md) | *Missed* on the [scoreboard](../../evals/scoreboard.md) |
| H2. Save the audit nurse's time | [#34](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/34) | [the two escalation rules](../3-evaluate/scorecard.md) | *Escalated* on the [scoreboard](../../evals/scoreboard.md) |

## Go, or stop?
**Continue, not ready for a pilot.** Missed is between the lines on two runs, and neither baseline exists. In this demo the next step is to
connect the loop with scripted nurses. That proves the loop works, not that the AI is good enough. Every decision so far, with its
number: [decision log](../decisions.md).

## Where the nine questions come from
Common product practice and Anthropic's advice to [define success criteria](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) first, arranged to cover what the Claude Certified Architect – Professional exam (CCAR-P) asks of an architect. The exam
does not prescribe a PRD format; this mapping is ours.

| Exam domain | Questions |
|---|---|
| Solution design and architecture | 1, 3, 8 |
| Evaluation, testing and optimization | 4, 5, 6 |
| Governance, safety and risk | 2, 9 |
| Stakeholder communication and lifecycle | 2, 5, 7 |

Models and prompting, integration, and developer productivity belong to step 2, [how we build](../2-build/how-we-build.md).
