# Product brief

One page, written before the design. In a real project the audit lead signs it. Here everything is fictional, and this brief was
written after the first build, so the current scores are already filled in.

## The problem
Audit nurses read dialysis logs to check that patients were looked after properly. Most checks are simple: was there a reading,
was the treatment missed? A few are not: pressure stayed low for hours, did the nurse do enough? Those take the longest, and two
good auditors can disagree. Reading everything by hand is slow; letting an AI decide everything is unsafe.

## Who it is for, and who decides

| Role | Gets | Decides |
|---|---|---|
| Audit nurse | A short list instead of every log | Every case the two AIs dispute |
| Audit lead | Two numbers per version | The pass and kill lines, and whether to continue |
| Treating nurse | A finding with a quote and a reason | Nothing here. She is audited, not graded by a score |

The AI never makes a clinical, coding, billing or payment decision.

## Scope of the first round

| In | Out |
|---|---|
| Four rules with one right answer | Every other rule |
| One open question: low blood pressure | Refusal and care-plan changes (parked), falls |
| Fictional records, on a laptop and in CI | Real records, integration with a records system |

## What success means

| | Pass | Kill | Why this line |
|---|---|---|---|
| **H1. Can we trust it?** Missed | 5% or less | 20% or more | A missed case is one nobody will ever look at. At one in five, reading by hand is safer |
| **H2. Is it worth having?** Escalated | 20% or less | 50% or more | Above half, she reads nearly as much as before |

Measured on the locked pile, over at least 3 runs. The lines are our judgment, not an industry benchmark.
Current scores and state: [`pdlc.md`](pdlc.md).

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

## Decision after round one
**Continue, not ready to rely on.** H1 is between the lines, H2 is inside its pass line. Next: release it as a pre-release, connect
the audit nurse's rulings, then come back to H1.

---
*Shaped by Anthropic's advice to [define success criteria](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) before
building, and by the solution-design and stakeholder domains of the Claude Certified Architect Professional exam.*
