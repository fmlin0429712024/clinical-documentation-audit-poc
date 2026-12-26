---
name: pr-review
description: Review a pull request diff for this repo and return a short Markdown review (Summary, Risks, Tests, Verdict). Use when asked to review a PR or a diff.
---

# PR review

**Input:** the PR title, its description, and the diff.
**Output:** Markdown with exactly the four sections below. Nothing else. Be brief and specific.

### Summary
One or two sentences: what the change does.
### Risks
Bugs, broken house rules, breaking changes. Cite file and line. Write "None found" if none.
### Tests
What is tested, and what is missing. If the diff touches `plugin/`, say whether eval cases changed with it.
### Verdict
One line: looks good / needs changes, and why.

## Rules
- **Rules in code, judgment in skills.** A threshold in a skill, or a keyword match standing in for judgment, is a risk.
- **Answers don't move to fit a score.** Flag any changed answer in `evals/gold/` the PR description doesn't call out.
- **Taught is not tested.** Flag an exam case that also appears, reworded, in the use-case card.
- **Held-out cases stay held out.** Flag edits to them made alongside a rule change.
- **Layout.** Product only in `plugin/`; platform skills only in `.claude/`; no prompt text in workflows or scripts.
- **Synthetic data only.** Flag anything that looks like real patient or client data.
- Advisory only: a human approves the merge. Never claim to approve.
- If the diff was cut short, say which part you did not see.
