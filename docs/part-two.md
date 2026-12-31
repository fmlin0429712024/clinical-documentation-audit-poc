# Part two: from a plugin to the cloud

**A plan and a notebook. In progress, started 30 December 2026.** Part one, everything else in this repo, is done and stays as it is.

## Why
**Part one is a copilot. Part two is an autopilot.** The problem is too few audit nurses: today they read only a small sample. A copilot helps a nurse
audit a record, but she still has to be there for each one. To cover every record, the audit has to run by itself and call her only when it needs her.

A service in the company's own cloud can do that, and it keeps every audit and every correction on record. With the plugin we only see what a nurse
chooses to send. That record is what makes online evals real, and it is part of governance: anyone can check later what was decided, and why.

It also joins two of my projects: the [scorecard](https://github.com/fmlin0429712024/supplemental-benefits-scorecard) has the pipeline to
Google Cloud and no AI in the product. This one has the AI and no cloud.

![The product loop with a cloud deployment: PRD, issue, a clean workspace, PR, CI, merge, offline evals, deploy to Cloud Run, online evals](images/flywheel-cloud.svg)

## What changes, and what doesn't

| | Part one | Part two |
|---|---|---|
| **Who starts it** | A nurse, one record at a time | Records come in and are audited, all of them |
| **What the nurse reads** | Every result | What the two AIs could not settle. Later, a random few of the rest too |
| **Model** | Claude Haiku | Gemini, a Flash model. The evals decide which one |
| **Harness:** who calls whom, in what order | Claude, following a skill | Our own Python code |
| **Delivered as** | A zip, uploaded by hand | A container on Cloud Run |
| **Corrections arrive** | Once a day, by a click | At once, in the log |
| **Rules, card, scoring, gold set** | - | **The same files.** One standard, two products |

The plugin stays as a second way to use it.

## What runs
![Inside one container: rules in code, a worker and a reviewer that ask Gemini, a score in code, a log and a report](images/harness.svg)

In part one Claude was the harness: it read the skill and decided the next step, and once it stopped halfway. Here the order is fixed in code, and the
model is asked two questions per treatment and nothing else. The report is written by code too, so its numbers can't be misremembered.

## The steps

| | Step | Done when | State |
|---|---|---|---|
| 0 | Plan | This page | done |
| 1 | **One command.** The harness asks Gemini about the demo record | The report says the same as in part one | done, 30 December |
| 2 | **Offline evals.** Gemini takes the same exam, three runs | A score next to Haiku's on the [scoreboard](../evals/scoreboard.md), and a decision: go on or not | done, 30 December: go on, as a pre-release |
| 3 | **In a container.** Drop in a batch of records. A small web page shows the nurse her queue, and she can correct it | The real image runs with Gemini and one record reaches the nurse | done, 30 December, in Google Cloud Shell |
| 4 | **CI.** Tests, and the image is built on every PR | Green, without touching the cloud | done, 30 December |
| 5 | **CD.** A merge goes to dev on Cloud Run by itself | The page runs on Cloud Run, and only the owner can open it | [dev](../infra/README.md) and [CD](../.github/workflows/cd.yml) work: first deploy on 30 December |
| 5c | **Production.** The same image, behind a score and an approval | A person approves, and production runs what dev tested | works: first approval on 30 December |
| 6 | **Online evals, first loop.** The nurse's rulings on disputes [make the next version better](5-operate/after-escalation.md) | Rulings become an issue without anyone sending them, the fix passes the exam, and the disputes stop | first lap done, 30 December, with a scripted nurse |
| 7 | **Google's own agent platform** (until April 2026 called Vertex AI). The same audit again, run by the platform | We can say what it does for us, and what we give up | |

One step, one issue, one PR. **We run it by hand first, on purpose:** after that everything is automatic, and there is little left to see.

## Decisions so far
- **It starts on GitHub, not on a laptop.** Every step takes a fresh copy from GitHub: the workspace where we try things, CI, the image. We wrote and ran steps
  1 to 3 on clean machines in the cloud. A laptop still works for trying things, but nothing depends on what happens to be installed there, and nothing is ever
  released from it.
- **Simple first.** The first version has one rule: the two AIs disagree on something that matters, and it goes to the nurse. Everything else goes through.
- **The random few come later, and before any real use.** Once nobody reads the passes, a problem both AIs missed stays unseen. Part one still misses about
  12%, and the pass line is 5%. On fictional records that is fine. With real ones, autopilot would have to be earned.
- **From hello world to something that looks like production, one step at a time.**
- **Changing the model is a new version.** Part one's scores are Haiku's. Gemini starts from zero. Until it is under the pass line, whatever we deploy is a pre-release:
  fictional records only, as in [part one](4-deliver/release.md).
- **The comparison isn't quite fair.** Our prompts were improved by studying Haiku's mistakes. A lower first score for Gemini may be the prompt, not the model.
- **Build it ourselves first, then use the platform.** Otherwise we wouldn't know what the platform does for us.
- **No keys.** GitHub and Cloud Run sign in to Google with short-lived identities, as in the scorecard project.
- **Never open to everyone.** Each audit costs model calls, so the page needs a sign-in, a limit on instances and a budget alert.

- **Dev and production, in one project.** The same set twice, each with its own identities. We go round and round in dev. Production
  takes the same image, if the score allows it and a person approves. What is in a set: [`infra/`](../infra/README.md).

- **Two lines, not one.** With real records, a version may miss 5% at most, and none is there yet. The demo in production holds fictional records only, so its line is 15%. The
  [gate](../scripts/may_go_live.py) reads the scoreboard: a version number without a score doesn't go live. It can't tell yet whether the code changed
  under the same number, see [what isn't checked yet](4-deliver/cloud.md#what-isnt-checked-yet).

## Still open
- **How many of the passes should she still read?** 5% is a first guess. Too few and we learn too late, too many and we are back to a copilot.
- **Which records may go in?** Fictional ones only. For real ones, the service would run inside the company's own cloud, with everything in
  [before real records](5-operate/feedback.md#before-real-records).

## Notes along the way
*One line per thing learned, newest first.*

- **30 December:** production is live, for the demo. The pipeline stopped at the door, a person read the score and approved, and a minute later production ran the image dev
  was running, down to the same commit number. The score it was let in with, 12% missed, is good enough for fictional records and not for real ones, and the run says both.
- **30 December:** the approval has to be switched on in GitHub's settings **before** the first merge. A job that names an environment without a reviewer doesn't wait for anybody.
- **30 December:** the loop closed. The same seven treatments on dev: 4 disputes before the fix, 0 after. All four are now marked the way the nurse ruled, the other three
  are unchanged. An easy test, with the same records again. New ones would be the harder one.
- **30 December:** the first pattern became an [issue](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/issues/106) by itself: four rulings, all siding with the second AI. The
  fix is one sentence, and it doesn't quote the four cases: that would be learning the answers by heart. The exam shows the mistake is gone. Whether the disputes on dev stop
  too, the next loop will show.
- **30 December:** an old check refused the new exam case: as many good cases as bad ones. So the case got a counterpart, short but clear, which also keeps the worker from
  becoming too strict.
- **30 December:** the first loop was green and wrong. The nurse ruled four times, the count saw two: it started before the log had reached the table. It now waits
  until all of them are there, and fails if they aren't. A green check only says that nothing crashed.
- **30 December:** the first merge deployed itself. CI, a sign-in without a key, the image, Cloud Run, and four records audited there with Gemini. The image
  carries the number of the commit, so we can always tell which code is running.
- **30 December:** dev exists in Google Cloud: 16 things created, none changed, none deleted. It still shows a placeholder until the first deploy.
- **30 December:** the container audits four records in about a minute and calls the nurse for one of them: "Standing orders followed" says that something
  was done, but not what. We wrote that record to be vague, so it shows the queue at work, not how often it fills.
- **30 December:** Gemini took the exam, three runs. Missed: none of 72 on the practice pile, 5 of 48 (10%) on the locked one. Haiku was at about 12% on the
  locked pile. That is no real difference with this few cases, but it got there with prompts written for Haiku. Neither is under 5%. Not one
  answer was unreadable: the schema works.
- **30 December:** its one repeated mistake: the worker takes "managed per protocol" as proof that something was done. The reviewer caught it all three times,
  so it went to the nurse. That is what the second AI is for.
- **30 December:** first real run, Gemini 3.8 Flash in Google Cloud Shell. One pass, one finding, one pass, and the two AIs agreed on all 24 marks. One easy
  record proves the wiring, not the judgment. That is what step 2 is for.
- **30 December:** the plugin's conversation doesn't have to be copied to a web page. It belongs to the copilot. An autopilot needs a queue.
- **30 December:** two ways lead to Gemini, and they are billed differently: a key from Google AI Studio, or a Google Cloud project. We take the second:
  no key to keep, and it is the one that cloud credit applies to.
