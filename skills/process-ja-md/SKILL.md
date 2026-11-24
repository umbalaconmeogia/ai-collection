---
name: process-ja-md
description: Process any Japanese markdown file given by its path (e.g. /process-ja-md docs/intro/intro.ja.md) to create or update the Vietnamese translation (<name>.vi.md), the furigana markdown with ruby tags (<name>.furigana.md), and the furigana HTML built from it (<name>.furigana.html) by the script bundled with this skill. Existing outputs are updated incrementally, keeping old translations and ruby readings where the source is unchanged. Use when the user asks to process a .ja.md file, add or refresh furigana/ruby text, regenerate the furigana HTML, or translate/re-translate a Japanese markdown file to Vietnamese.
argument-hint: <path/to/name.ja.md>
---

# Process Japanese Markdown

**Parameter:** the path of a source `<name>.ja.md` file, anywhere (e.g. `docs/intro/intro.ja.md`). The content can be any Japanese text.

From it, create or update three output files in the same directory: `<name>.vi.md`, `<name>.furigana.md` and `<name>.furigana.html` (built from `<name>.furigana.md`).

## Project rules first

Before writing, read the project's `AGENTS.md` / `CLAUDE.md` if the file is inside a project that has them. They may add rules for these files (heading conventions, terms, a status table to update after processing, …). Follow them; where they conflict with this skill, the project rules win. Without such rules, this skill writes only the three output files and changes nothing else.

## Output Files

### 1. `<name>.furigana.md`

The source text with `<ruby>` tags added for kanji readings. This is the editable source of truth for furigana, and renders with ruby on GitHub.

**Rules:**
- Keep the Markdown structure of the source: headings stay as `#`, `##`, …; paragraphs are separated by blank lines. Do not use `<h1>` or `<p>` tags.
- Add furigana only to kanji (and kanji compounds), including kanji numerals. Hiragana/katakana/punctuation/Latin letters/Arabic digits stay as plain text.
- Use `<ruby>KANJI<rt>reading</rt></ruby>` format, including inside headings. Brackets and other punctuation stay outside the ruby.
- No `<style>`, `<html>`, `<head>` or `<body>` — GitHub strips them.
- **If the file already exists, keep its ruby as much as possible** (see *Updating existing files* below). The readings there may have been corrected by hand.

**Example transform:**

Input:
```
# 【十二】得るは捨つるにあり(捨我得全)

「気づいたらすぐする」ことが物事をしとげる秘訣である。
```

Output:
```markdown
# 【<ruby>十二<rt>じゅうに</rt></ruby>】<ruby>得<rt>う</rt></ruby>るは<ruby>捨<rt>す</rt></ruby>つるにあり（<ruby>捨我得全<rt>しゃがとくぜん</rt></ruby>）

「<ruby>気<rt>き</rt></ruby>づいたらすぐする」ことが<ruby>物事<rt>ものごと</rt></ruby>をしとげる<ruby>秘訣<rt>ひけつ</rt></ruby>である。
```

---

### 2. `<name>.furigana.html`

A standalone HTML file for people who cannot view Markdown. Never write or edit it by hand: generate it from `<name>.furigana.md` with `furigana_html.py`, which is in this skill's own folder (the base directory shown when the skill is loaded, normally `~/.claude/skills/process-ja-md/`). Pass absolute paths, since `~` is not expanded by every shell:

```bash
python <skill-dir>/furigana_html.py <path/to/name.furigana.md>
```

- The `.ja.md` path is also accepted; the script then uses the `.furigana.md` next to it.
- It writes `<name>.furigana.html` next to the source, overwriting any existing file.
- `#`, `##`, … headings become `<h1>`, `<h2>`, …; each paragraph becomes `<p>…</p>` (line breaks inside it become `<br>`); `> …` blocks become `<blockquote>`, `1. …` lists become `<ol>`; `**bold**` becomes `<strong>`; `<ruby>` markup and `<!-- … -->` comments are kept as is.
- `<title>` is the first heading with furigana readings removed.
- The page layout and CSS are in `template.html` next to the script (`{{title}}` and `{{content}}` are placeholders).

---

### 3. `<name>.vi.md`

A natural Vietnamese translation of the full source file.

**Rules:**
- Preserve the document structure (headings, paragraph breaks).
- Translate meaning faithfully; do not transliterate Japanese terms unless they have no Vietnamese equivalent.
- Use standard Vietnamese with diacritics.
- If other `.vi.md` files exist nearby (same folder or sibling folders), look at one or two and reuse their wording for recurring terms.
- **If the file already exists, keep its translation as much as possible** (see *Updating existing files* below). Only re-translate the places whose Japanese source changed.

---

## Updating existing files

The `.ja.md` source is often edited after the outputs were first generated, and the outputs may also have been corrected by hand. Never regenerate an existing `.vi.md` or `.furigana.md` from scratch.

1. Find what changed in the source:
   - If the source is tracked by git, use `git diff HEAD -- <name>.ja.md` (and `git log -p` on it if the outputs were generated at an older commit) to see the changed paragraphs.
   - Otherwise, compare the source paragraph by paragraph with the existing `.furigana.md` after stripping ruby (remove `<rt>…</rt>` and the `<ruby>`/`</ruby>` tags); a paragraph whose plain text differs has changed.
2. `<name>.furigana.md`:
   - Unchanged paragraphs: keep the existing lines byte for byte.
   - Changed paragraphs: rebuild the text from the new source, but reuse the old ruby for every kanji word that still appears (same base text → same reading). Only add new ruby for new kanji words.
   - Added paragraphs: write new ruby. Removed paragraphs: delete them.
   - Do not "fix" existing readings unless they are clearly wrong; if one seems wrong, mention it to the user instead of silently changing it.
3. `<name>.vi.md`:
   - Paragraphs align one to one with the source. Unchanged source paragraphs: keep the existing Vietnamese text exactly.
   - Changed paragraphs: edit the existing Vietnamese minimally so it matches the new meaning, keeping the old wording where it still fits. Added paragraphs: translate. Removed paragraphs: delete.
   - If paragraph alignment between the source and the old translation is broken (e.g. different paragraph counts before any change), align by meaning and tell the user.
4. Report to the user which paragraphs were updated in each file.

## Workflow

1. Read the source `.ja.md` file given as the parameter. If no path is given, ask which `.ja.md` file to process. If the user asks for only part of the work (e.g. only furigana, only the translation, only the HTML), do only that part.
2. Read the project rules (see *Project rules first*).
3. Split into paragraphs (non-empty lines / blocks).
4. Write `<name>.vi.md` — new translation if the file does not exist, otherwise an incremental update as above.
5. Write `<name>.furigana.md` — new file if it does not exist, otherwise an incremental update as above.
6. Run `furigana_html.py` to build `<name>.furigana.html` from `<name>.furigana.md` (always regenerate).
7. Do any follow-up steps the project rules ask for (e.g. updating a status table).

## Notes

- Furigana accuracy matters — double-check readings for compound kanji words, and for words whose reading depends on context.
