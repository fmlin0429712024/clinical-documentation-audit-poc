# From a merge to production

**Part two. Works since 30 December 2026.** One merge, and everything up to the door of production happens by itself. At the door a person decides.

```mermaid
flowchart LR
  PR["1. Pull request"] --> CI["2. CI"] --> M["3. Merge<br/>(a person)"] --> D["4. Dev<br/>by itself"] --> S["5. Score<br/>code checks"] --> A["6. Approve<br/>(a person)"] --> P["7. Production<br/>same image"]
  E["Exam<br/>started by hand"] -.-> S
```

## Step by step

| | What happens | What it proves | If it fails |
|---|---|---|---|
| **1. Pull request** | One issue, one change. Code, prompts, card and exam cases are all files | Somebody can read what changes, and why | |
| **2. CI** | Tests with a pretend model. The image is built, started and opened | It runs, and no exam answer is inside the image | The PR shows a red cross |
| **The exam** | 42 cases, three runs, about 250 questions to Gemini. Started by hand, because it costs money. The result is a row on the [scoreboard](../../evals/scoreboard.md) | How well it judges | No score, no production |
| **3. Merge** | A person | Somebody agreed | |
| **4. Dev** | CI once more on `main`, then GitHub signs in to Google, builds the image, tags it with the commit and hands it to Cloud Run | It starts on Google Cloud | The old version keeps running |
| **5. Score** | [Code](../../scripts/may_go_live.py) reads the scoreboard: 15% missed at most, for the demo | This version number has a good enough score | The pipeline stops, dev stays as it is |
| **6. Approve** | The run waits. A person looks at the score and at dev, and presses Approve | Somebody took responsibility. GitHub keeps the name and the time | Nothing happens to production |
| **7. Production** | Cloud Run gets **the image dev is running**, not a new build | What was tried is what runs | The old version keeps running |

A merge that changes only docs or tests stops after CI: there is nothing to deploy.

## Three kinds of testing, not one

| Question | Who answers | Where |
|---|---|---|
| **Does it run?** | Tests and CI, on every change, for free | GitHub |
| **Does it judge well?** | The exam, for every new version | Started by hand, recorded in GitHub |
| **Is what runs really what we meant to ship?** | A person, after a deployment: see below | Google Cloud |

**After the first production deployment we looked at three things.** Do dev and production run the same commit? (Yes, `d2740a9`.) Is a stranger turned away? (Yes, 403.) Does it really audit? (Yes,
eight records with Gemini.) The commands:

```bash
gcloud run services describe cdi-audit-prod --region us-central1 | grep -i image
curl -s -o /dev/null -w '%{http_code}\n' https://cdi-audit-prod-xwbl4hgnja-uc.a.run.app
gcloud run services proxy cdi-audit-prod --region us-central1     # then Web Preview, port 8080
```

## How GitHub gets into Google without a key
A key is a file that works until somebody deletes it, for whoever finds it. We have none. For each run GitHub issues a pass that says "this is that repo, on its `main` branch". Google checks it, and
lends the run an identity for a short time. That identity can update one service and store images, nothing more. Dev and production each have their own. [What has to exist in Google Cloud](../../infra/README.md)

## Setting it up the first time
The order matters, and we learned some of it the hard way.
1. Describe dev in Terraform, merge, then apply it by hand. Read the plan line first: how many to add, change, destroy?
2. Merge the CD workflow. That merge is the first real test of the sign-in, because a pull request isn't allowed to try it.
3. Go round and round in dev.
4. Add production to Terraform, merge, apply.
5. **In GitHub, Settings, Environments: create `prod` and tick Required reviewers.** Without it the next step waits for nobody.
6. Merge the production job, wait at the door, approve.

## What isn't checked yet
- **The score belongs to a version number, not to the code.** Whoever changes a prompt or the harness and forgets to raise the version in `plugin.json` gets in on the old score. Today a person has to
  notice. Next: CI refuses a change to a prompt, the card or the harness without a new version.
- **The look after a deployment is by hand.** The three questions above should be asked by the pipeline.
- **Going back has not been rehearsed.** Every image is kept under its commit, so it should be the same command with an older tag.
