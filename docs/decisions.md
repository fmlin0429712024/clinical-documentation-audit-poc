# Decision log

One line per round. Newest first. A round ends when a hypothesis or an eval run has a number.

| Date | Hypothesis / eval | Measured | Decision | Why |
|---|---|---|---|---|
| 2026-12-25 | First baseline, 12 cases x 3 runs, Haiku ([scores](../evals/results/judgment-2026-12-25.json)) | Worker 140/144, reviewer 143/144, silent miss 1/144 (0.7%), escalated 3/36 (8%) | continue | Inside both proposed lines. The reviewer caught 3 of the worker's 4 misses. Known limit: its newest rules came from these same cases, so new unseen cases are needed |
| 2026-12-25 | First live audits, by hand, demo record (6 events, 24 points) | Opus: worker 24/24, reviewer 24/24. Haiku: worker 24/24, reviewer 23/24, 1 case escalated | continue | One run each, and the 6 easier cases. The miss was caught and escalated; its rule ("monitored" is not a finding) went onto the reviewer's list |
| 2026-12-25 | First scored run, 12 cases x 1 run, Haiku | Worker 46/48, reviewer 45/48, silent miss 1/48 (2%), escalated 1/12 (8%) | continue | Inside both proposed lines, but one run only. Misses: `refusal-offered-only`, `cont-vague-change` |

## Design decisions in the rebuild (2026-12-25)

| Decision | Why | Pattern |
|---|---|---|
| One implementation, as a plugin | Four versions of one workflow read as a study log. The old ones are in release `v0.9-legacy` | - |
| Fixed sequence, not an agent loop | The next step is always known | Prompt chaining |
| Rules in YAML, not two SQLite files | A changed threshold shows up in a PR diff; a binary file doesn't | Deterministic code for deterministic work |
| Three use-case skills became one skill + three cards | The instructions were the same; only the situation differed | Skill = how, data = what |
| Reviewer runs in its own context | A model reviewing its own reasoning tends to agree with it | Independent reviewer (evaluator) |
| Escalate on disagreement, decided by code | Self-reported confidence is not reliable | Explicit escalation trigger |
| Nurse sees only disagreements | Her time is the scarce part. Agreed-but-wrong cases are caught by the eval, not by spot checks | Human in the loop |
| Claude writes the reference answers | The showcase is about the method. Stated openly wherever a score appears | Known limit: same model family on both sides |
| The script is a plugin command, `cdi-audit` | The model wrote its path three different ways, and headless permission rules matched only some of them | Least privilege: one tool, one rule |
