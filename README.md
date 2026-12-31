# In-center Hemodialysis Clinical Documentation Audit

*A portfolio reference implementation, informed by a real clinical documentation audit project I led. Rebuilt independently with fully synthetic data: every patient, note, rule and finding is fictional. It contains no employer or client data, code, or confidential information.*

**AI reads every dialysis log first. An expert nurse decides, and every time she corrects it, we learn how to make it better.**

## The business problem

A dialysis patient is treated three times a week, for about four hours each time, and every treatment leaves a log. A clinic with 100 patients
writes about 1,300 of them a month.

They are audited against the clinic's written procedures (SOPs). If a patient's blood pressure stayed low for hours, did anyone act? Was the physician called? **If it isn't written
down, nobody can show that it was done.** Patient safety, inspections and payment all depend on it.

Expert nurses do this by hand, so at any real size they can only check a sample. The rest is never looked at. Simple software could check them
all, but only for what fits a rule: a time, a number. It can't tell whether a nurse did enough. **What's missing is an expert's judgment on every
log,** and that is what AI could add, if it can be trusted to think like one.

![A treatment log goes to the AI, which audits it, and then to an audit nurse, who decides](docs/images/audit.svg)

*From the [fictional demo record](data/synthetic-record.json).* The nurse measured every 15 minutes, exactly as the rule asks, so a
checklist finds nothing wrong. But for four hours the log says little more than "monitoring", and nobody helped the patient. That is why it takes
both halves: code for what has one right answer, and judgment for the rest.

| | Before | With this |
|---|---|---|
| **What gets audited** | A sample | Every log |
| **What the expert reads** | Whatever is in the sample | Every result during a small pilot. Later, only the disputes and a random check |
| **How each log is judged** | Depends on who reads it, and when | The same eight questions, every time |
| **What a finding says** | Depends on who writes it | A quote and a reason, so it can be acted on or disputed |

**The hard part isn't building this. It is knowing whether to trust it, and making it better once it is in use.** That is what the rest of this page is
about.

### What there is to see here
**One method, for any work that AI does and an expert has to trust: agree on what is right, make the cases, check the cases.** This project is the model home. The rooms, and how far each one is:

