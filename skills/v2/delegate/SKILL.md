---
name: delegate
description: Hand a bounded task to another agent, model, or CLI when the primary session should stay small — an in-process subagent for ticket work, a shelled-out CLI for another vendor's model or a fully separate process, with the headless one-liner for each.
argument-hint: "<task> [--to claude|codex|grok|opencode] [--model <id>]"
---

Route `$ARGUMENTS` to the cheapest capable delegate, then read back only a receipt.

## Routing table

- Plan, decompose, or judge a tradeoff: stay in the primary session (Fable 5.1). Do not delegate this.
- Implement one ticket: the `worker` subagent (Sonnet 5) via the Agent tool.
- Review a diff before `/ship`: the `reviewer` subagent (Opus 5) via the Agent tool.
- A hard or ambiguous ticket the worker default can't crack: `worker` with a model override to Opus.
- Independent second opinion on a design or a review: `grok` (Grok 4.6), or `codex exec` (GPT-6 Astra).
- Cheaper second opinion or bulk generation when GPT-6 Astra is overkill: `codex exec` with GPT-5.6 Sol (strongest), Terra, or Luna (cheapest) — same CLI, smaller model.
- Bulk cheap/offline text work (summaries, boilerplate, log triage): `opencode run` against a
  self-hosted vLLM (or other OpenAI-compatible) endpoint configured as a provider in
  `~/.config/opencode/opencode.json`.
- Trivial lookup, cheapest Claude: Agent tool with `model: haiku`, or shell
  `claude -p "<prompt>" --model claude-haiku-4-5-20251001 --permission-mode bypassPermissions --output-format text`.

Prefer the Agent tool (`worker`, `reviewer`) over shelling out — it shares context, no process
bookkeeping. Shell out only for another vendor's model or a deliberately separate process/worktree.

## Prompt shape for any delegate

Write the prompt to a file and pass it as `"$(cat prompt.txt)"`; `claude -p` also accepts it on
stdin (`claude -p ... < prompt.txt`).

```
GOAL: <one sentence, the shippable outcome>
FILES: <exact paths to read/edit, nothing else>
ACCEPTANCE: <one command and the expected result>
STOP: <when to stop; three failed rounds on the same failure = blocked, report it>
The user is away. Never ask a question — decide, state the assumption, continue.
OUTPUT: receipt <=150 words (STATUS/CHANGED/CHECKS/ASSUMED/BLOCKER); write anything longer to <path>.
```

## Verified one-liners

Each run must be given the worktree path explicitly — none of these infer it.

```
cd <worktree> && claude -p "$(cat prompt.txt)" --model claude-sonnet-5 --effort xhigh --permission-mode bypassPermissions --output-format text
```
Stdin works the same for `claude -p`:
```
cd <worktree> && claude -p --model claude-sonnet-5 --effort xhigh --permission-mode bypassPermissions --output-format text < prompt.txt
```
```
cd <worktree> && codex exec -m gpt-6-astra -c model_reasoning_effort="xhigh" -s danger-full-access -a never "$(cat prompt.txt)"
```
```
cd <worktree> && codex exec -m gpt-5.6-sol -c model_reasoning_effort="high" -s danger-full-access -a never "$(cat prompt.txt)"
```
Same flags for terra/luna: swap `gpt-5.6-sol` for `gpt-5.6-terra` or `gpt-5.6-luna`.
```
cd <worktree> && grok -p "$(cat prompt.txt)" -m grok-4.6 --reasoning-effort xhigh --permission-mode bypassPermissions --output-format plain
```
Review-only, read-only role (avoids grok self-cancelling on an approval): swap in
`--agent plan --always-approve` for `--permission-mode bypassPermissions` above.
```
cd <worktree> && opencode run "$(cat prompt.txt)" --model <provider>/<model> --auto --format json
```

## Running a delegate in a separate Orca terminal

```
orca terminal create --worktree active --title <t> --command '<one-liner>' --json
orca terminal wait --terminal <handle> --for exit --timeout-ms 900000 --json
orca terminal read --terminal <handle> --limit 60 --json
```
`--for` takes `exit` or `tui-idle` (checked against `orca terminal wait --help`).

## Receipt handling

Never paste a delegate's full output into the primary session. Tail the last 40 lines of the
terminal read, or read the file the prompt told it to write anything long to.

Per-model prompting tips (quirks, effort knobs, AFK phrasing): `.claude/skills/delegate/models.md`.
