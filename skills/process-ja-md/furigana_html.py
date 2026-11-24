#!/usr/bin/env python3
"""Generate <name>.furigana.html from <name>.furigana.md.

Usage:
    python furigana_html.py path/to/name.furigana.md
    python furigana_html.py path/to/name.ja.md   (uses name.furigana.md next to it)

The HTML is written next to the source, overwriting any existing file.
The page layout and CSS live in template.html next to this script
({{title}} and {{content}} are filled in).
"""
import re
import sys
from pathlib import Path

TEMPLATE_PATH = Path(__file__).resolve().with_name("template.html")


def resolve_source(arg: str) -> Path:
    path = Path(arg).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    if path.name.endswith(".ja.md"):
        path = path.with_name(path.name[: -len(".ja.md")] + ".furigana.md")
    return path


def strip_ruby(text: str) -> str:
    """Plain text for <title>: drop <rt> readings and all remaining tags."""
    text = re.sub(r"<rt>.*?</rt>|<rp>.*?</rp>", "", text)
    return re.sub(r"<[^>]+>", "", text).strip()


def inline(text: str) -> str:
    """Inline Markdown: **bold** -> <strong>."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)


def convert(markdown: str) -> str:
    blocks = [b.strip() for b in re.split(r"\n\s*\n", markdown) if b.strip()]
    title = ""
    html_blocks = []
    for block in blocks:
        heading = re.match(r"^(#{1,6})\s+(.*)$", block)
        if heading and "\n" not in block:
            level = len(heading.group(1))
            text = heading.group(2).strip()
            if not title:
                title = strip_ruby(text)
            html_blocks.append(f"<h{level}>{inline(text)}</h{level}>")
            continue
        if block.startswith("<!--") and block.endswith("-->"):
            html_blocks.append(block)
            continue
        lines = [line.strip() for line in block.splitlines()]
        if all(line.startswith(">") for line in lines):
            inner = "\n".join(re.sub(r"^>\s?", "", line) for line in lines)
            paragraphs = [p.strip() for p in re.split(r"\n\s*\n", inner) if p.strip()]
            items = "\n".join(f"<p>{inline('<br>'.join(l.strip() for l in p.splitlines()))}</p>" for p in paragraphs)
            html_blocks.append(f"<blockquote>\n{items}\n</blockquote>")
            continue
        if all(re.match(r"^\d+\.\s", line) for line in lines):
            items = "\n".join(f"<li>{inline(re.sub(r'^\d+\.\s+', '', line))}</li>" for line in lines)
            html_blocks.append(f"<ol>\n{items}\n</ol>")
        else:
            html_blocks.append(f"<p>{inline('<br>'.join(lines))}</p>")
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    return template.replace("{{title}}", title).replace("{{content}}", "\n\n".join(html_blocks))


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    source = resolve_source(sys.argv[1])
    if not source.name.endswith(".furigana.md"):
        print(f"Not a .furigana.md or .ja.md file: {source}")
        return 1
    if not source.is_file():
        print(f"Not found: {source}")
        return 1
    target = source.with_name(source.name[: -len(".furigana.md")] + ".furigana.html")
    target.write_text(convert(source.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    print(f"Wrote {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
