# Feedback after release

**Designed, not built yet.**

Before release we wrote the cases, so we know the answers. After release nobody does, until the expert rules. This page is how
her rulings come back to us.

## Who uses it
Not the public. This is a tool inside a company, for its audit team: expert nurses whose job is already to check quality.
Success is the value it brings them, not downloads.

## What she does: her normal work
She audits, reads the result, and changes a mark when she disagrees, or just says what she thinks. No form, no button, no "report
an issue". A changed mark is the strongest signal, because it is an answer. Her words explain it.

| Moment | What happens |
|---|---|
| She agrees | Nothing. Silence is recorded as agreement only if she opened the result |
| She changes an ordinary item | It is noted |
| She changes a **critical** item | One question, once: "What made you change it? One sentence is enough." She may skip it |
| She audits the same record again | It is noted. It usually means the case was hard |

## How her words become an issue
On her side, where the record is, AI puts three things next to each other: what she said, what happened in the treatment, and what
our card and nearest exam cases say. Then it sorts:

| What it finds | What we do |
|---|---|
| The card is clear and the AI didn't follow it | Fix the AI's instructions |
| The card says nothing about this situation | Add it to the card |
| She disagrees with the card or an exam answer | People decide. The standard may be wrong, or she may be |
| Two nurses disagree with each other | People decide, then the card says which |
| A remark with nothing to fix | Count it. No issue |

**AI drafts, it doesn't rule.** One nurse's view is evidence, not yet the standard. It becomes an exam answer only when a person
approves the pull request.

## What is written down
One line per audit, in a log on her side, as soon as the audit is done. Not when the chat ends: some people keep one open for months.

| Kept on her side | Sent back, once a day |
|---|---|
| The record, the chat, her exact words | Per item: what the AI marked, what she changed it to |
| Which record it was | A random case number that means nothing outside |
| | What kind of problem it is, and a short reason with nothing that identifies a patient |
| | How many audits, how many changed |

A quiet day is sent too. "30 audits, none changed" is good news, and it is data.

## What happens to it here

```mermaid
flowchart LR
  A["Expert corrects a mark"] --> L["Log on her side"]
  L -->|"once a day,<br/>no patient data"| S["Daily summary"]
  S -->|"nothing changed"| D["Dashboard<br/>use and agreement"]
  S -->|"something changed"| I["Issue<br/>label: customer"]
  I --> E["New exam case"]
  E --> C["Better card"] --> V["Next version"] --> A
```

An issue always shows the AI's mark, her mark and her reason. The AI may tidy her words, never add to them. Her exact words stay in
the log on her side, so the summary can be checked against them.
Issues from use carry the label `customer`. Our own work keeps its own labels, so the two never mix.

## Rules we don't bend
- **Everyone knows.** The company agrees in writing, and every nurse is told on day one what is logged and why. She never has to
  do anything, but it is never hidden from her.
- **It measures the AI, not her.** No names, no ranking of nurses, no use in reviews.
- **The record never leaves.**

## How we will show it
Ten scripted expert nurses in CI, each with a habit: one agrees with everything, one is strict about physicians, one audits the
same record twice. They use new fictional treatments, and their corrections become the log, the dashboard and the issues.

This proves that the loop is connected. It does not prove that the AI is right, because we wrote the nurses too.

## Order of work
1. The local log, and the one question on a critical change.
2. The daily summary: compare, sort, and open an issue if there is something to fix.
3. Ten scripted nurses in CI, and a one-page dashboard.
4. A correction becomes an exam case, through a normal pull request, and we measure whether the number moved.

## Before real records
Access controls, a privacy review, clinical governance, versioned policies, an audit trail, and a named owner.
