# After an escalation: how one ruling makes the next version better

**Part two. The first lap is done, with a scripted nurse; spot checks come next.** In part one a nurse had to send us her corrections. On the cloud they are simply there, so the question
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

## What this loop can't see: the second loop, spot checks
Only disputes reach her. When both AIs are wrong in the same way, nobody is called and there is no row. That is the Missed number, about 12% now, and no amount of rulings on
disputes brings it down. So some of the audits that went through get a second look:

| What she also gets | Why | What it can't do |
|---|---|---|
| **The borderline ones:** passed, but the two AIs differed on one ordinary item (88%, the pass mark is 85%) | The best chance of finding something for her time | Say how often we are wrong. They were picked because they looked weak |
| **A random few of the rest,** 100% agreement included | The only honest estimate of Missed. Two AIs that make the same mistake agree completely, so it never looks borderline | Find much. Most of them will be fine |

**She marks first and sees the AIs' marks afterwards.** Otherwise she tends to agree with what is already there. Her row is the same as for a dispute, plus one field: why
she got it (dispute, borderline or random). The three are never added up into one number.

**This comes second,** after the loop for disputes has turned once. Everything else stays in the log: it can show that something changed, never who was right, so for now it
simply waits there in case somebody asks.

## How it runs on Google Cloud
Nobody sends anything. Each step picks up what the one before left behind.

![Two flows that meet in two places. The pipeline on GitHub hands the image to the application on Google Cloud. The application hands back a record of every audit and ruling through BigQuery](../images/two-flows.svg)

**BigQuery is where the application hands over to the pipeline.** The application only writes to it, the weekly count only reads from it. Neither has to be there when the other one works.

| Step | What does it | What it leaves behind | Where |
|---|---|---|---|
| Audit | The [harness](../../service/audit.py) on Cloud Run asks Gemini twice per treatment | One line `audited`: every mark and reason from both AIs, the result, the version | Cloud Logging, kept for about 30 days |
| Rule | The nurse, on the [page](../../service/web.py) | One line `ruled`: three marks, three reasons, whose side she took | Cloud Logging |
| Keep | A [log sink](../../infra/loop.tf) copies both kinds of lines by itself, within minutes | One row per line, one column per field | BigQuery: `cdi_audit_dev`, and a separate `cdi_audit_prod` |
| Count | A [GitHub workflow](../../.github/workflows/loop.yml), on Mondays or by hand. Its identity may read that table, and change nothing. Dev only, so far | A table "is it getting better?", and an issue if there is a pattern | GitHub |
| Fix | A pull request: the prompt or the card, plus a case for the gold set | A new version and its score | GitHub |

**So two things never meet in one place.** The exam answers and the scores are in GitHub and never go online. What happens online is in BigQuery, and has no answers except the nurse's. The only way from
one to the other is a pull request, and a person merges it.

| | Gold set and scoreboard | Rulings |
|---|---|---|
| **Kept in** | GitHub | BigQuery |
| **Answers the question** | May this version ship? | What do we fix next? |
| **If the program could see it** | It could copy the answers, and the exam would be worth nothing | Nothing lost: it is its own history |

## One ruling, followed all the way round
What happened on 30 December, with the scripted nurse:

1. **The log says:** "Nauseous. Hypotension managed." Fifteen minutes later the pressure is back.
2. **The first AI:** first response `done`, it was managed. **The second:** `not_done`, managed how? A critical item, so it goes to the nurse.
3. **She rules** `not_done`: "It says something was done, not what." The row says: sided with the reviewer.
4. **The same week,** here the same run, three more records like it. Four rulings, all to the same side: a pattern, and [issue #106](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/106) opens itself.
5. **The fix** is one sentence for the first AI: someone who wasn't there must be able to name the action. It doesn't quote the four records, or it would only learn those by heart.
6. **The exam grows by two:** this record, and its opposite, a note that is just as short but says "feet up". So the AI can't pass by simply becoming strict.
7. **Score:** the mistake is gone on the practice pile, 3 of 72 sent to the nurse before, 0 of 78 after. Missed on the locked pile: 12%, no better, as expected.
8. **Deployed, and looked at again:** the same seven treatments on dev, 4 disputes before, 0 after. Then one more look, because no disputes can also mean that both are wrong together: all four are now
   marked the way she ruled.

To see the rows yourself, in Cloud Shell:

```bash
bq query --nouse_legacy_sql 'SELECT jsonPayload.version, jsonPayload.record, jsonPayload.result
  FROM cdi_audit_dev.run_googleapis_com_stdout WHERE jsonPayload.event = "audited" ORDER BY 2, 1'
```

**Try it:** Actions, *Loop*, *Run workflow*. A [scripted nurse](../../scripts/scripted_nurse.py) audits eight fictional records on dev and rules on what waits for her. Then
[code counts](../../scripts/count_rulings.py), and opens an issue if there is a pattern. Several of the records are vague on purpose ("usual measures taken"), and everything she does is
marked as simulated. It shows that the loop turns. It says nothing about how often real nurses would disagree.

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

And one to ask every time: **what can this loop not see?** Here: mistakes both AIs share. That is what the spot checks are for.
