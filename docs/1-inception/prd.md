# PRD: dialysis documentation audit

One page: the problem, the scope, and the numbers that decide. In a real project the audit lead signs it before the design starts.
Here everything is fictional, and this page was written after the first build, so the current scores are already filled in.

Where it is heading: the [vision](vision.md). This page covers the first round.

## The problem
Audit nurses read dialysis logs to check that patients were looked after properly. Most checks are simple: was there a reading,
was the treatment missed? A few are not: pressure stayed low for hours, did the nurse do enough? Those take the longest, and two
good auditors can disagree. Reading everything by hand is slow; letting an AI decide everything is unsafe.

## Who it is for, and who decides

| Role | Gets | Decides |
|---|---|---|
| Audit nurse, an expert inside the company | An audit that is already done, with reasons. Later, a short list instead of every log | During a pilot, everything. Later, every case the two AIs dispute |
| Audit lead | Two numbers per version | The pass and kill lines, and whether to continue |
| Treating nurse | A finding with a quote and a reason | Nothing here. She is audited, not graded by a score |

The AI never makes a clinical, coding, billing or payment decision.

## Scope of the first round

| In | Out |
|---|---|
| Four rules with one right answer | Every other rule |
| One open question: low blood pressure | Treatment refusal, care-plan changes, falls |
| Fictional records, on a laptop and in CI | Real records, integration with a records system |

## What success means

| | Pass | Kill | Why this line |
|---|---|---|---|
| **H1. Can we trust it?** Missed | 5% or less | 20% or more | A missed case is one nobody will ever look at. At one in five, reading by hand is safer |
| **H2. Is it worth having?** Escalated | 20% or less | 50% or more | Above half, she reads nearly as much as before |

Measured on the locked pile, over at least 3 runs. The lines are our judgment, not an industry benchmark.
Current scores: [step by step](../README.md). As data: [`hypotheses.yaml`](hypotheses.yaml).

**No baseline yet.** We don't know how long a manual audit takes, or how often two audit nurses agree. In a real project we
would measure both **before** switching anything on, because afterwards the "before" can't be recovered.

## Constraints that shaped the design

| Constraint | So we chose |
|---|---|
| Some answers must be exact and repeatable | Rules in code, with no AI |
| The order of the steps is always known | A fixed workflow, not a free-running agent |
| An AI tends to agree with itself | A second AI in a fresh context, looking for mistakes |
| A nurse's time is the scarce part | Two written rules for when she is needed |
| Patient records should stay where they are | A plugin on the user's side, not a hosted service. The price: we don't see how it is used |
| Low cost per audit | The small model first: two calls per judged treatment |

## Main risks

| Risk | What we do | Still open |
|---|---|---|
| Both AIs are wrong together | The exam measures it as *missed* | Two runs say about 12%, above the line |
| We tune to our own exam | A locked pile we never study | Only 16 treatments, so scores jump between runs |
| The answer key is wrong | Every answer has a reason | No clinician has reviewed it |
| People stop checking | The report shows quotes, disputes and what was not checked | Nobody samples settled cases yet |

## From need to proof

Every need can be followed to the thing that meets it and the number that checks it.

| Need | Tracked in | Built in | Proof |
|---|---|---|---|
| Exact checks are always exact | [`rules.yaml`](../../evals/rules.yaml) | [`deterministic.yaml`](../../plugin/rules/deterministic.yaml), [`cdi_audit.py`](../../plugin/scripts/cdi_audit.py) | 13 of 13 cases, on every PR |
| H1. Trust what the AI settles | [#33](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/33) | [use-case card](../../plugin/rules/use-cases/hypotension.yaml), [worker](../../plugin/skills/judge-documentation/SKILL.md), [reviewer](../../plugin/agents/audit-reviewer.md) | *Missed* on the [scoreboard](../../evals/scoreboard.md) |
| H2. Save the audit nurse's time | [#34](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/34) | [the two escalation rules](../3-evaluate/scorecard.md) | *Escalated* on the [scoreboard](../../evals/scoreboard.md) |

## Decision after round one
**Continue, not ready to rely on:** in a pilot, the audit nurse would still read every result (level 1 of the [vision](vision.md)). H1 is between the lines, H2 is inside its pass line. It went out as pre-release v1.4.0. Next: connect the
audit nurse's rulings, then come back to H1.

---
*Shaped by Anthropic's advice to [define success criteria](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) before
building, and by the solution-design and stakeholder domains of the Claude Certified Architect Professional exam.*
