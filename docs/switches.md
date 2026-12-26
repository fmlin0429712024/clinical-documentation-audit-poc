# Switches

Every manual trigger, and what it costs. Nothing that costs money runs by itself.

| Want to... | Do this | Costs |
|---|---|---|
| Score worker and reviewer against the reference answers | label **`run-judgment-eval`** on a PR | 48 Haiku calls (8 cases x 3 runs x 2 roles); needs secret `ANTHROPIC_API_KEY` |
| Score them on your own machine | `python3 scripts/run_evals.py judge` | 16 Haiku calls per run on your Claude login, no API key |
| Add a run to the scoreboard history | `python3 scripts/run_evals.py judge --runs 3 --record` | the same calls, on your Claude login |
| Get an AI code review | label **`claude-review`** on a PR | one Haiku call; same secret |
| Run the rule scoreboard | `python scripts/run_evals.py rules --held-out` | free |
| Accept a new rule baseline | `python scripts/run_evals.py rules --record` | free |
| Ship the plugin | publish a GitHub release; the zip is built and attached | free |

Automatic: lint, tests, rule scoreboard gate and plugin build on every PR.
