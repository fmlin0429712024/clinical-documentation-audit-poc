# Decision log

One line per round. Newest first. A round ends when a hypothesis or an eval run has a number.

| Date | Hypothesis / eval | Measured | Decision | Why |
|---|---|---|---|---|
| - | - | Nothing measured on judgment yet | - | - |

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
