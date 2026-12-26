# Feedback from use

What comes back after release. Everything happens in GitHub: no server, no database, no queue.

| What | Where | Who writes it |
|---|---|---|
| Every day, quiet ones included: how many audited, how many changed | [`daily.csv`](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/blob/feedback-data/feedback/daily.csv), our "database" | [a workflow](../.github/workflows/feedback.yml), one row per summary |
| Each thing an expert changed | [issues labelled `customer`](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues?q=label%3Acustomer) | the same workflow, one issue per correction |
| The record and her exact words | not here | they stay in the chat where the audit ran |

**Why the table is on its own branch,** `feedback-data`: the code on `main` only changes through a reviewed PR. Daily numbers are data, not
code, and arrive without one. It appears with the first summary.

How it works, and why: [feedback after release](../docs/5-operate/feedback.md).
