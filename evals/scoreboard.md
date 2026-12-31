# Scoreboard

The only page a stakeholder needs. One row per recorded run, newest last. Lower is better everywhere, and the numbers only
mean something together: if the two AIs simply grow more alike, **escalated** falls, but **missed** gives it away.

- **Missed**: both AIs were wrong together, so nobody was told. Can we trust it?
- **Escalated**: the audit nurse had to read the log. How tired is she?
- **Practice / locked**: we study our mistakes on the practice pile. The locked pile is only ever scored, so it shows whether
  the AI learned the idea or memorised the cases.
- **Code**: the fingerprint of the files that decide a mark, taken when the exam started. Production opens only for code with the same one.
  The column came later: for 1.5.3 it was worked out from the commit that recorded the exam, older rows have none.

Add a row with `python3 scripts/run_evals.py judge --record`. How the scoring works: [`docs/3-evaluate/scorecard.md`](../docs/3-evaluate/scorecard.md).

| Date | Plugin | Model | Treatments x runs | Missed, practice | Missed, locked | Escalated, practice | Escalated, locked | Answers by | Code |
|---|---|---|--:|--:|--:|--:|--:|---|---|
| 2026-12-25 | 1.1.0 | claude-haiku-5-5 | 8 x 3 | 8% | - | 4% | - | claude | - |
| 2026-12-25 | 1.2.0 | claude-haiku-5-5 | 40 x 1 | 29% | 19% | 12% | 0% | claude | - |
| 2026-12-25 | 1.3.0 | claude-haiku-5-5 | 40 x 1 | 8% | 19% | 0% | 0% | claude | - |
| 2026-12-25 | 1.4.0 | claude-haiku-5-5 | 40 x 1 | 0% | 6% | 0% | 6% | claude | - |
| 2026-12-26 | 1.4.0 | claude-haiku-5-5, in CI | 40 x 1 | 0% | 19% | 0% | 0% | claude | - |
| 2026-12-30 | 1.5.2 | gemini-3.8-flash | 40 x 3 | 0% | 10% | 4% | 0% | claude | - |
| 2026-12-30 | 1.5.3 | gemini-3.8-flash | 42 x 3 | 0% | 12% | 0% | 0% | claude | f31076bfb78c |
