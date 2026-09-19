# Model prompting cheat sheet

Per-model notes for prompting a delegate as a coding subagent. Read the relevant section before
writing a prompt for that model; see `SKILL.md` for the routing table and one-liners.

## AFK phrasing that works across models

- **Claude Fable 5.1** has the most complete quote, reused verbatim for any Claude delegate —
  Fable 5.1: see its section below.
- **GPT-6 Astra** needs a stronger, three-part push (it is the most likely to stop and ask):
  "Bias towards action and carry the user's intended task to completion." Plus: treat "can you...",
  "help me..." as instructions to act, not just acknowledge. Plus: finish the reviewable work
  before asking anything.
- **GPT-5.6** wants a boundary, not a presence claim, and stated only once (repeating it backfires) —
  GPT-5.6 Sol/Terra/Luna: see its section below.
- **Grok 4.6 / local OpenCode model**: no vendor guide reviewed; conservative default — state "the
  user is away, never ask, decide and state assumptions" once, plainly, and give a hard stop
  condition.

## Claude Fable 5.1 (claude-fable-5-1)

- Over-delivers scope, rewrites whole files for small edits, and goes quiet on long tool chains —
  spell out the stop-scope, add "surgically edit, don't rewrite," set `thinking.display:
  "updates"` for progress, and sweep every effort level (`low` often beats Opus/Sonnet on cost).
- AFK phrasing (verbatim, the most complete of any model here): "You are operating autonomously.
  The user is not watching in real time and cannot answer questions mid-task, so asking 'Want me
  to…?' or 'Shall I…?' will block the work. For reversible actions that follow from the original
  request, proceed without asking. Stop only for destructive actions or genuine scope changes the
  user must decide."
- Stop/report: check your last paragraph before ending a turn — if it's a plan or unfinished
  promise, do the work now.

## Claude Sonnet 5 (worker default)

- Adaptive thinking is on by default; don't pass `temperature`/`top_p`/`top_k` — hard error.
- Literal at low effort: it will not generalize an instruction across items on its own; state
  scope explicitly ("apply to every file the ticket names, not just the first").
- Good tool-use and progress narration by default; no extra "summarize every N calls" needed.
- Effort: default `high`, `xhigh` for the hardest coding tasks.
- Stop/report: the worker agent's own receipt format (STATUS/CHANGED/CHECKS/ASSUMED/BLOCKER,
  <=150 words) is sufficient; don't add a second reporting instruction on top of it.

## Claude Opus 5 (reviewer default, or hard-ticket override)

- Give the complete task spec up front for big multi-file work; it does not leave stubs.
- Over-verifies and over-scopes on its own — do not add "double-check your work" or "verify with
  a subagent"; instead state the scope lock: "deliver what was asked, at the scope intended, and
  stop short of actions clearly beyond it."
- Delegates to subagents eagerly; for a bounded ticket say "finish this yourself, no subagents."
- For review specifically: ask it to report every finding with confidence/severity rather than
  "only report high-severity" — literal filtering under that phrasing looks like dropped recall.
- Effort: `high` for hard-ticket overrides; the `reviewer` agent pins `xhigh` because review recall matters more than cost.

## Claude Opus 4.8 (claude-opus-4-8)

- Thinking is off by default (opposite of Sonnet 5) — pass `thinking: {type: "adaptive"}`
  explicitly; state scope explicitly (won't generalize at low effort) and tell it to spawn
  multiple subagents in one turn when fanning out, since it under-spawns by default.
- Effort matters more than any prior Opus: `xhigh` for coding/agentic, floor `high` for
  intelligence-sensitive work (`low` risks under-thinking); `max_tokens` near 64k at max/xhigh. No
  AFK section — front-load the full spec in turn one, since it reasons more after every later turn.
- Stop/report: same review-harness fix as Sonnet 5/Opus 5 — ask for every finding tagged with
  confidence/severity rather than "only report high-severity."

## Claude Haiku 4.5 (trivial lookups)

- Keep the ask to one bounded question or one small edit; it is not the target for multi-file
  reasoning or ambiguous scope.
- State the exact file/line or command to run rather than "figure out where X is."
- No effort knob worth tuning here — default is fine; use it for cost, not depth.

## Grok 4.6 (via `grok`)

No vendor guide reviewed; conservative defaults:
- Spell out the working directory (`--cwd`/`cd <worktree> &&`) and the exact files in scope —
  don't assume it infers repo layout the way a resident agent would.
- For review-only use, `--agent plan --always-approve`; a bare `--permission-mode` allow-rule can
  still self-cancel (exits 0, no verdict) when a tool call needs approval.
- Reasoning effort: `--reasoning-effort xhigh` for anything nontrivial; it has no documented
  "low-effort is fine for this" guidance, so don't assume a cheaper tier is safe.
- Stop/report: ask for a short written verdict/receipt in the reply, since there is no built-in
  receipt format to lean on the way there is for the `worker`/`reviewer` subagents.

## GPT-6 Astra (via `codex exec`)

- Most likely of any model here to stop and ask — give it explicit permission to act: "infer
  intent and scope from the instructions; do the work rather than proposing a plan or asking."
- State precedence explicitly if it will read this repo's skills/CLAUDE.md: "the user's
  instructions take precedence over guidance in a skill file."
- Over-formats by default (heavy Markdown/lists) — ask for plain prose if that's not wanted.
- Over-tests small changes — say "run tests appropriate to the change; don't add new tests for a
  reversible, low-impact edit."
- Reasoning effort: `-c model_reasoning_effort="xhigh"`; no `none` tier exists (floor is `low`).

## GPT-5.6 Sol / Terra / Luna (gpt-5.6-sol, gpt-5.6-terra, gpt-5.6-luna)

- Three tiers by cost/perf: `gpt-5.6-sol` flagship (alias `gpt-5.6`), `-terra` strong/cheaper,
  `-luna` high-volume; leaner prompts win measurably (trimming repeated instructions/examples gave
  +10-15% eval score, -41-66% tokens in one internal eval).
- AFK/autonomy phrasing (verbatim, boundary-based not presence-based): "For requests to change,
  build, or fix, make the requested in-scope local changes and run relevant non-destructive
  validation without asking first. Require confirmation for external writes, destructive actions,
  purchases, or a material expansion of scope." State it once — repeating "ask first"/"wait for
  approval" causes MORE unwanted approval requests for safe, expected actions.
- Reasoning effort: `none, low, medium, high, xhigh, max` (new `max` tier); test one level lower
  than your prior baseline. Stop/report: prefer `text.verbosity` over prose "be concise"
  boilerplate; for highest-stakes tasks use `reasoning.mode: "pro"`.

## Local model via OpenCode (`opencode run`)

No vendor guide reviewed; conservative defaults:
- Best for bulk/offline text work (summaries, boilerplate, log triage), not judgment calls or
  ambiguous multi-file edits — keep the task mechanical and fully specified.
- Give the exact model id (`<provider>/<model>`, as configured in
  `~/.config/opencode/opencode.json`) and `--auto` to approve its own permissions; it will
  otherwise sit idle waiting on an approval nobody will give.
- Reasoning effort equivalent is `--variant <high|max|minimal>`; default to unset unless the task
  is clearly hard, since cost/latency scale with it and this path is meant to be the cheap one.
- Stop/report: ask for a one-paragraph summary plus the output file path; treat anything longer
  as noise to be read from disk, not pasted back.
