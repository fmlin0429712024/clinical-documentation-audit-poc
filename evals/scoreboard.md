# Scoreboard

The only page a stakeholder needs. One row per recorded run, newest last. Lower is better in both columns, and they only
mean something together: if the two AIs simply grow more alike, **escalated** falls, but **missed** gives it away.

- **Missed**: both AIs were wrong together, so nobody was told. Can we trust it?
- **Escalated**: they disagreed, so the audit nurse had to read the log. How tired is she?

Add a row with `python3 scripts/run_evals.py judge --runs 3 --record`. How the scoring works: [`docs/scorecard.md`](../docs/scorecard.md).

| Date | Plugin | Model | Treatments scored | Missed | Escalated | Answers by |
|---|---|---|--:|--:|--:|---|
