# How we release

*Part one, the plugin. For the cloud version see [from a merge to production](cloud.md).*

The product is a Claude Code plugin: a zip attached to a GitHub release. There is no server to run, and patient records stay
where they are.

1. Check the [scoreboard](../../evals/scoreboard.md) for the version in [`plugin.json`](../../plugin/.claude-plugin/plugin.json).
2. A human publishes a GitHub release with that version as its tag, for example `v1.4.0`.
3. CI runs every rule case, held-out ones included, then attaches the two files a customer needs: the plugin zip and
   `testing-synthetic-record.json`, which also shows the format a record has to have.
4. Say in the notes to ignore "Source code": GitHub adds it to every release, and it is this whole repo, not the plugin.

**Pre-release or release?** While a hypothesis is short of its pass line, it is a **pre-release**: fine to try, not to rely on.

**To use it**, pick one:
- **Claude app:** Plugins, upload the zip as it is, then attach a record and ask Claude to audit it.
- **Claude Code:** unzip, `pip install pyyaml`, then `claude --plugin-dir ./cdi-audit`.

**Before publishing,** add the label `run-nurses` to the last PR, and install the zip in the app as a customer would. Our own checks don't catch everything the app refuses.

**State:** v1.5.2, a pre-release, on 2026-12-26. Five scripted nurses passed twice before the merge, and it was installed and tried in the
app before publishing. v1.4.0 is why we do that: it passed every check of ours, and the app refused it.
