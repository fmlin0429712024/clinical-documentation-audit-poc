# Testing a plugin in three steps

Each step tests one new thing, so when something breaks you know where to look.

| Step | What it tests | Pays with | When |
|---|---|---|---|
| 1. By hand, in a conversation | The logic: are the answers right? | Claude login | A new skill, or a big change |
| 2. Headless, one command | It runs with nobody there to answer or approve | Claude login | Before pushing a skill change |
| 3. CI | The same script on a clean machine, on the record | API key | A PR that changes `plugin/`, by label |

Once the plugin is stable, CI is the judge. Steps 1 and 2 stay useful for debugging a red run, and for trying a
change on your subscription before paying for CI.

## Setup, once
```bash
cd <repo>
git status                       # right branch, up to date
python3 -m pip install pyyaml
claude --version
```

## 1. By hand
```bash
claude --plugin-dir ./plugin
```
Then: `Audit data/synthetic-record.json`. Play the user. When it is done, `/export log1.txt`.

## 2. Headless
```bash
claude -p "Audit data/synthetic-record.json" --plugin-dir ./plugin --model haiku --allowedTools "Bash(python3 *cdi_audit.py*)" > log2.txt
python3 scripts/run_evals.py judge --record | tee log3.txt
```
The first line tests the whole audit. The second scores worker and reviewer on every case. Silence while they run is normal.

## 3. CI
| Label on the PR | Asks | Answer |
|---|---|---|
| `run-judgment-eval` | Does it judge well? | Scores on the forty exam treatments |
| `run-nurses` | Does it behave well with a person? | Five scripted conversations, start to finish |

The result arrives as a comment. Both need the `ANTHROPIC_API_KEY` secret and cost money, so neither starts by itself.
To try a nurse on your own login first: `python3 scripts/run_nurses.py --nurse Sherry | tee log4.txt`

## What we learned the hard way
- **Save every run to a numbered log.** `log1` by hand, `log2` headless, `log3` scores. An assistant can read the file;
  nothing gets lost in copy and paste. Git ignores them.
- **Permissions are the main headless trap.** Nobody is there to click "allow". List what it needs in `--allowedTools`.
- **Write the permission rule loosely enough.** A model writes a path with quotes, without, or relative. One rule with
  wildcards covers all three: `Bash(python3 *cdi_audit.py*)`.
- **Test from another folder.** Headless Claude may only read the folder it runs in. From the repo everything worked; from a
  nurse's own folder it could run the plugin's script but not read its card. `--add-dir <plugin>` lets it.
- **"Output only JSON" can end the conversation.** The worker used to be a skill, read in the middle of the main conversation. Haiku
  took the line at its word, answered with JSON and stopped: in 2 of 5 scripted audits. Telling it to go on (1.5.1) didn't cure it.
  Since 1.5.2 the worker has its own context: there, JSON is the answer it hands back, not the end of the audit.
- **One good run proves little.** The fix in 1.5.1 passed by hand, once. Five nurses showed the next hour that it hadn't worked.
- **Don't write relative to the current folder.** The assistant may change folder halfway, and the log ends up somewhere else.
- **Install it the way a customer would.** v1.4.0 passed every check here and was refused by the Claude app: a plugin
  uploaded there may not have a `bin/` folder. The command-line validator does not say so.
- **Don't reach for `--dangerously-skip-permissions`** on your own machine. The allow list also documents what the plugin needs.
- **No temporary files.** Pass plain arguments; a headless run may not be allowed to write.
- **If a tool is refused, the skill must stop**, not work the answer out by itself.
- **Test on the cheap model.** Haiku exposed a gap in the reviewer's checklist that Opus hid.
- **One case is not a score.** Answers vary. Use many cases, or several runs of a few.
- **Hide the answers.** Each scored call runs in an empty folder with no tools.
- **An outage is not a wrong answer.** A failed call stops the run.
- **Fix the reviewer's list first**, the worker's skill only when a mistake keeps coming back.
