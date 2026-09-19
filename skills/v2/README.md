# Claude Code Skills (v2)

The current AFK workflow. A thin primary session plans and reads receipts; short-lived
subagents do the reading and editing; every step leaves a paper trail on disk.

Tickets live in `z/tickets/`. `/dowork` commits each closed ticket on the feature branch.
`/ship` opens the PR, merges it, and fast-forwards the canonical checkout. `/do_all`
drains the whole queue unattended, one Orca worktree per ticket.

These skills expect the rest of the [orcaflow](../../orcaflow/) kit: `CLAUDE.md`, the
`worker` / `reviewer` / `scout` agents, `.claude/settings.json`, and the `z/tickets` +
`z/handoffs` templates. Prefer `./orcaflow/install.sh /path/to/your-repo` over copying
skills one at a time.

## The loop

```
/tickets <goal>     →  z/tickets/open/NNN-YYYYMMDDHHMMSS-slug.md
                         Priority: user | must | nice
        |
        v
/dowork             →  one worker per ticket, verify, commit, close
        |              file must/nice follow-ups, handoff
        v
reviewer (Opus)     →  GO or NO-GO against origin/main
        |
        v
/ship               →  PR → merge commit → canonical main fast-forward
```

Unattended, from the canonical checkout on `main`:

```
/do_all             →  for each pickable ticket:
                         cut worktree → child /dowork --one → /ship → sync main
```

## The skills

| Skill | What it does |
|---|---|
| [`tickets`](tickets/) | Split a goal into ordered, smallest-shippable tickets in `z/tickets/open/`. Also `--reorder` and `--add <brief> [--priority user\|must\|nice]`. |
| [`dowork`](dowork/) | Drain `open/` by tier (`user`, then `must`, then `nice`) then lowest `NNN`. One `worker` subagent per ticket. Commits the close. Files tagged follow-ups. Then `/ship` unless `--one` / `--until` leaves work. |
| [`do_all`](do_all/) | Unattended drain from the canonical checkout: one fresh Orca worktree + child Claude session per ticket. Uses [`scripts/queue.py`](do_all/scripts/queue.py) and [`scripts/wait_child.sh`](do_all/scripts/wait_child.sh). |
| [`ship`](ship/) | Secret-scan, verify, push, open PR, merge with a merge commit, fast-forward the canonical checkout, move the Orca card. `--pr-only` stops after the PR is open. |
| [`handoff`](handoff/) | Write `z/handoffs/YYYYMMDDHHMMSS-slug.md` from real repo state; `resume` continues the newest one's Next list. |
| [`delegate`](delegate/) | Hand a bounded task to another agent, model, or CLI (`claude`, `codex`, `grok`, `opencode`). Per-model prompting notes in [`delegate/models.md`](delegate/models.md). |

## What v2 does not include

- **No `/deploy`.** A production deploy skill is project-specific (hosts, secrets, SSH).
  Write your own in the target repo, set `disable-model-invocation: true` in its
  frontmatter, and run it only when a human asks.
- **No v1 git helpers.** Orca creates and retires worktrees. If you need a
  plain-git worktree helper, use [`../v1/gitready`](../v1/gitready/) and
  [`../v1/gitclean`](../v1/gitclean/).

## Queue rules

Pick order is **tier then number**:

1. `user` — the human wrote it. Always first. A missing `Priority:` line counts as `user`.
2. `must` — a follow-up the shipped work is wrong or unverifiable without.
3. `nice` — cleanup, NIT, improvement. Last.

`/dowork` files at most two follow-ups per ticket, tagged `must` or `nice`, never `user`.
A child `/do_all` worktree that files a ticket claiming `user` is demoted to `must`
before it can be picked.

Print the effective order with:

```bash
python3 .claude/skills/do_all/scripts/queue.py list
```

## Installing

Whole workflow (recommended):

```bash
./orcaflow/install.sh /path/to/your-repo
```

Skills only (you still need agents + `z/` + `CLAUDE.md`):

```bash
cp -R skills/v2/* /path/to/your-repo/.claude/skills/
```

Then, in the target repo:

1. Fill in `CLAUDE.md` (product, Commands, branch prefix).
2. Set `PREFIX=agent` in `/do_all` to that same branch prefix.
3. Add `z_loops/` to `.gitignore` (`/do_all` writes run state there).
4. Swap `.claude/rules/` for your language.

## Customize

| Knob | Where |
|---|---|
| Branch prefix (`agent/…`) | `CLAUDE.md` and `PREFIX=agent` in [`do_all/SKILL.md`](do_all/SKILL.md) |
| Test / lint / install | `CLAUDE.md` Commands block |
| Primary model | `.claude/settings.json` and the `claude --model …` line in `/do_all` |
| Orca board columns | `CLAUDE.md` Git and Orca section |
| Timestamp timezone | skills default to UTC (`date -u`); set `TZ` if you want local |

## License

Unlicense — see the repo root `LICENSE`.
