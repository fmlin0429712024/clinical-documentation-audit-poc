# Vision

**An audit assistant that earns its independence, one question at a time, by learning from the experts who correct it.**

Self-driving did not start by letting go of the wheel. A person drove, the system watched, and every correction became data.
Expert audit work can go the same way.

## The road

| Level | The AI | The expert audit nurse | Moves up when |
|---|---|---|---|
| 0. By hand | - | Reads everything | We have measured how long it takes and how often two experts agree |
| **1. Assist** | Audits first and gives its reasons | **Reads every audit and corrects it** | An item matches her rulings often enough, on enough real cases |
| 2. Share | Settles the items it has earned | Reads disputes, the items not yet earned, and a random sample | The sample keeps confirming it |
| 3. Mostly alone | Settles routine cases | Reads disputes and anything new | - |

- **One item at a time.** "Did anyone act?" may be ready long before "was the reason good enough?"
- **It can go back down.** If the sample starts to disagree, the item returns to the nurse.
- **Some things never move.** A person makes every clinical, coding, billing and payment decision.

**Where we are: ready to try level 1, nothing more.** The plugin can already route disputes the way level 2 would, but it
misses about 12% on our exam. It has not earned that yet.

## Why the feedback loop comes before the platform
A web app, a cloud deployment or a dashboard shows the AI's answers. None of them makes the answers better. Expert corrections do.
So the first thing to build after the audit itself is the way back: her correction, our exam, a better version.

## What this demo shows, and what it doesn't
It shows the whole road working once, in its simplest form. It does not try to reach a perfect score. One situation and
fictional records are enough to show how a system would get there.
