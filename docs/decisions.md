# Decision log

One line per round. Newest first. A round ends when a hypothesis or an eval run has a number.

| Date | Hypothesis / eval | Measured | Decision | Why |
|---|---|---|---|---|
| 2026-12-30 | First lap of the online loop, [#106](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/106): one sentence in the worker's prompt, two new practice cases, 1.5.3, Gemini, 3 runs | Practice: missed 0/78, escalated 0/78 (was 3/72). Locked: missed 6/48 (**12%**, was 5/48), escalated 0/48 | continue | The mistake the nurse kept correcting is gone. Missed didn't move, and this loop can't move it: nobody disputes what both AIs miss. All right on practice and 12% missed on the locked pile also says that the practice pile has little left to teach. Next: spot checks |
| 2026-12-30 | Part two: Gemini 3.8 Flash takes the same exam, prompts unchanged, 3 runs | Practice: missed 0/72, escalated 3/72 (4%). Locked: missed 5/48 (**10%**), escalated 0/48 | continue, as a pre-release | Not a pass (line: 5%) and not a kill (20%). About where Haiku is, so the model isn't the bottleneck. The harness can be built around it |
| 2026-12-26 | Five scripted nurses, real Haiku, whole conversations | 1.5.1: 2 of 5. 1.5.2: 5, 5 and 4 of 5 | continue | The worker moved into its own context and no audit has stopped since, 18 in a row. The last miss is a rule id in one sentence |
| 2026-12-26 | Lap 2: code settles `orders`, plugin 1.4.0, Haiku, one run on a laptop and one in CI | Practice: missed 0/24 both times. Locked: missed 1/16 on the laptop, **3/16 in CI**, so 4/32 (12%) together; escalated 1/32 (3%) | continue, and stop tuning here | Not a pass (line: 5%) and not a kill (20%). The laptop run alone looked like a fall from 19% to 6%; the second run shows that was partly luck. Practice at 0% with locked at 12% still points to overfitting. Next time: at least 3 runs before calling a trend, and more locked treatments |
| 2026-12-25 | Lap 1: clearer wording in the card, plugin 1.3.0, Haiku, 1 run | Practice: missed 2/24 (8%, was 29%), escalated 0/24. Locked: missed 3/16 (**19%, no change**), escalated 0/16 | **pivot** | Practice improved and locked did not: we fitted the wording to the cases we studied. Both misses left are `orders`, the fault the wording was meant to fix. It has one right answer once `physician` is known, so in 1.4.0 code decides it |
| 2026-12-25 | Starting point on the 40-treatment exam, plugin 1.2.0, Haiku, 1 run | Practice: missed 7/24 (29%), escalated 3/24 (12%). Locked: missed 3/16 (19%), escalated 0/16 | **pivot**: improve the card | Just inside the kill line on the locked pile. No critical item was missed on the practice pile. Half of the 8 missed items were one fault: `orders` marked down when nobody had called the physician, so one lapse was counted twice. The rest were unclear wording in the card. Fixed in 1.3.0 |
| 2026-12-25 | Scorecard, first run, 8 treatments x 3 runs, Haiku | Missed 2/24 (8%), escalated 1/24 (4%) | **pivot** | Above the proposed 5% line. Both misses were ordinary items where the AIs were too strict (`late-for-a-reason.handoff`, `on-time-but-passive.orders`); no critical item was missed. The one escalation was an unreadable answer, not a dispute. Next: a bigger exam with a locked pile first, then fix the card, so the gain can be measured |
| 2026-12-25 | First version, 3 situations, 12 cases x 3 runs, Haiku | Worker 140/144, reviewer 143/144, silent miss 1/144, escalated 3/36 | **pivot** | The numbers were good, but any single dispute went to the nurse, however small, and the answers had no reasons. Replaced by the scorecard below; the two scores cannot be compared |
| 2026-12-25 | First live audits, by hand, demo record (6 events, 24 points) | Opus: worker 24/24, reviewer 24/24. Haiku: worker 24/24, reviewer 23/24, 1 case escalated | continue | One run each, and the 6 easier cases. The miss was caught and escalated; its rule ("monitored" is not a finding) went onto the reviewer's list |
| 2026-12-25 | First scored run, 12 cases x 1 run, Haiku | Worker 46/48, reviewer 45/48, silent miss 1/48 (2%), escalated 1/12 (8%) | continue | Inside both proposed lines, but one run only. Misses: `refusal-offered-only`, `cont-vague-change` |

## Rulings on what the experts changed

A correction is evidence, not yet the standard. Someone decides, and merging the PR is the decision. The nurses are fictional.

| Date | What she changed | Ruling | Why | What we did |
|---|---|---|---|---|
| 2026-12-26 | [#51](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/51) Lisa: the physician was called, it just wasn't written down | **The card stays** | We audit what is written, or nobody can check it. The card already says so: silence is `not_done` | The assistant now points out that the nurse who was there can add a late entry |
| 2026-12-26 | [#50](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/50) Lisa: a 40-minute gap in the readings was fine, she was busy treating | **The rule stays** | The gap is a fact, and her judgment of the care is recorded next to it. One case is not a pattern | Nothing yet. If other nurses say the same, we decide whether the rule needs an exception |
| 2026-12-26 | #61, #69 and #70: scripted nurses repeat both points | **Same rulings** | They read from a script, so repeating it adds no evidence | Closed. Only real use can show a pattern |

## Design decisions in the rebuild (2026-12-25)

| Decision | Why | Pattern |
|---|---|---|
| One implementation, as a plugin | Four versions of one workflow read as a study log. The old ones are in release `v0.9-legacy` | - |
| Fixed sequence, not an agent loop | The next step is always known | Prompt chaining |
| Rules in YAML, not two SQLite files | A changed threshold shows up in a PR diff; a binary file doesn't | Deterministic code for deterministic work |
| Three use-case skills became one skill + three cards | The instructions were the same; only the situation differed | Skill = how, data = what |
| Reviewer runs in its own context | A model reviewing its own reasoning tends to agree with it | Independent reviewer (evaluator) |
| Claude writes the reference answers | The showcase is about the method. Stated openly wherever a score appears | Known limit: same model family on both sides |
| The script is called by its path, with one wildcard permission rule | A `bin/` command was neater, but the Claude app refuses plugins that ship one (found by installing v1.4.0 as a customer) | Least privilege: one tool, one rule |

## The scorecard (2026-12-25)

| Decision | Why | Pattern |
|---|---|---|
| One situation, polished | One example that explains itself beats three that don't. The others are in the git history, before the PDLC layout | - |
| Three marks, no points | Nobody can say why a 7 is not an 8. `excused` holds the judgment | Rubric grading |
| Critical and ordinary items | One critical dispute decides, whatever the score | Explicit escalation criteria (CCAR-F 5.2) |
| Escalate on disputes, not on bad cases | A problem both agree on is a finding, however serious. The nurse is for what the AI cannot settle | Human in the loop |
| The score measures agreement between the two AIs | Whether the nurse did well is the result of the audit. The score says whether to believe it | Evaluator checks the worker |
| Pass mark 85%, not 90% | With eight items one dispute is already 88%. At 90%, every single slip would go to her | - |
| The nurse gets the whole log | No item can be judged out of context | Structured handoff |
| Confidence is counted, not asked for | Agreement with the reference, item by item | Calibration on labelled cases (CCAR-F 5.5) |
| `orders` applies only if the physician was reached, decided by code | Wording did not fix it. What follows from another answer is not a judgment | Deterministic code for deterministic work |
| Taught examples and exam cases are separate | Otherwise the score only shows memory | Held-out evaluation |
