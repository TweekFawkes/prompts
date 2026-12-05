"""Discover and parse prompt snippet files from the repository."""

import re
from dataclasses import dataclass, field
from pathlib import Path

EXCLUDED_DIRS = {
    "prompt_engineering_best_practices",
    "examples",
    "prompt_builder",
    "output",
    "roles",
    ".git",
    ".github",
    ".claude",
}

OPEN_TAG_RE = re.compile(r"^<([a-z_]+)(?:\s[^>]*)?>", re.MULTILINE)
CLOSE_TAG_RE = re.compile(r"^</([a-z_]+)>", re.MULTILINE)


@dataclass
class Snippet:
    path: Path
    category: str
    display_name: str
    tags: list[str] = field(default_factory=list)
    raw_content: str = ""


def _clean_display_name(filename: str) -> str:
    """Convert 'backend_fastapi.md' to 'Backend Fastapi'."""
    name = filename.removesuffix(".md")
    return name.replace("_", " ").replace("-", " ").title()


def _detect_tags(content: str) -> list[str]:
    """Find only the outermost (top-level, depth-0) XML tag names."""
    # Build an ordered list of open/close events by position
    events: list[tuple[int, str, str]] = []  # (pos, "open"/"close", tag_name)
    for m in OPEN_TAG_RE.finditer(content):
        events.append((m.start(), "open", m.group(1)))
    for m in CLOSE_TAG_RE.finditer(content):
        events.append((m.start(), "close", m.group(1)))
    events.sort(key=lambda e: e[0])

    tags = []
    seen = set()
    depth = 0
    for _, event_type, tag_name in events:
        if event_type == "open":
            if depth == 0 and tag_name not in seen:
                tags.append(tag_name)
                seen.add(tag_name)
            depth += 1
        elif event_type == "close":
            depth = max(0, depth - 1)
    return tags


def scan(snippets_dir: Path) -> dict[str, list[Snippet]]:
    """Walk the snippets directory and return snippets grouped by category.

    Returns a dict like {"techstack": [Snippet, ...], "context": [Snippet, ...]}.
    Categories are sorted alphabetically, snippets within each category are
    sorted by display name.
    """
    grouped: dict[str, list[Snippet]] = {}

    for md_file in sorted(snippets_dir.rglob("*.md")):
        # Skip files in excluded directories
        rel = md_file.relative_to(snippets_dir)
        parts = rel.parts
        if any(part in EXCLUDED_DIRS for part in parts):
            continue

        # Skip files at the repo root (like README.md)
        if len(parts) < 2:
            continue

        category = parts[0]
        content = md_file.read_text(encoding="utf-8")
        tags = _detect_tags(content)

        snippet = Snippet(
            path=md_file,
            category=category,
            display_name=_clean_display_name(md_file.name),
            tags=tags,
            raw_content=content,
        )

        grouped.setdefault(category, []).append(snippet)

    # Sort categories and snippets
    return dict(
        sorted(
            (cat, sorted(snippets, key=lambda s: s.display_name))
            for cat, snippets in grouped.items()
        )
    )
