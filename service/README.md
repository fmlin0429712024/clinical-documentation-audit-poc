# The service (part two)

The same audit as the plugin, run by our own code with Gemini. Step 1: one command on a laptop. Synthetic records only.

```bash
python3 -m venv .venv && .venv/bin/pip install -r service/requirements.txt
gcloud auth application-default login          # once: signs you in, no API key
export GOOGLE_CLOUD_PROJECT=your-project-id    # the Vertex AI / Agent Platform API must be on
.venv/bin/python service/audit.py data/synthetic-record.json
```

To give Gemini the same exam as Haiku (240 calls with three runs):

```bash
.venv/bin/python scripts/run_evals.py judge --via gemini --runs 3 --record
```

| File | What |
|---|---|
| `audit.py` | The harness: rules, worker, reviewer, score, report, in that order |
| `gemini.py` | The only file that knows which model is asked |

Rules, card, prompts and scoring are read from [`plugin/`](../plugin/), so there is one standard for both.

**What the harness takes care of**, so that the model can't get it wrong:
- **Order.** Every step runs, every time.
- **Form.** The answer has to fit a schema: every item, and only the marks the card allows.
- **Slips.** An unreadable answer is asked for once more. A judgment never is.
- **Outages.** Three tries, then the audit stops. An outage is never scored as an answer.
- **Report.** Written by code from the scored sheets.
