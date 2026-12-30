# After an escalation: how one ruling makes the next version better

**Part two, the design. Being built, one step at a time.** In part one a nurse had to send us her corrections. On the cloud they are simply there, so the question
is no longer how to get them, but how to learn from them.

```mermaid
flowchart LR
  D["1. The two AIs disagree"] --> N["2. The nurse rules"] --> R["3. One row:<br/>three marks, three reasons"]
  R --> P["4. Once a week:<br/>is there a pattern?"]
  P -- no --> W["Wait and count"]
  P -- yes --> I["5. One issue"] --> F["6. A person accepts.<br/>Fix it, and add the case to the gold set"]
  F --> E["7. Offline evals, deploy"] --> C["8. Did it stop?"] --> D
```

## One ruling, one row
The nurse does two things: she picks a mark and says why, in a sentence. Everything else is known already, so she isn't asked.

| In the row | Where it comes from |
|---|---|
| Her mark and her words | The nurse |
| Each AI's mark and its reason | The audit |
| Whose side she took: the first AI, the second, or neither | Code compares the marks |
| Which case, which item, which version, which model, when | The system |

**The row is evidence, not yet a task.** One ruling can be an odd case, or one nurse's view. An issue for each would bury us within a week.

## When is it a pattern?
Once a week code groups the rows by item. **Three rulings or more on the same item, and at least two thirds of them pointing the same way,** make one issue. Fewer than
that: wait and count. The numbers are a first guess, to be tuned like any other.

Whose side she takes says where to look:

| What the rulings show | What it means | Where to look first |
|---|---|---|
| She sides with the **second AI** | The first one keeps making a mistake. It gets caught, but every time costs her a look | The worker's prompt |
| She sides with the **first AI** | The second one raises false alarms | The reviewer's list |
| She sides with **neither** | Both read the card differently from her. The most valuable kind | The card |
| She goes **both ways** on the same item | The card doesn't settle it, perhaps not even among nurses | A person decides first, then the card. No prompt can fix this |

Code counts and opens the issue. AI may suggest the cause and a fix, from her words. A person decides.

## Closing the loop
1. A person accepts the issue. One of its cases, with her ruling as the answer, joins the gold set, in the practice pile.
2. The fix has to pass the offline evals, old cases and new one together. So a fix can't quietly break something else.
3. It is deployed. **Then we look at the same item again:** did the disputes stop? If not, the issue is opened again. Without this last look it isn't a loop, only a to-do list.

## What this loop can't see
Only disputes reach her. When both AIs are wrong in the same way, nobody is called and there is no row. That is the Missed number, about 10% now, and no amount of rulings
brings it down. Only a random few of the passes, read by a person, can find those. They come next, after this loop turns.

## And the audits nobody escalated?
They are all in the log, but without a person there is no answer in them. They can tell us that **something changed**, never **who was right**: this week the AIs disagree
twice as often, or one item suddenly fails everywhere. That is an alarm, and somebody still has to look.

**Skipped for now.** With a handful of fictional records a trend would mean nothing. The rows are kept, so nothing is lost by waiting.

## Where it lives

| | Now | Step |
|---|---|---|
| The rulings | A line in Google Cloud Logging, kept for about 30 days | 1 |
| Their history | A BigQuery table, filled from the log by itself | 2 |
| The weekly count, and the issue | A scheduled GitHub workflow that may read that one table | 3 |
| The first ruling in the gold set, and the look back | By pull request | 4 |

With four demo records there is no pattern to find, so step 3 needs made-up volume: a larger batch of fictional records and a scripted nurse, marked as simulated. That
shows that the loop turns. It says nothing about how often real nurses would disagree.

## The same recipe for another problem
Nothing above is about dialysis. For any work that AI does and an expert checks, answer six questions, in this order:

| Question | Here |
|---|---|
| **1. What is one piece of work, and what are its parts?** Judge parts, not the whole | One treatment, eight items |
| **2. What makes us doubt a result?** | Two AIs disagree |
| **3. Who has the last word, and what does she leave behind in one breath?** Ask for nothing the system already knows | The audit nurse: a mark and a sentence |
| **4. When do single cases become a pattern?** | Three on one item, two thirds the same way |
| **5. What does the pattern tell us to fix?** | Whose side she took: prompt, reviewer or card |
| **6. How do we know the fix worked?** | It passes the exam, and the disputes stop |

And one to ask every time: **what can this loop not see?**
