---
name: trans-md
description: Translate Markdown documents (README, docs, .md files) into multiple languages, creating language-suffixed variants (e.g. README.ja.md) with a language switcher nav bar, including mapping back to a base file (reverse translation). Use whenever the user runs /trans-md, or asks to translate a README or .md file, create multilingual/localized versions of Markdown docs, add a language switcher, or "dịch file .md / README sang tiếng Anh, tiếng Nhật...".
argument-hint: "<source-lang> <target-lang|base>... [path.md]"
---
# `trans-md` Skill

This skill allows Claude to translate one or more Markdown files from a source language to one or more target languages while managing filenames and creating a language switcher navigation bar.

## Trigger

This skill is triggered when:

1. The user starts a request with the `/trans-md` command.
2. The user requests to translate a Markdown document and create language variants or update the base file.

## Command Syntax

```
/trans-md <source-lang> <target-lang-1> [<target-lang-2> ...] [<path-to-file.md>]
```

- `<source-lang>`: Source language code (e.g., `vi`, `en`).
- `<target-lang>`: Target language code (e.g., `ja`, `en`) OR the special keyword **`base`**.
- `<path-to-file.md>`: (Optional) Path to file. Defaults to `README.md` if omitted.

### Special Keyword `base`

The keyword `base` is used to translate back to the "original" or "default" file (the one without a language suffix).

- If the input is `mydoc.vi.md` and the target is `base`, the output will be `mydoc.md`.
- The content will be translated into the project's primary language (see below).

### Determining the Primary Language

The primary language is the language of the base file (`[Name].md`, no suffix). Resolve it in this order:

1. If `[Name].md` already exists, use the language its content is written in.
2. Otherwise, if the user states the primary language, use that.
3. Otherwise, default to English (`en`).

## Workflow

1. **Argument Parsing**:

   - Identify the source file and source language.
   - Iterate through target languages. If `base` is requested, resolve the target filename by stripping the language suffix from the source filename (e.g., `.vi.md` -> `.md`).
2. **Translation**:

   - Translate content into each target language.
   - **Preservation**: Strictly maintain Markdown structure, including tables, lists, and **code blocks**. Do NOT translate content inside code fences (```) unless explicitly requested.
   - **Terminology**: Keep standard technical terms in English if commonly used in the local developer community (e.g., JavaScript, API).
3. **File Writing**:

   - For language codes (e.g., `ja`): `[Name].[code].md`.
   - **Primary Language Exception**: If a target language matches the project's primary language (default: `en`), use the base filename `[Name].md` instead of adding a suffix.
   - For `base` keyword: `[Name].md`.
   - Write files to the same directory as the source.
4. **Language Nav (Language Switcher)**:

   - Insert a navigation line at the top of each file (after Front Matter).
   - Format (primary language `en`): `[English](README.md) | [Tiếng Việt](README.vi.md) | [日本語](README.ja.md)`
   - Label each link with the language's native name, and use the same link order in every file.
   - If a nav line already exists at the top of a file, replace it instead of adding a second one.
   - **De-duplication**: Ensure that each unique file is linked only once. If the primary language is mapped to `README.md`, do not create a separate `[English](README.en.md)` link or file.
   - Ensure the `base` file and all variants are updated to include links to all currently generated versions.
5. **Internal Link Update**:

   - Update internal links to other `.md` files to point to their corresponding language versions if they exist.

## Important Notes

- Maintain the original document's tone and formatting.
- Do not break URLs or image links.
- Summarize the final list of created or updated files.
