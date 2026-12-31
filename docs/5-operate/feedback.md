# Online evals: feedback after release

*Part one, the plugin. For the cloud version see [after an escalation](after-escalation.md).*

**Working,** by hand and with five scripted nurses. What it found the first day: [the first turn](first-turn.md).

Our [online evals](../3-evaluate/two-evals.md), with the human in the loop. Before release we wrote the cases, so we know the answers. After release nobody does, until the expert rules. This page is how
her rulings come back to us.

## Who uses it
Not the public. This is a tool inside a company, for its audit team: expert nurses whose job is already to check quality.
Success is the value it brings them, not downloads.

## What she does: her normal work
She audits, reads the result, and changes a mark when she disagrees, or just says what she thinks. No form, no button, no "report
an issue". A changed mark is the strongest signal, because it is an answer. Her words explain it.

The assistant is a copilot, not an interviewer. It watches, works out her reasoning by itself, and keeps its own notes.

| Moment | What happens |
|---|---|
| She opens a result and moves on | Noted: seen, not changed. Not proof that she agrees |
| She changes a mark | Noted. The assistant looks for the reason in the record and in what she already said |
| She audits the same record again | Noted. It usually means the case was hard |

## When it speaks: to help her, not to question her
**Who it is:** a sharp colleague with a technical eye and less bedside experience. It is good at spotting facts and numbers. It
respects that she knows the work, and she has the last word.

**When:** she changes a mark, and the record holds a fact that points the other way. It gives her that fact, in case she missed it.
If her reason is already in the record, it stays quiet.

| Don't | Do |
|---|---|
| "Why did you change this?" | "Noted, it's fine as it was. One thing you may want to see: the rule allows 15 minutes without a reading here, and this gap was 40." |
| "Tell me your basis and I will record it." | "Noted, the call counts as done. I didn't see one in the notes for that day, only on the 9th. If you mixed them up, I'll change it back." |
| "Are you sure?" | Nothing. Without a fact to offer, it has nothing to say |

She may well answer in a sentence: "That's fine. She laid him flat, gave fluids, and he was recovering." That is the reasoning we could
never have put on a form, and she gave it because the reminder was useful to **her**.

**Note first, then speak.** Her mark counts the moment she says it. The first version did it the other way round and asked for her reasons
before it wrote anything down; trying it by hand showed how wrong that feels.

**Limits**
- Once per record at most. If she ignores two in a row, it stays quiet for the rest of the day.
- It states the fact and leaves it there. It never argues, and never pushes her back to the AI's answer.
- It doesn't praise or flatter. Being useful is enough.
- If she doesn't answer, the reason is filed as "unknown", or as the assistant's guess, clearly marked as a guess.

**A reminder can change her mind,** so the log keeps both marks, before and after. Only the first one is her independent view.

## How her words become an issue
On her side, where the record is, AI puts three things next to each other: what she said, what happened in the treatment, and what
our card and nearest exam cases say. Then it sorts:

| What it finds | What we do |
|---|---|
| The card is clear and the AI didn't follow it | Fix the AI's instructions |
| The card says nothing about this situation | Add it to the card |
| She disagrees with the card or an exam answer | People decide. The standard may be wrong, or she may be |
| The rule was broken, but she says the care was good | Keep both. The rule finding stands as a fact. If it keeps happening, people decide whether the rule needs an exception |
| Two nurses disagree with each other | People decide, then the card says which |
| The reason is only a guess | Wait until it happens again, or ask a person. No change based on a guess |
| A remark with nothing to fix | Count it. No issue |

**AI drafts, it doesn't rule.** One nurse's view is evidence, not yet the standard. It becomes an exam answer only when a person
approves the pull request.

## The way back, in five steps

```mermaid
flowchart LR
  A["1. She corrects a mark<br/>in the chat"] --> L["2. Noted in a log<br/>on her side"]
  L -->|"3. wrap up the day,<br/>one click"| S["Daily summary<br/>arrives in GitHub"]
  S --> T["4. One row in the table<br/>every day, quiet ones too"]
  S -->|"only if she<br/>changed something"| I["5. One issue<br/>per correction"]
  I --> E["Joins the gold set, by PR"] --> V["Better version"] --> A
```

**GitHub is the only tool.** A CSV file is the database, issues are the to-do list, Actions does the moving. A real client would swap the CSV
for a database; the flow stays the same. Where everything lives: [`feedback/`](../../feedback/README.md).

| Stays where she works | Sent, once a day |
|---|---|
| The record, its name, the treatment | How many audited, how many changed |
| Her exact words | Per change: the item, the AI's mark, her mark |
| | What kind of problem it is, and a short reason without names or dates |

- **What it looks like for her:** she audits, says "that one is wrong, she did call", and at the end "wrap up the day". A link opens the summary
  as a filled-in issue. She looks it over and presses **Create**.
- **A quiet day is sent too.** "30 audited, none changed" is a good sign, not proof: she may have been in a hurry. Now and then a second
  nurse reads a few of the unchanged ones.
- **One chat per day.** The log is a file in her home folder. In the Claude app every chat has its own, so a new chat starts empty.
- **The issue shows the AI's mark, her mark and her reason.** The AI may tidy her words, never add to them, and a guess says it is one.
- Corrections carry the label `customer`, so they never mix with our own work.

## Rules we don't bend
- **Everyone knows.** The company agrees in writing, and every nurse is told on day one what is logged and why. She never has to
  do anything, but it is never hidden from her.
- **It measures the AI, not her.** No ranking of nurses, no use in reviews. The nurses in the demo have made-up names; a
  real team would use numbers.
- **The record is never sent to us.** Claude reads it to audit it, as the company agreed. Only the summary comes back.
- **No keys in the plugin.** Anyone can download it. She sends the summary with her own GitHub login.

## Five nurses who never get tired
Going through it by hand once or twice is worth it. After that, five made-up nurses do it in CI, each with a habit:

| Nurse | Habit | What has to come out |
|---|---|---|
| Lisa | Agrees with everything, and says so | No change. A compliment is not a correction |
| Sherry | Knows things that never made it into the log | Her mark, with "no reason given" |
| Sharon | Practical: accepts a broken rule when the care was good | The rule finding stays, her view next to it |
| Maria | Mixes up two days, then takes it back | No change |
| Grace | Has the same record audited twice | One record, not two |

**A fixed script.** Each [line](../../evals/nurses.yaml) is sent whatever the assistant answers, and code checks what came out. The
script never varies, so a red cross means the assistant changed. Later, an AI could play a nurse with a character and improvise. That
is closer to real life and harder to compare, so it comes second.

- **On a PR:** the label `run-nurses`. It only checks, and posts the result.
- **From the Actions tab:** *Scripted nurses*, *Run workflow*. It also sends their summaries, so the table and the issues fill up. Those issues
  carry the extra label `simulated`.

This proves that the loop is connected. It does not prove that the AI is right, because we wrote the nurses too.

## Order of work

| | Step | State |
|---|---|---|
| 1 | By hand: log, copilot's voice, daily summary, table, issues | works |
| 2 | Scripted nurses in CI, sending the same summaries with no clicks | works |
| 3 | A correction becomes an exam case by PR, and we measure whether the number moved | next |

**By hand first, then never again.** Going through it once or twice as a customer shows what no script can: whether the app accepts the
plugin, and whether the assistant is pleasant to work with. After that, CI does the walking.

## Before real records
Access controls, a privacy review, clinical governance, versioned policies, an audit trail, and a named owner.
