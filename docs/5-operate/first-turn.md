# The first turn of the loop

26 December 2026. One day, from "how would a nurse tell us?" to five nurses doing it by themselves. All nurses and records are made up;
the results are real.

## First by hand, so you can see what it is
One person plays the audit nurse, in the Claude app. Anyone can repeat this with the [latest release](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/releases).

| | The nurse | What happens |
|---|---|---|
| 1 | Drops a record into a new chat: "Audit this record" | A report: what is wrong, with a quote for each |
| 2 | "I think the physician call on 6 March counts as done." | "Noted. I didn't see one in the notes for that day, only on the 9th. If you mixed them up, I'll change it back." |
| 3 | "I'm Lisa. Wrap up the day." | A link |
| 4 | Opens the link and presses **Create** | GitHub adds a row to the table, opens an issue for the change, and closes the summary |

## Then the same thing, by itself
Those four lines are a script. So we wrote [five of them](../../evals/nurses.yaml), one per nurse, each with her own habit. CI starts five
conversations at once, sends the lines one by one, and presses the button. Code then checks what came out. Fifty nurses would be more
lines in a file, not more work.

## What each version showed

| Version | How it was tried | What came out | What we changed |
|---|---|---|---|
| 1.5.0 | By hand, in the Claude app | The loop closed: one click, one row, two issues. But the audit stopped halfway until told "continue", spoke in rule ids, and asked the nurse to justify herself before noting her view | Told it to go on. Note first, then speak. Plain words |
| 1.5.1 | By hand, once | All three seemed fixed | Released |
| 1.5.1 | **Five scripted nurses in CI** | **2 of 5.** Two audits stopped halfway again. One nurse did everything right, but her log landed in another folder | The worker got its own context. The log got one fixed place |
| 1.5.2 | Five scripted nurses, three times | **5 of 5, 5 of 5, 4 of 5.** No audit stopped. The one miss: a rule id in a sentence to the nurse | [Noted for later](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/71) |

One run of five nurses takes about two minutes.

## What it taught us
1. **Structure beats instructions.** "Don't stop" in the prompt didn't hold. Moving the worker out of the main conversation has, so far.
2. **One good run proves nothing.** The fix that passed by hand failed in two of five conversations an hour later.
3. **Still, go through it by hand first.** No script would have noticed that being asked for proof is annoying.
4. **The checker can be wrong too.** Maria's audit was fine; our test looked for her log in the wrong place. And the very first run failed
   for all five, because the test had forgotten a permission.
5. **Test from where the user stands.** What worked in our own folder failed in the nurse's.
6. **Not every correction changes the standard.** Of the first two, both were heard, ruled on and turned down, with a reason:
   [rulings](../decisions.md#rulings-on-what-the-experts-changed).

## What it doesn't show
We wrote the nurses, so they prove that the loop is connected, not that the audits are right. And no correction has moved a score yet. That
is the next turn: a correction that is accepted, becomes an exam case, and changes the number.
