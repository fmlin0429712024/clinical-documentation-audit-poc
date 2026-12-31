# The product, step by step

This is part one, the plugin. [Part two](part-two.md) takes it to the cloud: [from a merge to production](4-deliver/cloud.md), and [the online eval loop](5-operate/after-escalation.md).

**Hypothesis, build, learn.** That is the product development life cycle (PDLC) in three beats.

| Beat | What happens | Folders |
|---|---|---|
| **Hypothesis** | Write down what winning and losing look like, before the result | 1 Inception |
| **Build** | Make it, and ship it only when it passes the exam | 2 Build, 3 Evaluate, 4 Deliver |
| **Learn** | Expert corrections become the next exam. Continue, change course, or stop | 5 Operate |

The usual software life cycle (SDLC) asks *is it built right?* and lives inside the second beat. PDLC also asks *is it worth building?*

```mermaid
flowchart LR
  A["1 Inception<br/>problem, pass line, kill line"] --> B["2 Build<br/>issue, PR, CI"]
  B --> C["3 Evaluate<br/>scoreboard"]
  C -- not yet --> B
  C --> D["4 Deliver<br/>versioned plugin"]
  D --> E["5 Operate<br/>audit nurse's rulings"]
  E -- "continue or pivot" --> A
  E -- kill --> F["Retire"]
```

| Step | Question | Open this | State |
|---|---|---|---|
| **1. Inception** | Is it worth building, and what would change our mind? | [Vision](1-inception/vision.md), [PRD](1-inception/prd.md) | done |
| **2. Build** | Is each change built right? | [How we build](2-build/how-we-build.md) | done |
| **3. Evaluate** | Is it good enough? | [Two kinds of evals](3-evaluate/two-evals.md), [how scoring works](3-evaluate/scorecard.md), [how to run it](3-evaluate/testing.md), [scoreboard](../evals/scoreboard.md) | first round done |
| **4. Deliver** | Can someone else install it? | [How we release](4-deliver/release.md) | installed and tried as a customer; see [releases](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/releases) |
| **5. Operate** | What happens on cases we never wrote? | [Feedback after release](5-operate/feedback.md), [the first turn](5-operate/first-turn.md) | works by hand, and with five scripted nurses in CI |

After every round we write one line in the [decision log](decisions.md): continue, pivot or kill, with the number behind it.

**Steps 3 and 5 are the [two kinds of evals](3-evaluate/two-evals.md).** Offline, before release, the answers are known. Online, after release, they
aren't, and the expert's corrections become the next answers.

First pass: every step exists in its simplest form. Depth comes in later rounds.

## The two hypotheses

| | Pass | Kill | Now (plugin 1.4.0, two runs) |
|---|---|---|---|
| **H1. Can we trust it?** Missed | 5% or less | 20% or more | about 12%: pivot |
| **H2. Is it worth having?** Escalated | 20% or less | 50% or more | about 3%: inside the pass line |

They are read together. Sending everything to the nurse would pass the first and kill the second.
