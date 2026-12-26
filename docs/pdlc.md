# The product loop

SDLC asks *is it built right?* PDLC asks *is it worth building, and is it working?* The first one is the engine inside the second.

```mermaid
flowchart LR
  brief["Brief<br/>problem, users, scope"] --> hyp["Hypothesis<br/>pass line, kill line"]
  hyp --> build["Build<br/>PR + CI"]
  build --> eval["Evaluate<br/>scoreboard"]
  eval --> rel["Release<br/>plugin"]
  rel --> use["Use<br/>audit nurse's rulings"]
  use --> dec{"Decide"}
  eval --> dec
  dec -- "continue / pivot" --> hyp
  dec -- kill --> retire["Retire"]
```

We don't start with a brainstorm. **An idea counts once it has a number that would prove it, and a number that would kill it.**

| Step | Question | What proves it | State |
|---|---|---|---|
| Brief | What problem, for whom, and what is out? | [`brief.md`](brief.md) | done |
| Hypothesis | What do we believe, and what would change our mind? | Issues #33 and #34, `evals/hypotheses.yaml` | done |
| Build | Is the change built right? | One issue, one PR; CI blocks a broken rule | done |
| Evaluate | Is it good enough? | `evals/scoreboard.md`, on a laptop and in CI | done, first round |
| Release | Can someone else install it? | A versioned plugin on a GitHub release | workflow built, **never used yet** |
| Use | What happens on cases we never wrote? | The audit nurse's rulings, coming back as issues | **missing** |
| Decide | Continue, pivot or kill? | `docs/decisions.md`, one line per round | done, every round |
| Retire | When do we stop? | The kill lines above | lines set, not needed |

First pass: every step exists in its simplest form. Depth comes in later rounds.

## The two bets

| | Pass | Kill | Now (plugin 1.4.0, two runs) |
|---|---|---|---|
| **H1. Can we trust it?** Missed | 5% or less | 20% or more | about 12%: pivot |
| **H2. Is it worth having?** Escalated | 20% or less | 50% or more | about 3%: inside the pass line |

They are read together. Sending everything to the nurse would pass the first and kill the second.

## Two loops, one idea

| | Before release | After release |
|---|---|---|
| Cases come from | The exam we wrote | Real use |
| Who knows the answer | The answer key | Nobody, until the audit nurse rules |
| It decides | Can this change ship? | Where should the product go? |

They connect in one place: a ruling after release becomes a new exam case, so the same mistake cannot ship twice.
