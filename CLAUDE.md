# clinical-documentation-audit-poc

Portfolio showcase: a governed audit of hemodialysis notes, shipped as a Claude Code plugin.
**Everything is fictional. The repo is public.** Not a clinical system.

## The idea
- **One right answer -> code.** `plugin/scripts/cdi_audit.py` + `plugin/rules/deterministic.yaml`. No LLM.
- **No right answer -> judgment.** Worker (`judge-documentation`) -> independent reviewer (`audit-reviewer`) -> code fills in
  the scorecard -> pass, finding, or (when the two disagree) the audit nurse reads the whole log. One situation for now: low blood pressure,
  `plugin/rules/use-cases/hypotension.yaml`. How scoring works: `docs/3-evaluate/scorecard.md`.

## House rules (same as the sibling repos)
- **One issue = one PR.** A human merges and releases. AI never does, and never pushes to `main`.
- **Small and textbook.** Every manual trigger is in `docs/2-build/how-we-build.md`.
- **Start from the PRD** (`docs/1-inception/prd.md`): each hypothesis has a pass line and a kill line.
- **Show the road, not a perfect score.** The vision is `docs/1-inception/vision.md`. One situation, kept simple.
- **Docs follow the product loop.** Five numbered folders in `docs/`, one per step. A new page goes into its step, or it isn't needed.
- **Measure, then decide.** Compare versions over at least 3 runs. A change in `plugin/` comes with its eval cases. A dropped score is a failing test.
- **Workflows decide when, skills decide how.** No prompt text in workflows or scripts.
- **Name the pattern** behind a design choice, in `docs/decisions.md`.
- **The method is the point, not the clinical detail.** Settle domain questions with common sense, write the reason
  in the case, and move on. Never lean on a client's real rules or judgment.

## Guardrails
- Synthetic data only. Never add real patient, provider or client data.
- Never name a real employer or client. The README opens with the same italic disclaimer as the sibling repos.
- AI drafts documentation findings. It never makes a clinical, coding, coverage, billing or payment decision.
- Every claim quotes the log. Silence is `not_done`, never an assumption. Never ask a model how sure it is.
- Never change an answer in `evals/gold/` to make a score go up. Call out any change in the PR.

## Where things live
- `plugin/` = the product, shipped exactly as is
- `.claude/` = platform skills for working on this repo. Never shipped
- `.github/` = when things run
- `evals/` = cases, reference answers, baseline. Never shipped

## Testing
Three steps: by hand, headless, CI. Follow `docs/3-evaluate/testing.md`, and add to its last section when a run teaches something new.

## Commands
`pip install pytest pyyaml ruff`
- `ruff check . && python -m pytest -q`
- `python scripts/run_evals.py rules --gate`
- `python3 scripts/run_evals.py judge` (layer 2 on your Claude login)
- `python plugin/scripts/cdi_audit.py check data/synthetic-record.json`
- `python scripts/build_plugin.py`
- `claude --plugin-dir ./plugin`, then "Audit data/synthetic-record.json"
