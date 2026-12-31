# Two kinds of evals

They share one standard and are easy to mix up. **The difference is whether anyone knows the answer.**

![Offline evals compare the AI with known answers before release. Online evals work without answers after release: today a nurse reads every result, later an evaluator AI picks what she reads](../images/two-evals.svg)

| | Offline evals | Online evals |
|---|---|---|
| **When** | Before release. It takes the place of QA | After release, for as long as it is used |
| **Cases** | The gold set: 42 cases, answers written in advance. In a real project, with experts; here, by Claude | New ones, every day. Nobody has the answers |
| **What the gold set is for** | The answer key | A reference: what did we decide in cases like this one? |
| **How it judges** | Compare with the answer | Look for signs that something is off |
| **What it tells us** | How often we are wrong | Where to look |
| **What it decides** | May this version ship? | What does the expert read, and what do we fix next? |
| **Same in both** | The eight items, the three marks, the card | The eight items, the three marks, the card |

**Why not have answers online too?** Because the expert would have to audit every log herself, and then there is no point in having the AI.

## The signs we can read without an answer
| Sign | It may mean |
|---|---|
| The nurse changes a mark | The strongest sign there is: for this one case, it is an answer |
| The two AIs disagree more often than last week | Something changed: the logs, the model, or the prompt |
| More cases go to the nurse | The card doesn't fit what is coming in |
| The same record is audited twice | The case was hard |

## Now and later

| | Now: human **in** the loop | Later: human **on** the loop |
|---|---|---|
| **The nurse reads** | Every result, and corrects it as she works | Only what looks doubtful, plus a random few of the rest |
| **Who picks** | Nobody has to | An evaluator AI, with the gold set as its reference |
| **State** | [Works](../5-operate/feedback.md) | Not built. The [PRD](../1-inception/prd.md) says what has to be true first |

**Why the random few?** An evaluator can only send her what it doubts. When every AI is confidently wrong together, nothing looks doubtful. Only a
person reading some of the "fine" ones will find that.

**The evaluator has to pass the offline exam first.** Otherwise we would be trusting one unproven AI to watch another.

## How they feed each other
Online finds the cases we never thought of. A person rules on them, and the accepted ones join the gold set. The next version has to pass a harder
offline exam. That is the flywheel. *This last link is next: no correction has joined the gold set yet.*
