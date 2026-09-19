#!/usr/bin/env python
"""Effective ticket queue for /do_all and /dowork.

Orders z/tickets/open/ by priority tier (user, must, nice) and then by the NNN prefix, skipping
blocked tickets, tickets already attempted in this run, tickets whose dependencies are not closed,
and Owner: primary tickets whose Steps run /ship or the reviewer (each /do_all worktree reviews
and ships itself). Audits tickets that a child branch introduced while claiming the user tier,
demotes them, and renders the run report. Plain Python 3.9+ syntax so it runs under
.venv/bin/python or a bare python3.

Usage:
  queue.py list   [--manifest F] [--attempted F] [--tiers user,must,nice] [--json]
  queue.py next   [same options]            -> prints one filename or NONE
  queue.py audit  --manifest F [--git DIR]  -> filenames a child branch filed as user; demote them
  queue.py demote FILE...                   -> rewrite the header Priority to must, in place
  queue.py report --run DIR [--manifest F] [--attempted F]  -> markdown to stdout
Paths default to z/tickets/open and z/tickets/closed under the current directory; override with
--open DIR and --closed DIR. --git DIR (default: the parent of the open dir's grandparent, i.e.
the checkout) is where merge history is read for the audit; --child-prefix names the branch
prefix child sessions ship from (default da-).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys

TIERS = ("user", "must", "nice")
FIELD_RE = re.compile(r"^(Status|Priority|Depends on|Owner)\s*:\s*(.*?)\s*$", re.I | re.M)
NNN_RE = re.compile(r"^(\d{3})-(\d{14})-(.+)\.md$")
DEP_TOKEN_RE = re.compile(r"^(\d{3}|\d{3}-\d{14}-[\w.-]+?(?:\.md)?|[\w.-]+\.md)$")
META_RE = re.compile(r"(/ship\b|subagent_type:\s*reviewer|\breviewer\b|\breview\b|\bship\b)", re.I)
TERMINAL_EVENTS = ("failed", "blocked", "limit")


def read_set(path):
    if not path or not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        return {line.strip() for line in fh if line.strip()}


def ticket_files(directory):
    if not os.path.isdir(directory):
        return []
    out = []
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".md") or name.startswith(".") or name.startswith("_"):
            continue
        if name.lower() == "readme.md":
            continue
        out.append(name)
    return out


def split_header(text):
    """Return (header, body): header is everything before the first '## ' section line."""
    m = re.search(r"^## ", text, re.M)
    if not m:
        return text, ""
    return text[: m.start()], text[m.start() :]


def parse_ticket(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    header, _body = split_header(text)
    fields = {}
    for key, value in FIELD_RE.findall(header):
        fields.setdefault(key.lower(), value)
    title = ""
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break
    return text, fields, title


def steps_section(text):
    for chunk in re.split(r"^## ", text, flags=re.M)[1:]:
        if chunk.lower().startswith("steps"):
            return chunk
    return ""


def dep_list(raw):
    """Keep only tokens that name a ticket: NNN, NNN-timestamp-slug[.md], or anything.md."""
    raw = (raw or "").strip().strip("`")
    if not raw or raw.lower() in {"none", "-", "n/a"}:
        return []
    deps = []
    for part in re.split(r"[,\s]+", raw):
        token = part.strip("`,;()")
        if token and DEP_TOKEN_RE.match(token):
            deps.append(token)
    return deps


def dep_met(dep, open_names, closed_names):
    base = os.path.basename(dep)
    if re.fullmatch(r"\d{3}", base):
        return not any(n.startswith(base + "-") for n in open_names)
    if not base.endswith(".md"):
        base += ".md"
    if base in closed_names:
        return True
    m = NNN_RE.match(base)
    if m:
        tail = m.group(2) + "-" + m.group(3)
        return any(n.endswith(tail + ".md") for n in closed_names)
    return False


def child_filed(git_dir, relpath, prefix):
    """True when the merge that introduced relpath on this history came from a child branch."""
    try:
        out = subprocess.run(
            [
                "git",
                "-C",
                git_dir,
                "log",
                "--merges",
                "--first-parent",
                "--format=%s",
                "--",
                relpath,
            ],
            capture_output=True,
            text=True,
            check=False,
        ).stdout
    except OSError:
        return False
    return any(prefix in line for line in out.splitlines())


def build(args):
    open_dir, closed_dir = args.open, args.closed
    manifest = read_set(args.manifest)
    attempted = read_set(args.attempted)
    tiers_on = [t for t in (args.tiers or "user,must,nice").split(",") if t]
    closed_names = set(ticket_files(closed_dir))
    open_names = ticket_files(open_dir)
    git_dir = args.git or os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(open_dir)))
    )
    rows = []
    for name in open_names:
        text, fields, title = parse_ticket(os.path.join(open_dir, name))
        m = NNN_RE.match(name)
        nnn = int(m.group(1)) if m else 999
        flags = []
        if not m:
            flags.append("UNNUMBERED")
        prio = (fields.get("priority") or "").lower()
        if prio in TIERS:
            tier = prio
        else:
            tier = "user"
            flags.append("NOPRIO")
        if args.manifest and name not in manifest and tier == "user":
            relpath = os.path.join("z", "tickets", "open", name)
            if child_filed(git_dir, relpath, args.child_prefix):
                tier = "must"
                flags.append("DEMOTE")
            else:
                flags.append("NEW")
        status = (fields.get("status") or "open").lower()
        owner = (fields.get("owner") or "worker").lower()
        deps = dep_list(fields.get("depends on"))
        unmet = [d for d in deps if not dep_met(d, open_names, closed_names)]
        skip = None
        if status == "blocked":
            skip = "blocked"
        elif status in {"closed", "done"}:
            skip = "closed-in-open"
        elif owner == "primary" and META_RE.search(steps_section(text)):
            skip = "meta"
            flags.append("META")
        elif name in attempted:
            skip = "attempted"
        elif unmet:
            skip = "deps:" + ",".join(os.path.basename(d)[:24] for d in unmet)
        elif tier not in tiers_on:
            skip = "tier-off"
        rows.append(
            {
                "file": name,
                "title": title,
                "tier": tier,
                "nnn": nnn,
                "status": status,
                "owner": owner,
                "deps": deps,
                "unmet": unmet,
                "flags": flags,
                "skip": skip,
                "in_manifest": name in manifest if args.manifest else None,
            }
        )
    rows.sort(key=lambda r: (TIERS.index(r["tier"]), r["nnn"], r["file"]))
    return rows


def fmt_rows(rows):
    lines = []
    for r in rows:
        pick = "pick" if r["skip"] is None else "skip:" + r["skip"]
        flags = ("[" + ",".join(r["flags"]) + "]") if r["flags"] else ""
        title = ("- " + r["title"]) if r["title"] else ""
        lines.append(
            f"{r['tier']:<4} {r['nnn']:03d} {r['status']:<8} {pick:<28} {r['file']} {flags} {title}".rstrip()
        )
    return "\n".join(lines)


def cmd_list(args):
    rows = build(args)
    if args.json:
        print(json.dumps(rows, indent=1))
    else:
        print(fmt_rows(rows) if rows else "(no open tickets)")


def cmd_next(args):
    for r in build(args):
        if r["skip"] is None:
            print(r["file"])
            return
    print("NONE")


def cmd_audit(args):
    if not args.manifest:
        sys.exit("audit needs --manifest")
    for r in build(args):
        if "DEMOTE" in r["flags"]:
            print(r["file"])


def demote_text(text):
    header, body = split_header(text)
    if re.search(r"^Priority\s*:.*$", header, re.M):
        header = re.sub(r"^Priority\s*:.*$", "Priority: must", header, count=1, flags=re.M)
    else:
        anchor = None
        for key in ("Owner", "Depends on", "Status"):
            anchor = re.search(rf"^{key}\s*:.*$", header, re.M)
            if anchor:
                break
        if anchor:
            idx = anchor.end()
            header = header[:idx] + "\nPriority: must" + header[idx:]
        else:
            header = header.rstrip("\n") + "\nPriority: must\n\n"
    return header + body


def cmd_demote(args):
    for path in args.files:
        text, _fields, _title = parse_ticket(path)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(demote_text(text))
        print(f"demoted {path}")


def read_log(run):
    """log.tsv rows are: timestamp, event, ticket, detail."""
    path = os.path.join(run, "log.tsv")
    events = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                parts = line.rstrip("\n").split("\t")
                if len(parts) >= 3:
                    while len(parts) < 4:
                        parts.append("")
                    events.append(parts[:4])
    return events


def render_report(run, events, rows):
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    run_id = os.path.basename(run.rstrip("/"))
    by_ticket = {}
    order = []
    for ts, event, ticket, detail in events:
        if not ticket or ticket == "-":
            continue
        if ticket not in by_ticket:
            by_ticket[ticket] = []
            order.append(ticket)
        by_ticket[ticket].append((ts, event, detail))
    out = [
        f"# Handoff: do-all-run-{run_id}",
        "",
        f"Written: {now} (UTC)",
        f"Branch: main in the canonical checkout (run state: {run})",
        "Orca status: n/a",
        "Review: none (each PR was reviewed inside its own worktree before merge)",
        "",
        "## Goal",
        "Drain every open ticket unattended: user tickets first, then must, then nice. One Orca",
        "worktree and one Claude session per ticket, /dowork then /ship, canonical main synced after",
        "each merge.",
        "",
        "## Done",
    ]
    done_any = False
    for ticket in order:
        merged = [d for _, e, d in by_ticket[ticket] if e == "merged"]
        if merged:
            done_any = True
            out.append(f"- Ticket `{ticket}` merged: {merged[-1]}")
    if not done_any:
        out.append("- No ticket merged in this run.")
    out += ["", "## In progress"]
    prog_any = False
    for ticket in order:
        evs = by_ticket[ticket]
        if any(e == "merged" for _, e, _ in evs):
            continue
        _ts, event, detail = evs[-1]
        prog_any = True
        out.append(f"- Ticket `{ticket}`: {event} {detail}")
    if not prog_any:
        out.append("- Nothing left mid-flight.")
    out += ["", "## Next"]
    pickable = [r for r in rows if r["skip"] is None]
    if pickable:
        out.append(
            f"1. Run `/do_all` again; next pick is `{pickable[0]['file']}` ({pickable[0]['tier']})."
        )
    else:
        out.append(
            "1. Queue is drained or fully blocked; write new tickets with `/tickets <goal>`."
        )
    out.append(
        "2. Read the failed or blocked tickets below and decide: fix by hand, re-ticket, or drop."
    )
    out.append("3. Remove finished `da-*` worktrees from Orca when convenient.")
    out += ["", "## Queue now (tier, NNN, status, pick/skip, file)", "```"]
    out.append(fmt_rows(rows) if rows else "(no open tickets)")
    out += ["```", "", "## Tickets that appeared during this run (not in the start manifest)"]
    new_rows = [r for r in rows if r["in_manifest"] is False]
    if new_rows:
        for r in new_rows:
            origin = "child-filed" if "DEMOTE" in r["flags"] or r["tier"] != "user" else "new"
            out.append(f"- `{r['file']}` ({r['tier']}, {origin}): {r['title'] or '(untitled)'}")
    else:
        out.append("- None.")
    out += [
        "",
        "## Decisions and assumptions",
        "- Tier order is user, must, nice; a ticket without a Priority line counts as user.",
        "- A ticket that failed or blocked once in this run was not retried; its worktree was kept.",
        "",
        "## Gotchas",
    ]
    gotchas = [
        (ticket, event, detail)
        for ticket in order
        for _ts, event, detail in by_ticket[ticket]
        if event.startswith(TERMINAL_EVENTS)
    ]
    if gotchas:
        for ticket, event, detail in gotchas:
            out.append(f"- `{ticket}`: {event} {detail}")
    else:
        out.append("- None recorded.")
    out += ["", "## Event log", "```"]
    for ts, event, ticket, detail in events[-60:]:
        out.append(f"{ts}  {event:<10} {ticket:<45} {detail}")
    out.append("```")
    return "\n".join(out)


def cmd_report(args):
    run = args.run
    if not args.attempted:
        args.attempted = os.path.join(run, "attempted.txt")
    if not args.manifest:
        args.manifest = os.path.join(run, "manifest.txt")
    print(render_report(run, read_log(run), build(args)))


def main(argv=None):
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("cmd", choices=["list", "next", "audit", "demote", "report"])
    p.add_argument("files", nargs="*")
    p.add_argument("--open", default=os.path.join("z", "tickets", "open"))
    p.add_argument("--closed", default=os.path.join("z", "tickets", "closed"))
    p.add_argument("--git")
    p.add_argument("--child-prefix", default="da-")
    p.add_argument("--manifest")
    p.add_argument("--attempted")
    p.add_argument("--tiers", default="user,must,nice")
    p.add_argument("--run")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    if args.cmd == "report" and not args.run:
        p.error("report needs --run DIR")
    if args.cmd == "demote" and not args.files:
        p.error("demote needs FILE...")
    {
        "list": cmd_list,
        "next": cmd_next,
        "audit": cmd_audit,
        "demote": cmd_demote,
        "report": cmd_report,
    }[args.cmd](args)


if __name__ == "__main__":
    main()
