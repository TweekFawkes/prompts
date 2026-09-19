# prompts

A curated, personal library of reusable material for **AI coding agents** —
agent guidelines, ready-to-adapt context blocks, per-technology stack notes,
vendor prompting guides, Claude Code skills, and a few utility scripts.

It's documentation-first: most of it is Markdown you copy into a project (or into
an agent's context) and adapt. Files use `snake_case` names and, where useful,
lightweight XML-tagged context blocks.

## What's here

| Directory | Contents |
|---|---|
| [`claude_md/`](claude_md/) | A flagship "AI Coding Agent Guidelines" doc (`claude.md`) plus Claude Code config templates (`settings.json_*` permission sets, `zshrc_*` aliases). See [`claude_md/index.md`](claude_md/index.md). |
| [`skills/`](skills/) | Claude Code skills in two generations: [`v1/`](skills/v1/) (ticket + git-worktree helpers) and [`v2/`](skills/v2/) (current AFK / Orca workflow). See [`skills/README.md`](skills/README.md). |
| [`orcaflow/`](orcaflow/) | Drop-in kit for the v2 workflow: CLAUDE.md, agents, settings, ticket/handoff templates, and `install.sh`. |
| [`prompt_engineering_best_practices/`](prompt_engineering_best_practices/) | Vendor prompting guides for specific model releases (Anthropic Claude, OpenAI GPT). Older snapshots in [`z_old/`](prompt_engineering_best_practices/z_old/). |
| [`techstack/`](techstack/) | One note per technology — FastAPI, Vue, SQLite, Cloudflare (D1/R2), Fly.io, `uv`, and more. |
| [`context/`](context/) | Reusable, XML-tagged context snippets (file locations, URLs) — values redacted, meant as fill-in templates. |
| [`mcp_servers/`](mcp_servers/) | How-tos for running MCP servers (Perplexity, Playwright via Docker). |
| [`models/`](models/) | Model/provider notes (e.g. OpenRouter). |
| [`deployment/`](deployment/) | Deployment notes. |
| [`testing/`](testing/) | Testing and pentest workflow notes, test-case management. |
| [`webapps/`](webapps/) | Web app guides (e.g. a CORS audit). |
| [`examples/`](examples/) | Worked examples (e.g. a full-stack web app brief). |
| [`scripts/`](scripts/) | Small utilities: remote-debug Chrome launchers (`browser/`) and `ip_to_fqdn/`, a `uv` Python CLI (`ptrlookup`, `tlsinspect`). |

## Using it

Nothing to install for the docs — open a file and copy what you need. A few
pointers:

- **Agent guidelines:** drop `claude_md/claude.md` into a project as `CLAUDE.md`
  (or `AGENTS.md`) and trim it to fit. For the current AFK workflow, use
  [`orcaflow/CLAUDE.md`](orcaflow/CLAUDE.md) instead (or run `orcaflow/install.sh`).
- **Skills:** v2 is the current workflow (`./orcaflow/install.sh /path/to/your-repo`).
  v1 skills copy into `~/.claude/skills/` one at a time. Details in
  [`skills/README.md`](skills/README.md).
- **Context templates:** the `context/` files use `_REDACTED_` placeholders;
  fill in your own paths and URLs.
- **`ip_to_fqdn` CLI:** a real `uv` package — see `scripts/ip_to_fqdn/`.

## License

Released into the public domain under [The Unlicense](LICENSE). Use it however
you like.
