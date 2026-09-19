# Use Claude Code

## How Claude remembers your project
FILE: CLAUDE_md_-_Docs_-_20260916.md
URL: https://code.claude.com/docs/en/memory

### When to add to CLAUDE.md
Treat CLAUDE.md as the place you write down what you’d otherwise re-explain.

Add to it when:
- Claude makes the same mistake a second time
- A code review catches something Claude should have known about this codebase
- You type the same correction or clarification into chat that you typed last session
- A new teammate would need the same context to be productive

Keep it to facts Claude should hold in every session: 
- build commands, 
- conventions, 
- project layout, 
- “always do X” rules.

If an entry is a multi-step procedure or only matters for one part of the codebase, move it to a skill or a path-scoped rule instead.

## Files in this folder

| File | What it is |
|---|---|
| [`claude.md`](claude.md) | Generic AI coding-agent guidelines (the older, standalone contract). |
| [`CLAUDE_md_-_Docs_-_20260916.md`](CLAUDE_md_-_Docs_-_20260916.md) | Snapshot of Anthropic's CLAUDE.md docs (see URL above). |
| [`make_claude_md_-_20260916.md`](make_claude_md_-_20260916.md) | Prompt used to generate a short AFK-oriented CLAUDE.md. |
| [`claude-20260916-001.md`](claude-20260916-001.md) | Example filled CLAUDE.md for a Python / uv project. |
| [`settings.json_001`](settings.json_001), [`settings.json_002`](settings.json_002) | Example Claude Code permission sets. |
| [`zshrc_001`](zshrc_001) | Example shell aliases for the Claude CLI. |

The current AFK workflow's CLAUDE.md template (the one `/tickets` / `/dowork` / `/do_all` expect) is [`../orcaflow/CLAUDE.md`](../orcaflow/CLAUDE.md).
