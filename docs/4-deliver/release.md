# How we release

The product is a Claude Code plugin: a zip attached to a GitHub release. There is no server to run, and patient records stay
where they are.

1. Check the [scoreboard](../../evals/scoreboard.md) for the version in [`plugin.json`](../../plugin/.claude-plugin/plugin.json).
2. A human publishes a GitHub release with that version as its tag, for example `v1.4.0`.
3. CI runs every rule case, held-out ones included, then builds the zip and attaches it.

**Pre-release or release?** While a hypothesis is short of its pass line, it is a **pre-release**: fine to try, not to rely on.

**To use it:** download and unzip, `pip install pyyaml`, then `claude --plugin-dir <folder>`.

**State:** [v1.4.0](https://github.com/fmlin0429712024/clinical-documentation-audit-poc/releases/tag/v1.4.0) went through it on 2026-12-25, as a pre-release because H1 is short of its pass line.
