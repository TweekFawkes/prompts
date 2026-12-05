"""Assemble selected snippets into a structured prompt following Claude best practices."""

import re
from dataclasses import dataclass, field

try:
    from .scanner import Snippet
except ImportError:
    from scanner import Snippet

# Order in which sections appear in the output.
# Tags not listed here get appended after instructions, before goal.
SECTION_ORDER = ["role", "context", "tech_stack", "tools", "constraints", "instructions"]

# Regex to extract top-level tag blocks: <tag ...>...</tag>
TAG_BLOCK_RE = re.compile(
    r"^(<([a-z_]+)(?:\s[^>]*)?>.*?^</\2>)",
    re.MULTILINE | re.DOTALL,
)

# Regex to strip the markdown title line at the top of a file
TITLE_RE = re.compile(r"^#\s+.*\n+", re.MULTILINE)


@dataclass
class TagBlock:
    tag: str
    inner_content: str  # content INSIDE the outer tag (outer tag stripped)
    full_content: str   # content INCLUDING the outer tag


def _extract_tag_blocks(content: str) -> tuple[list[TagBlock], str]:
    """Extract all top-level tag blocks from content.

    Returns (list of TagBlock, remaining orphan text).
    """
    blocks = []
    orphan_parts = []
    last_end = 0

    for match in TAG_BLOCK_RE.finditer(content):
        # Capture text between the previous match end and this match start
        between = content[last_end:match.start()].strip()
        if between:
            orphan_parts.append(between)

        full = match.group(1)
        tag = match.group(2)

        # Strip the outer tag to get inner content
        inner_re = re.compile(
            rf"^<{re.escape(tag)}(?:\s[^>]*)?>[\t ]*\n?(.*?)^</{re.escape(tag)}>",
            re.MULTILINE | re.DOTALL,
        )
        inner_match = inner_re.search(full)
        inner = inner_match.group(1).strip() if inner_match else full

        blocks.append(TagBlock(tag=tag, inner_content=inner, full_content=full))
        last_end = match.end()

    # Capture any trailing text after the last tag
    trailing = content[last_end:].strip()
    if trailing:
        orphan_parts.append(trailing)

    orphan_text = "\n\n".join(orphan_parts)
    return blocks, orphan_text


def assemble(snippets: list[Snippet], role: str, goal: str) -> str:
    """Build the final prompt string from selected snippets, role, and goal.

    Output section order: role → context → tech_stack → tools → constraints → instructions → goal
    Same-tag blocks from different snippets are merged under one outer tag.
    """
    # Collect inner content by tag name
    tag_contents: dict[str, list[str]] = {}
    orphan_texts: list[str] = []

    for snippet in snippets:
        # Strip the markdown title
        content = TITLE_RE.sub("", snippet.raw_content, count=1)
        blocks, orphan = _extract_tag_blocks(content)

        for block in blocks:
            tag_contents.setdefault(block.tag, []).append(block.inner_content)

        if orphan:
            orphan_texts.append(orphan)

    # Build sections in order
    sections: list[str] = []

    # 1. Role section
    role_parts = []
    if role:
        role_parts.append(role)
    if "role" in tag_contents:
        role_parts.extend(tag_contents.pop("role"))
    if role_parts:
        combined = "\n\n".join(role_parts)
        sections.append(f"<role>\n{combined}\n</role>")

    # 2-6. Ordered tag sections
    for tag in SECTION_ORDER:
        if tag == "role":
            continue  # already handled
        if tag in tag_contents:
            parts = tag_contents.pop(tag)
            combined = "\n\n".join(parts)
            sections.append(f"<{tag}>\n{combined}\n</{tag}>")

    # Any remaining tags not in the predefined order
    for tag in sorted(tag_contents.keys()):
        parts = tag_contents[tag]
        combined = "\n\n".join(parts)
        sections.append(f"<{tag}>\n{combined}\n</{tag}>")

    # Orphan text (outside any tags) goes into a context block
    if orphan_texts:
        combined = "\n\n".join(orphan_texts)
        # If we already have a context section, append to it
        for i, section in enumerate(sections):
            if section.startswith("<context>"):
                # Insert before the closing tag
                sections[i] = section.replace("</context>", f"\n\n{combined}\n</context>")
                orphan_texts = []
                break
        if orphan_texts:
            sections.append(f"<context>\n{combined}\n</context>")

    # 7. Goal section (always last)
    sections.append(f"<goal>\n{goal}\n</goal>")

    return "\n\n".join(sections) + "\n"
