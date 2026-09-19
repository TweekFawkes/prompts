# orcaflow

A Claude Code + Orca workflow for AFK autonomous work. One primary session plans and never
grinds; short-lived subagents do the reading and editing; every step leaves a paper trail on
disk so a fresh session (or a human) can pick up cold.

- **Fable 5.1** runs the primary session: plans, decides, reads receipts, never opens large files.
- **Sonnet 5** runs as `worker`, one ticket per invocation, in its own context window.
- **Opus 5** runs as `reviewer`, read-only, before anything ships.
- Work is tracked as tickets in `z/tickets/` and progress notes in `z/handoffs/`.

Orca (https://www.onorca.dev/) supplies the worktrees and terminals this loop runs in; Claude
Code (https://code.claude.com/docs) supplies the agents, skills, and settings.

## The loop

```
goal
  |
  v
/tickets  ---------------------------->  z/tickets/open/*.md
  |                                       Priority: user | must | nice
  v
/dowork                          or     /do_all  (canonical checkout, unattended)
  +----------------------------------------+
  | user, then must, then nice; then NNN   |
  | worker (one ticket) -> verify -> close |
  +----------------------------------------+
  |
  v
reviewer (read-only, GO or NO-GO)
  |
  v
/ship  -> PR opened -> merged -> main updated -> Orca card moved
  |
  v
handoff written (z/handoffs/*.md)
```

## Folder tree

Layout after `install.sh` runs in your repo (this folder also carries `README.md`, `install.sh`, and `LICENSE`):

```
CLAUDE.md                 # the project contract every agent reads first
.claude/
  settings.json           # model, effort, permission mode for the primary session
  agents/
    worker.md             # executes one ticket end to end
    reviewer.md           # read-only review before /ship
    scout.md              # read-only lookups
  rules/
    python.md             # example path-scoped rule file; adapt or replace
  skills/                 # slash commands: /tickets /dowork /do_all /handoff /ship /delegate
z/
  tickets/
    README.md             # ticket format and lifecycle
    open/                 # not-yet-done tickets, NNN prefix order
    closed/               # done tickets, moved here with git mv
  handoffs/
    README.md             # handoff format
    *.md                  # one file per milestone, newest read first
AGENTS.md -> CLAUDE.md    # symlink so non-Claude CLIs read the same contract
```

## Prerequisites

- Claude Code CLI 2.1 or newer, with a Claude subscription or API access to the models you pick
  (Fable 5.1 needs Fable access; swap to `claude-opus-5` or `claude-sonnet-5` in
  `.claude/settings.json` otherwise).
- The Orca desktop app plus its `orca` CLI on PATH, and a paired repo.
- `git` and the GitHub CLI `gh`, with `gh auth login` already done.
- Optional: Codex, Grok, or OpenCode CLIs, only needed for `/delegate`.
- Optional: the chat-style plugins caveman and i-have-adhd — not required by any file here.

## Install

Script:

```sh
./install.sh /path/to/your-repo
```

It refuses to overwrite files that already exist in the target (prints "skipped, exists" and
moves on), copies `CLAUDE.md`, `.claude/settings.json`, `.claude/agents/`, `.claude/rules/`,
`.claude/skills/`, `z/tickets/`, `z/handoffs/`, and creates the `AGENTS.md -> CLAUDE.md` symlink
if the target doesn't have one. The symlink matters if you also drive the repo with Codex, Grok,
or OpenCode: those CLIs read `AGENTS.md` by convention, and the symlink keeps them on the same
contract as Claude Code instead of drifting from a second copy.

Manual: copy the same paths by hand, then `ln -s CLAUDE.md AGENTS.md` in the target repo root.

Either way, edit `CLAUDE.md` before first use — see Customize below.

## Quick start

1. From your repo root, create a worktree and terminal: `orca worktree create --name <slug> --repo path:$(pwd) --base-branch main --no-parent --json`, then `orca terminal create --worktree name:<slug> --command claude --json`.
2. In that session: `/goal <what you want built>` to think it through, or skip straight to step 3.
   `/goal` is a built-in Claude Code command that keeps the session working until the condition
   is met; on older versions just state the goal in the first message.
3. `/tickets <goal>` to split the goal into ordered tickets in `z/tickets/open/`.
4. `/dowork` to drain them: one `worker` subagent per ticket, verified and closed before the next.
   From the canonical checkout on `main`, `/do_all` does the same unattended (one worktree per ticket).
5. `reviewer` runs before `/ship`; `/ship` opens the PR, merges it, and moves the Orca card.

## Conventions

- Ticket filenames: `NNN-YYYYMMDDHHMMSS-slug.md`, `NNN` sets run order, slug is verb-led kebab-case.
- `Owner: primary` on a ticket means the primary session runs that step itself, not a worker.
- Handoffs carry a `Review:` line: the last reviewer verdict and the sha it applies to.
- No commits after a PR merges into that branch; open a new ticket and branch instead.
- Never `git add -A` or `git add .` — stage files by name so nothing untracked rides along.

## Models and CLIs

| CLI | Models |
|---|---|
| Claude Code | Fable 5.1 (plan), Opus 5 (review), Sonnet 5 (work), Haiku 4.5 (cheap/fast) |
| Codex CLI | GPT-6 Astra, GPT-5.6 Sol / Terra / Luna |
| Grok CLI | Grok 4.6 |
| OpenCode | any self-hosted vLLM model |

`.claude/skills/delegate/` shells out to whichever of these fits the task — a second opinion, or
bulk work that doesn't need Fable's context.

## Customize

Before using this in a real repo, change:

- The product description and Commands block in `CLAUDE.md` (install/test/lint/run for your stack).
- The branch prefix (`<branch-prefix>/<slug>`) — pick something like `alice/` and use it consistently.
- Orca status ids in `CLAUDE.md` if your board has custom columns beyond the four defaults
  (`todo`, `in-progress`, `in-review`, `completed`); a custom id looks like `status-5` in
  `orca worktree list --json`.
- `.claude/rules/*.md` — replace the Python example with rules for your actual language and paths.
- Model: `.claude/settings.json` pins `claude-fable-5-1[1m]`; change `model` (and the model names in `CLAUDE.md`) to any Claude model
  id you have access to.
- `.claude/skills/dowork/SKILL.md` has no repo-specific values; `<branch-prefix>` appears in
  CLAUDE.md. `/do_all` also has `PREFIX=agent` in its prelude — set it to the same prefix.
- Add `z_loops/` to the target repo's `.gitignore`. `/do_all` writes run state there.

## Safety

- `.claude/settings.json` sets `permissions.defaultMode` to `bypassPermissions`, so the primary
  session runs tools without per-call prompts. That's a deliberate tradeoff for unattended runs;
  set it to `default` (or another mode Claude Code supports) if you want prompts back, and pin
  tighter modes on individual agents the same way `reviewer.md` and `scout.md` disallow `Edit`/`Write`.
- `/ship` should scan for secrets before it opens a PR — keep that check when you adapt the skill.
- Any skill that touches production must set `disable-model-invocation: true` in its frontmatter
  and run only when a human invokes it directly, never automatically.

## Credits

- Claude Code: https://code.claude.com/docs
- Orca: https://www.onorca.dev/
- caveman: https://github.com/JuliusBrussee/caveman (optional chat-style plugin)
- i-have-adhd: https://github.com/ayghri/i-have-adhd (optional chat-style plugin)

License: Unlicense, see LICENSE in this folder.
