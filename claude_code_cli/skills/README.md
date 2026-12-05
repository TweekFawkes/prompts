# claude_code_cli skills

Skills that go with [`../CLAUDE_md_-_v0_0_1.md`](../CLAUDE_md_-_v0_0_1.md). That CLAUDE.md keeps the always-on rules; these hold the procedures, which load only when a task needs them.

| Skill | What it does |
|---|---|
| [`web-browsing/`](web-browsing/) | Routes any web read or browser task to the cheapest, stealthiest tool, with fallbacks and guards. The per-tool details, installs and measurements are in [`reference.md`](web-browsing/reference.md). |
| [`tickets-and-handoffs/`](tickets-and-handoffs/) | Plans multi-step work as `z/tickets/`, writes `z/handoffs/` notes, and resumes from the newest one. Standalone and cross-platform; named so it doesn't collide with the Orca-based [`../../skills/v2/`](../../skills/v2/) `handoff` and `tickets` skills. |

## Install
- **For you, in every project:** copy each folder to `~/.claude/skills/`.
- **For one project:** copy each folder to `<repo>/.claude/skills/`.
