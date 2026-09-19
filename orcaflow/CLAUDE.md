# <Project Name>

<One or two sentences: what this project is and who it serves.>

## Commands
- Install deps: `<command>`  # e.g. npm install / pip install -e . / uv sync / go mod download / bundle install
- Test: `<command>`
- Lint/format: `<command>`
- Run: `<command>`

## Operating mode: the user is AFK
- Never ask questions. Decide, record the assumption in the ticket or handoff, continue.
- Never stop with work undone. Blocked on one ticket: mark it `Status: blocked` with what was tried, move to the next.
- Done means: checks green (see Commands), ticket in `z/tickets/closed/`, handoff written, PR merged, main updated.

## Context discipline
- The primary session (Fable 5.1) plans, decides, and reads receipts. It does not read large files or grind edits.
- Delegate: `worker` (Sonnet 5) executes one ticket; `reviewer` (Opus 5) audits before ship;
  `scout` (Sonnet 5) answers read-only lookups. Definitions in `.claude/agents/`.
- Subagent prompts are self-contained: ticket path, files, acceptance, stop condition, and
  "return a receipt of at most 150 words; write anything longer to disk".
- Other CLIs (Codex, Grok, OpenCode) via `/delegate` (see `.claude/skills/delegate/`) for a second
  opinion or bulk cheap work.

## Work loop
1. Start: read the newest `z/handoffs/*.md` (not README.md), then `ls z/tickets/open/`.
2. No tickets: `/tickets <goal>` splits the goal into the smallest shippable tickets.
3. `/dowork` drains `open/` by tier (`user`, then `must`, then `nice`) then lowest number: one worker per ticket, verify, close.
4. Unattended from the canonical checkout on `main`: `/do_all` (one worktree per ticket).
5. `/handoff` after each milestone and before context grows heavy. Handoff first, compact second.
6. `/ship` opens the PR, merges, updates main, moves the Orca card.

## Files and naming
- Tickets: `z/tickets/open/NNN-YYYYMMDDHHMMSS-slug.md`; done means `git mv` to `z/tickets/closed/`.
- Handoffs: `z/handoffs/YYYYMMDDHHMMSS-slug.md`. Templates live in each folder's `README.md`.
- Timestamp: `date -u +%Y%m%d%H%M%S` (drop `-u` and set `TZ` for local time).
- Untracked file: plain `mv`. Tracked file: `git mv`. Stage by name; never `git add -A` or `git add .`.
- Ticket `Owner: primary` marks review/ship/handoff steps the primary runs itself.

## Git and Orca
- Work only in an Orca worktree on branch `<branch-prefix>/<slug>` (pick your own prefix, e.g.
  `alice/`). Never commit on main.
- New primary session: `orca worktree create --name <slug> --repo path:$(pwd) --base-branch main --no-parent --json`,
  then `orca terminal create --worktree name:<slug> --command claude --json`. Project settings pin
  Fable 5.1 (1M), effort xhigh, bypassPermissions; agents pin their own.
- Merge PRs with merge commits (`gh pr merge --merge`), then `git pull --ff-only` in the canonical checkout.
- CI setup is yours to define; a PR reporting no checks is not automatically a problem.
- Orca board status ids: `todo` (backlog), `in-progress` (doing), `in-review` (landing to main),
  `completed` (done). Custom boards add their own column ids (for example `status-5`) that show up
  in `orca worktree list --json`; if your board has any, map them here. Set with:
  `orca worktree set --worktree active --workspace-status <id>`.

## Style and safety
- Chat output style is a project choice; pick something terse and action-first if you want one.
- Files, commits, PRs, tickets, handoffs: normal prose. Commit trailer:
  `Co-Authored-By: <Model Name> <noreply@anthropic.com>` with the name of the model that made the
  commit (for example `Claude Fable 5.1`).
- Never commit secrets. Any skill that touches production must set `disable-model-invocation: true`
  and run only when a human asks.
