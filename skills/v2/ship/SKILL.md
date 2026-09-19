---
name: ship
description: Commits and pushes the branch, opens the PR, merges it with a merge commit, fast-forwards the canonical checkout, and moves the Orca card to in-review when the PR opens and to completed after the merge.
argument-hint: "[--pr-only]"
---

# Ship

Ships the current branch to main. `--pr-only` stops after the PR is open and the Orca card is
set to in-review; without it, ship runs all the way through merge and cleanup.

## 1. Recon

Run in one shot: `git branch --show-current`, `git status --short`,
`git log --oneline origin/main..HEAD`, `gh auth status`, and
`gh pr list --head "$(git branch --show-current)"`. If a PR already exists for this branch,
resume from the phase it implies instead of opening a second one.

## 2. Guards + secret scan

Abort with a clear message, not a partial ship, if the current branch is `main`, HEAD is
detached, or `git log --oneline origin/main..HEAD` is empty (nothing to ship).

Before anything is committed, scan for secrets in three places: the committed branch content (`git diff origin/main...HEAD`), the uncommitted tracked changes (`git diff HEAD`), and the untracked file names and content (`git ls-files --others --exclude-standard | xargs grep -ilE "(api[_-]?key|secret|token|password)\s*[:=]"`) — grep the two diffs the same way. Also match filenames from `git diff --name-only origin/main...HEAD` and `git ls-files --others --exclude-standard`
against `.env`, `*.pem`, `*.key`, `credentials.*`, `id_*`, or `*.backup.*`. A hit is the one place a human must
decide: stop, write a blocker ticket that states exactly what matched and where, write a handoff pointing at it, and stop shipping — do not commit, push, or silently strip the file.

## 3. Verify

Install dependencies as CLAUDE.md says if needed, then run the test and lint commands listed in
CLAUDE.md under Commands. Both must be green. Read the `Review:` line of the newest
`z/handoffs/*.md` other than `README.md`. Skip the reviewer only if that line reads `VERDICT GO
at <sha>` and `git diff <sha>..HEAD --name-only` lists only paths under `z/` (handoff and ticket
bookkeeping); otherwise dispatch `reviewer` (Agent tool, base `origin/main`).

NO-GO path: dispatch a worker to fix the BLOCK and FIX findings, rerun the test and lint
commands, and re-review; at most three rounds. Still NO-GO after three rounds: mark the review
ticket (if any) `Status: blocked` with the findings, write a handoff with `Review: pending at
<sha>`, commit it by name, leave the Orca status `in-progress`, and stop without pushing. This is
the one legitimate stop.

## 4. Commit and push

Stage any remaining changes by name — never `git add -A` or `git add .`. Move an untracked file
with plain `mv`; move a tracked file with `git mv`. Commit with a capitalized imperative subject
(<=72 chars), a blank line, a `-`-bulleted body, and the trailer
`Co-Authored-By: <Model Name> <noreply@anthropic.com>` — the trailer form from CLAUDE.md. If
nothing is staged, skip the commit; push regardless: `git push -u origin "$(git branch --show-current)"`.

## 5. Open the PR

```
gh pr create --base main --head "$(git branch --show-current)" --title "<title>" --body "$(cat <<'EOF'
## Summary
- ...

## Tickets closed
- ...

## Test plan
- ...

🤖 Generated with [Claude Code](https://claude.com/claude-code)
EOF
)"
```

Never `gh pr create --web`. Capture the PR number. Set the Orca card: `orca worktree set
--worktree active --workspace-status in-review --json` (fallback selector `path:$(pwd)` if
`active` misses this worktree). Boards with a custom "PR open" column: use its id from `orca
worktree list --json`, as mapped in CLAUDE.md. Stop here when invoked with `--pr-only`.

## 6. Bookkeeping commit

Still before merge: check `z/tickets/open/` for a ticket with `Owner: primary` whose Steps run `/ship`. If one exists, fill its `## Result` with the PR number, set `Status: closed`, and `git mv` it to `z/tickets/closed/`. Then write the final handoff via the template with `Review: VERDICT GO at <sha>`, the PR number under `## Done`, Orca status `in-review`, and Next steps for a fresh session. Commit both by name, then push.

## 7. Merge

`git fetch origin && git merge origin/main`. On conflicts, resolve them and rerun the phase 3 checks, then push; on a clean merge, push too. The Orca card is already `in-review` from phase 5. Confirm mergeability with `gh pr view <n> --json mergeable,mergeStateStatus,url` (if the repo has no PR checks, `gh pr checks <n>` reports none; that is not a failure). Merge with a merge commit, never squash or rebase: `gh pr merge <n> --merge`. Then `git fetch origin` and fast-forward the canonical checkout:

```
CANON="$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"
git -C "$CANON" pull --ff-only origin main
```

Verify `git -C "$CANON" log -1 --oneline` shows the merge commit, not the old tip. Record the merge sha: `orca worktree set --worktree active --comment "merged <sha>" --json`. Do not commit anything after this point.

## 8. Cleanup, proof, and report

In the canonical checkout, look for an untracked duplicate under `z/tickets/open/` whose basename already exists in `z/tickets/closed/`; diff the two first, and delete the untracked copy only when it is fully superseded by the closed one. Prove the worktree is safe to leave behind: `git status --porcelain` is empty and `git log origin/main..HEAD` is empty. Set the Orca card to `completed`. Do not delete the worktree or the branch — the user removes those from Orca. Print a six-line report: PR url, merge sha, canonical head, tickets closed, Orca status, handoff path.
