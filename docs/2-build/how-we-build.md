# How we build

The engine room: ordinary software discipline, kept light.

1. **Issue.** One problem, and what "done" means.
2. **Branch and pull request.** One issue, one PR. AI writes it.
3. **CI.** Lint, tests, the rule cases and the plugin build run on every PR. A broken rule blocks the merge.
4. **Scores.** A change to the audit itself is also scored ([step 3](../3-evaluate/testing.md)), by label, because it costs money.
5. **A human merges.** AI never merges, releases or pushes to `main`.

House rules for anyone working here, human or AI: [`CLAUDE.md`](../../CLAUDE.md).

## Every manual trigger, and what it costs

Nothing that costs money runs by itself.

| Want to... | Do this | Costs |
|---|---|---|
| Score worker and reviewer against the reference answers | label **`run-judgment-eval`** on a PR | 80 Haiku calls (40 treatments x 2 roles); needs secret `ANTHROPIC_API_KEY` |
| Score them on your own machine | `python3 scripts/run_evals.py judge` | 80 Haiku calls on your Claude login, no API key |
| Add a run to the scoreboard history | `python3 scripts/run_evals.py judge --record` | the same calls, on your Claude login |
| Get an AI code review | label **`claude-review`** on a PR | one Haiku call; same secret |
| Run the rule scoreboard | `python scripts/run_evals.py rules --held-out` | free |
| Accept a new rule baseline | `python scripts/run_evals.py rules --record` | free |
| Ship the plugin | publish a GitHub release; the zip is built and attached | free |

## Why the product looks like this

| Constraint | So we chose |
|---|---|
| Some answers must be exact and repeatable | Rules in code, with no AI |
| The order of the steps is always known | A fixed workflow, not a free-running agent |
| An AI tends to agree with itself | A second AI in a fresh context, looking for mistakes |
| A nurse's time is the scarce part | Two written rules for when she is needed |
| Patient records should stay where they are | A plugin on the user's side, not a hosted service. The price: we only see what they send back |
| Low cost per audit | The small model first: two calls per judged treatment |
