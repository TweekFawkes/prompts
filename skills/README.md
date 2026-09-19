# Claude Code Skills

A collection of [Claude Code](https://claude.com/claude-code) **skills** for an
agent-driven, ticket-based development workflow.

There are two generations. They are not mix-and-match — pick one set per project.

| | [v1](v1/) | [v2](v2/) |
|---|---|---|
| Ticket folder | `z_tickets/` | `z/tickets/` |
| Who commits | `/ship` (and friends). `/dowork` never commits. | `/dowork` commits each closed ticket on the feature branch. `/ship` opens the PR and merges. |
| Queue order | filename / `NNN` | priority tier (`user`, `must`, `nice`) then `NNN` |
| Unattended drain | one session, one worktree | `/do_all`: one Orca worktree + child session per ticket |
| Git helpers | `/gitready`, `/gitclean`, `/gohome`, `/openpr`, `/landtomain`, `/newestcode` | Orca CLI creates and retires worktrees; `/ship` fast-forwards the canonical checkout |
| Extra | `/fixbugs`, `/z_sort` | `/delegate` (other CLIs / models), `/tickets` (replaces `/newticket`) |

**v2 is the current workflow.** v1 is kept because it still works in a plain terminal without Orca, and some of its git-worktree helpers (`gitready`, `gitclean`) are useful on their own.

The full v2 drop-in (CLAUDE.md, agents, settings, ticket/handoff templates, and an install script) lives in [`orcaflow/`](../orcaflow/). Copying only the skill folders is not enough for v2 — it expects `worker` / `reviewer` / `scout` agents and the `z/tickets` + `z/handoffs` layout.

## Installing a skill

```bash
# v2, one skill, personal:
cp -r skills/v2/dowork ~/.claude/skills/

# v2, whole workflow, into a project:
./orcaflow/install.sh /path/to/your-repo

# v1, one skill, personal:
cp -r skills/v1/gitready ~/.claude/skills/
```

Then invoke it as `/dowork` (and so on). Edit any `SKILL.md` to match the project.

## License

Unlicense — see the repo root `LICENSE`.
