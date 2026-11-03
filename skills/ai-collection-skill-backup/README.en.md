[Tiếng Việt](README.md) | [English](README.en.md) | [日本語](README.ja.md)

# ai-collection-skill-backup — back up global skills to ai-collection

Copies Claude Code global skills (`~/.claude/skills/<name>/`) to a backup directory — usually
`ai-collection/skills` — so they can be pushed to git. `*.env` files are not copied.

Created on 2026-11-03.

> **Two different files:** `SKILL.md` contains instructions for Claude to read and follow.
> `README.md` (this file and its translations) is a note for you — installation, configuration, design reasons.
> To change the skill's behavior, edit `SKILL.md` or `scripts/backup.py`, not this file.

## Installation

1. Copy the `ai-collection-skill-backup/` directory to `~/.claude/skills/`.
2. Copy `ai-collection-skill-backup.env.example` to `ai-collection-skill-backup.env`
   (in the same directory), then fill in the values:

   ```env
   SKILL_BACKUP_DIR=D:\data\projects.it\openSource\ai-collection\skills
   SKILL_BACKUP_LIST="
   ai-collection-skill-backup
   engfix
   rinri-kaikin
   trans-md
   # pdftk
   "
   ```

| Parameter | Meaning |
|---|---|
| `SKILL_BACKUP_DIR` | Backup directory. Must already exist; each skill becomes a subdirectory inside it. |
| `SKILL_BACKUP_LIST` | Names of the skills to back up. `*` = every skill that has a `SKILL.md`. |

How to write `SKILL_BACKUP_LIST`:

- **Multiple lines** (recommended when the list is long): wrap it in double quotes `"..."`, one name per line.
  Keep it in alphabetical order so names are easy to find, and git diff shows exactly the added/removed lines.
- **Single line**: `SKILL_BACKUP_LIST=engfix,trans-md` — still works.
- Commas and line breaks can be mixed.
- `#` to end of line is a comment: `# pdftk` to skip a skill temporarily without deleting its name,
  or `engfix  # English correction` to add a note.

The `.env` file is per-machine configuration, so it is not backed up; the `.env.example` file is.

## Usage

In Claude Code, type `/ai-collection-skill-backup`, or say "back up the engfix skill". Or run it directly:

```bash
python ~/.claude/skills/ai-collection-skill-backup/scripts/backup.py
```

| Command | Effect |
|---|---|
| `backup.py` | Back up the skills in `SKILL_BACKUP_LIST` |
| `backup.py engfix pdftk` | Back up only the named skills, ignoring `SKILL_BACKUP_LIST` |
| `backup.py --dry-run` | Only print the list of files to be copied, without copying |

After running, check the changes in the backup repo and commit them yourself:

```bash
git -C D:/data/projects.it/openSource/ai-collection status --short
```

## Copy rules

- `~/.claude/skills/<name>/` → `<SKILL_BACKUP_DIR>/<name>/`, overwriting files with the same name.
- **`*.env` is not copied** — it usually contains API keys and machine-specific paths. `*.env.example` is still copied.
- `__pycache__/` and `*.pyc` are skipped.
- Directories without a `SKILL.md` are skipped and reported as `[BỎ QUA]` (skipped).
- With `*`, `.trash/` and `synced/` are excluded — they are Claude Code's own directories, not skills.

## Intentionally not done

**Files in the backup are never deleted.** Files deleted or renamed in the original skill stay in the backup
and are only listed with a `!` mark:

```
    ! chỉ còn trong backup: SamplePrompt.md
```

(The line means "only in backup".)

Reason: the backup directory may contain files you added there by hand (a repo-specific README, examples…).
An automatic mirror would delete them. When you see a `!`, delete the file yourself if it really is junk.

**No automatic commit/push.** The backup only writes files; what to commit and how to word the message is up to you.

## Technical notes

- The script forces stdout to UTF-8 — the Japanese Windows console defaults to cp932, so printing Vietnamese
  would fail with `UnicodeEncodeError`.
- Exit code is 1 when any skill is skipped (misspelled name, missing `SKILL.md`).

## Structure

```
ai-collection-skill-backup/
├── SKILL.md                                <- instructions for Claude
├── README.md                               <- note for you (Vietnamese)
├── README.en.md, README.ja.md              <- English and Japanese translations
├── ai-collection-skill-backup.env.example  <- configuration template
├── ai-collection-skill-backup.env          <- created by you, not backed up
└── scripts/
    └── backup.py                           <- copy script
```