| Room | What it shows | State |
|---|---|---|
| **Evals that feed themselves** | An [exam](#2-two-kinds-of-evals) before release, and a [loop](#b-the-online-eval-loop) after it: the expert's rulings become an issue, a fix and a new exam case | First lap done, with a scripted nurse. Next: spot checks |
| **Synthetic data** | Records and answers made on purpose: the hard ones, the rare ones, the borderline ones. Each tests one idea, and good and bad ones are in balance | Made, **not checked.** Claude wrote both the cases and the answers. The missing half is to compare them with a small set of real, de-identified records |
| **Governance** | Which version is running, who approved it, on what score, and why each finding was made | Every mark is logged with its reason and version. Production opens only with a score under the line **and** a person's approval |

**The same standard in two shapes.** A copilot, for an expert who wants to work with it and teach it as she goes. An autopilot, when there is far more work than experts.
Which one fits is a question about the client, not about the technology.

*Facing a problem like this in your organization? [Let's talk](mailto:fmlin429@gmail.com).*

## How we know it works, and keep it working

![The product loop, PRD, offline evals, release, online evals, with the engineering loop, issue, PR, CI, merge, inside it](docs/images/flywheel.svg)

**Blue is the product loop (PDLC). Dashed is the engineering loop (SDLC),** inside it. For an AI product the second is not enough: code that
passes every test can still judge badly. So quality is a number, earned before release and watched after it.

The four blue boxes are where the work is. Three of them are below. The fourth, [release](docs/4-deliver/release.md), is short: a person
publishes, CI builds the plugin and attaches it. That is our CD, with no server to deploy to.

## 1. A PRD that can be proved wrong

One story, then numbers. Each hypothesis has a line for going on and a line for stopping, **written before the result.**

| | Pass | Kill |
|---|---|---|
| **Can we trust it?** Missed: both AIs wrong together, so nobody was told | 5% or less | 20% or more |
| **Is it worth having?** Escalated: a nurse has to read the log | 20% or less | 50% or more |

They pull against each other: send everything to the nurse and nothing is missed, but then why have the AI? The PRD also says what has to be true
before each step of going live, from five nurses to the whole team. [Read the PRD](docs/1-inception/prd.md)

## 2. Two kinds of evals

Before release we know the answers, because they were written in advance. In a real project, experts write them with us. After release nobody has them. Same standard, different job:

| | Offline evals | Online evals |
|---|---|---|
| **When** | Before release, in place of QA | After release, every day |
| **Answers** | Known: the gold set | None. The gold set is only a reference |
| **Decides** | May this version ship? | Where should the expert look, and what do we fix? |

![Offline evals compare the AI with known answers before release. Online evals work without answers after release: today a nurse reads every result, later an evaluator AI picks what she reads](docs/images/two-evals.svg)

[The two kinds, side by side](docs/3-evaluate/two-evals.md)

### Offline: scoring a question two experts could argue about

"Pressure stayed low for four hours. Did the nurse do enough?" How do you score an AI on that?

1. **Split it.** One big question becomes eight small ones. Each gets `done`, `not_done` or `excused`, never a 1 to 10: nobody can say why a
   7 is not an 8.
2. **Ask twice.** One AI fills in the scorecard. A second one, in a fresh context, tries to prove it wrong.
3. **Let code compare.** Agreement settles it. A dispute on a critical item, or under 85% agreement, goes to a person.
4. **Check both against a gold set.** Two AIs can agree and both be wrong. 42 treatments have answers written in advance, each with a reason.
5. **Lock part of it.** We study the mistakes on 26, and see only the score on the other 16. That is how we know our first improvement was
   partly memorising: the studied pile went from 29% to 8% missed, the locked pile didn't move.

The design lines up with the Claude Certified Architect exam guide:

| In the guide | Here |
|---|---|
| Few-shot examples for the unclear cases (4.2) | Three taught examples, never used as exam cases |
| An independent reviewer catches more than self-review (4.6) | The second AI never sees the first one's reasoning |
| Explicit criteria for when a person is needed (5.2) | Two written rules, applied by code |
| Confidence calibrated on labelled cases, field by field (5.5) | Confidence is counted per item against the gold set, never asked for |

[How the scoring works](docs/3-evaluate/scorecard.md) · [Scoreboard](evals/scoreboard.md)

### Online: an expert corrects it while she works

Today the human is in the loop: she reads every result. Each correction is an answer we didn't have, so giving it has to cost her nothing. **No form, no button:**

| The audit nurse | What happens |
|---|---|
| "Audit this record" | A report, with a quote for every finding |
| "I think the physician call on 6 March counts as done." | "Noted. I didn't see one in the notes for that day, only on the 9th. If you mixed them up, I'll change it back." |
| "I'm Lisa. Wrap up the day." | One link. She presses **Create** |
| | GitHub adds a row to the [daily table](feedback/) and opens an issue per correction. No patient record is sent |

## 3. Rehearsing the flywheel

**First one person did this by hand. Then we made it scale.** Those lines became [scripts](evals/nurses.yaml), and five nurses now hold whole
conversations with the real product in CI. Lisa agrees with everything, Sherry never explains herself, Sharon forgives a broken rule, Maria mixes
up the days, Grace wants everything done twice.

They earned their place at once. A fix that had passed by hand failed in two of their five conversations, and pointed us to the real cause:
an instruction can be ignored, a structure can't. [The story of the first turn](docs/5-operate/first-turn.md) · [How feedback works](docs/5-operate/feedback.md)

**Next:** an accepted correction joins the gold set, and we see whether the score moves. **Later:** the human moves from *in* the loop to *on* the loop. An
evaluator AI checks every result, and she reads only the doubtful ones and a random few of the rest.

## Where it stands

| Question | Measured by | Now |
|---|---|---|
| Are the exact rules exact? | 13 cases, on every PR | 13 of 13 |
| **Can we trust the judgment?** Missed: both AIs wrong together | Exam, locked pile | about 12%, with Haiku and with Gemini. The line is 5%: go round again |
| **Is it worth having?** Escalated: sent to the nurse | Exam, locked pile, 1.4.0 | about 3%, line is 20% |
| Does it behave well with a person? | Five scripted nurses, 1.5.2 | 5, 5 and 4 of 5 in three runs |

[Scoreboard](evals/scoreboard.md) · [Decision log](docs/decisions.md)

One situation, simplified on purpose. Claude wrote the gold set and the nurses, so the numbers show that the method works, not clinical accuracy.

## Part two: from a plugin to the cloud

*In progress.* Part one is a copilot: a nurse starts each audit and reads the result. Part two is an autopilot: every record is audited, and she reads
only what the AIs could not settle. It runs on Google Cloud Run, with Gemini as the model and our own code as the harness.
Same rules, same scoring, same gold set, so it takes the same exam. Until it passes, it is a demo on fictional records.

### Two flows, and where they hand over

![Two flows that meet in two places. The pipeline on GitHub hands the image to the application on Google Cloud. The application hands back a record of every audit and ruling through BigQuery](docs/images/two-flows.svg)

**The application does the work. The pipeline learns from it.** They run in different places, at different times, and each hands the other one thing:

| | The image | BigQuery |
|---|---|---|
| **From, to** | GitHub to Google Cloud | Google Cloud to GitHub |
| **What it carries** | The next version | What happened: every audit, every ruling |
| **How often** | When a version ships | Written all day, read once a week |
| **What it must not carry** | The exam answers | The gold set. It holds history, not the standard |

**So the evals are in both.** In the application: a second AI checks the first, and the nurse rules on what they can't settle. That makes the evidence. In the pipeline: counting it, opening an issue, fixing,
taking the exam. That is the learning. The application never changes its own exam: a new case comes in by pull request, and a person merges it.

<details><summary>The same picture with every part in it</summary>

![GitHub holds the code, the gold set with its answers, the exam and the issues. Google Cloud holds the image, Cloud Run, and the log in BigQuery. A nurse rules on disputes, the owner merges and approves](docs/images/where-things-live.svg)

</details>

**A is the way from left to right, B the way back.**

### A. From a merge to production

```mermaid
flowchart LR
  PR["Pull request"] --> CI["CI<br/>does it run?"] --> M["Merge<br/>a person"] --> D["Dev<br/>by itself"] --> S["Score<br/>code checks"] --> A["Approve<br/>a person"] --> P["Production<br/>same image"]
```

- **It starts on GitHub, not on a laptop.** Every step takes a fresh copy, so nothing depends on what somebody has installed.
- **Three kinds of testing.** CI: does it run? The exam: does it judge well? A look after each deployment: is this really what we meant to ship?
- **A person decides twice, the rest is automatic:** the merge, and the approval for production, with the score on the table.
- **One image all the way.** CD builds it once and tags it with its commit. Production runs what dev was running, not a copy built later.
- **No key anywhere.** GitHub shows Google a pass that lasts minutes, and only `main` gets one.

[Each step, what it proves, and what isn't checked yet](docs/4-deliver/cloud.md) · [What exists in Google Cloud, in plain words](infra/README.md)

#### The harness on the cloud: a list that grows
The model only answers two questions about each treatment. Everything around it is the harness: plain Python in [`service/`](service/). One line per piece,
each with its proof.

| Piece | Why it is there | Proof |
|---|---|---|
| **Fixed order** | In part one the model decided the next step, and once it stopped halfway. Here code calls each step | [test](tests/test_service.py): every treatment gets a worker and a reviewer |
| **Answers held to a schema** | Free text can leave an item out or invent a mark. The model can only return the items and marks the card allows | [test](tests/test_service.py), and not one unreadable answer in the [exam](docs/part-two.md#notes-along-the-way) |
| **A second opinion** | An AI that checks its own work tends to agree with itself. The reviewer is a separate call, told to find mistakes | [exam](docs/part-two.md#notes-along-the-way): it caught the worker's one repeated mistake, three times out of three |
| **A way out to a person** | The two disagree on something that matters: the nurse gets the whole log, and both opinions | [test](tests/test_web.py) |
| **Retry, then stop** | A busy moment is retried, three tries in all. After that the audit stops: an outage must never look like an answer | [test](tests/test_gemini.py) with Google's own library |
| **A log of every step** | Who said what and why, on which model and version, what the nurse ruled and whose side she took. Without it there are no online evals and no governance | [test](tests/test_web.py) |
| **The same image everywhere** | What was tested is what runs. CI builds it, starts it, and checks that the exam answers are not inside | [CI](.github/workflows/ci.yml) |
| **Two doors to production** | Code that hasn't taken the exam can't go live: a [fingerprint](docs/4-deliver/cloud.md#how-a-score-is-tied-to-the-code) ties each score to its code. With a good score it still needs a person's yes | [test](tests/test_may_go_live.py), [CD](.github/workflows/cd.yml) |
| **As few rights as possible** | The service may ask Gemini and nothing else. GitHub may update this one service, from `main` only, without a key | [`infra/`](infra/README.md) |
| **One place that knows the model** | Changing it touches one file, and then the exam has to be taken again | [`gemini.py`](service/gemini.py), [scoreboard](evals/scoreboard.md) |

**Next, one at a time:** what each audit costs and how long it takes, a sign-in, and a spending limit. Later the same
audit runs on Google's own agent platform (formerly Vertex AI), and this table gets a column: what the platform does for us.

### B. The online eval loop
**Offline evals tell us whether a version may ship. This loop tells us what to fix next.** It starts where the exam ends: with cases nobody has written an answer for.

1. **Every record is audited.** The two AIs settle most treatments. What they can't settle goes to the nurse.
2. **She rules, with a mark and a sentence.** Code adds the rest: both AIs' marks and reasons, whose side she took, which version was running.
3. **Google keeps the record.** Each audit and each ruling is a line in the log, copied by itself into BigQuery: one row per event, one column per field.
4. **Once a week code looks for a pattern.** Three rulings on the same item, mostly to the same side, become one issue. One ruling alone never does.
5. **Whose side she took says where to look:** the first AI's prompt, the second one's list, or the card itself.
6. **The fix goes through A,** together with one of her cases for the gold set. The next version has a harder exam to pass.
7. **Then we look again: did the disputes stop?** Without this it isn't a loop, only a to-do list.

**The exam and daily work are kept apart on purpose.** If the program could see the answers, its score would be worth nothing.

| | Offline: the exam | Online: daily work |
|---|---|---|
| **Kept in** | GitHub: the [gold set](evals/gold/judgment.yaml) and the [scoreboard](evals/scoreboard.md) | BigQuery: audits and rulings |
| **Answers** | All 42, decided in advance | None, except where the nurse ruled |
| **Way across** | | A pull request that a person merges. There is no other |

**The first lap:** four rulings, all against the same habit of the first AI: it took "hypotension managed" as proof that something was done. They became [one issue](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/106),
then [one sentence in its prompt and two new exam cases](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/pull/107). The same seven treatments then went from **4 disputes to 0**, and all four are now marked the way she ruled.
*The records were vague on purpose and the nurse is a script, so this shows that the loop turns, not how often it will be needed.*

**What it can't see:** a mistake both AIs make. Nobody disputes it, so nobody is called. That is the 12% we still miss, and why a second loop comes next: the borderline cases and a random few go to the nurse as well.

[One ruling, followed all the way round](docs/5-operate/after-escalation.md#one-ruling-followed-all-the-way-round) · [The whole loop, and the same recipe for another problem](docs/5-operate/after-escalation.md)

[The plan and the notes, step by step](docs/part-two.md)

## Try it

Download the zip from [releases](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/releases) and upload it under Plugins in the Claude app. Then attach
[the fictional record](data/synthetic-record.json) and ask: "Audit this record". Or run it from a clone:

```bash
pip install pyyaml
python plugin/scripts/cdi_audit.py check data/synthetic-record.json   # rules only, no AI
claude --plugin-dir ./plugin                                          # then: "Audit data/synthetic-record.json"

# the same audit with no conversation (headless)
claude -p "Audit data/synthetic-record.json" --plugin-dir ./plugin --model haiku --allowedTools "Bash(python3 *cdi_audit.py*)"
```

## Where things live

| Path | What |
|---|---|
| [`plugin/`](plugin/) | The product: skills, worker and reviewer agents, rules and the use-case card as YAML |
| [`evals/`](evals/) | Exam cases, reference answers, scoreboard, the nurses' scripts |
| [`service/`](service/) | The same audit on the cloud: the harness, the nurse's page, the image |
| [`infra/`](infra/) | What has to exist in Google Cloud, in Terraform |
| [`feedback/`](feedback/) | What comes back from use: a daily table, and an issue per correction |
| [`.github/`](.github/) | When things run: CI, exam, scripted nurses, feedback, AI review, release |
| [`docs/`](docs/) | The product, step by step, one folder per step |
| [`docs/decisions.md`](docs/decisions.md) | What was measured and decided, and the pattern behind each design choice |

Part of a family: [supplemental-benefits-scorecard](https://github.com/fmlin0429712024/supplemental-benefits-scorecard) · [ma-bid-pricing-agent](https://github.com/fmlin0429712024/ma-bid-pricing-agent) · [ai-product-starter](https://github.com/fmlin0429712024/ai-product-starter)
