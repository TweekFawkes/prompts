#!/bin/sh
# Install orcaflow's CLAUDE.md, agents, rules, skills, and z/ folders into another repo.
#
# Usage: install.sh <target-repo-path>
#
# Never overwrites a file that already exists in the target; each such file is
# reported as "skipped, exists" and left alone. Safe to re-run.

set -eu

usage() {
    echo "usage: install.sh <target-repo-path>" >&2
    exit 1
}

if [ "$#" -ne 1 ]; then
    usage
fi

target=$1

if [ ! -d "$target" ]; then
    echo "error: target repo path does not exist or is not a directory: $target" >&2
    exit 1
fi

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
target=$(CDPATH= cd -- "$target" && pwd)

# copy_file <path relative to script_dir, same relative path in target>
copy_file() {
    rel=$1
    src="$script_dir/$rel"
    dst="$target/$rel"

    if [ -e "$dst" ] || [ -L "$dst" ]; then
        echo "skipped, exists: $rel"
        return 0
    fi

    dst_dir=$(dirname -- "$dst")
    mkdir -p -- "$dst_dir"
    cp -- "$src" "$dst"
    echo "installed: $rel"
}

# copy_tree <dir relative to script_dir>
# Walks every regular file under the source dir and installs it at the same
# relative path, one file at a time, so existing files in the target are left
# untouched even when the rest of the directory is new.
copy_tree() {
    dir=$1

    if [ ! -d "$script_dir/$dir" ]; then
        return 0
    fi

    find "$script_dir/$dir" -type f | while IFS= read -r abs_src; do
        rel=${abs_src#"$script_dir"/}
        copy_file "$rel"
    done
}

copy_file "CLAUDE.md"
copy_file ".claude/settings.json"
copy_tree ".claude/agents"
copy_tree ".claude/rules"
copy_tree ".claude/skills"
copy_tree "z/tickets"
copy_tree "z/handoffs"

if [ -e "$target/AGENTS.md" ] || [ -L "$target/AGENTS.md" ]; then
    echo "skipped, exists: AGENTS.md"
else
    (cd -- "$target" && ln -s CLAUDE.md AGENTS.md)
    echo "installed: AGENTS.md -> CLAUDE.md (symlink)"
fi

cat <<NEXT

Next steps in $target:
1. Edit CLAUDE.md: replace the product description and fill in the Commands block for your stack.
2. Pick a branch prefix (e.g. "alice/") and use it in place of <branch-prefix> in CLAUDE.md.
   Set PREFIX=agent in .claude/skills/do_all/SKILL.md to the same prefix (without the slash).
3. Replace .claude/rules/python.md with rules for your actual language, or delete it.
4. If your Orca board has custom status columns, map their ids in CLAUDE.md.
5. Add z_loops/ to .gitignore (/do_all writes run state there).
6. Read $script_dir/README.md for the workflow and safety notes.
NEXT
