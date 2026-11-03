[Tiếng Việt](README.md) | [English](README.en.md) | [日本語](README.ja.md)

# ai-collection-skill-backup — グローバルSkillをai-collectionへバックアップ

Claude Codeのグローバル Skill（`~/.claude/skills/<name>/`）をバックアップ用ディレクトリ — 通常は
`ai-collection/skills` — にコピーし、gitに登録できるようにします。`*.env` ファイルはコピーしません。

作成日：2026-11-03

> **2つのファイルの違い：** `SKILL.md` はClaudeが読んで実行するための指示です。
> `README.md`（このファイルとその翻訳）はあなた向けのメモです — インストール、設定、設計の理由。
> Skillの動作を変えたいときは `SKILL.md` または `scripts/backup.py` を編集してください。このファイルではありません。

## インストール

1. `ai-collection-skill-backup/` ディレクトリを `~/.claude/skills/` にコピーします。
2. `ai-collection-skill-backup.env.example` を `ai-collection-skill-backup.env`
   （同じディレクトリ）としてコピーし、値を記入します：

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

| パラメータ | 意味 |
|---|---|
| `SKILL_BACKUP_DIR` | バックアップ先ディレクトリ。事前に存在している必要があります。各Skillはこの中のサブディレクトリになります。 |
| `SKILL_BACKUP_LIST` | バックアップするSkillの名前。`*` = `SKILL.md` を持つすべてのSkill。 |

`SKILL_BACKUP_LIST` の書き方：

- **複数行**（リストが長いときに推奨）：ダブルクォート `"..."` で囲み、1行に1つの名前を書きます。
  ABC順に並べると探しやすく、git diffにも追加・削除した行だけが表示されます。
- **1行**：`SKILL_BACKUP_LIST=engfix,trans-md` — こちらも引き続き使えます。
- カンマと改行は混在できます。
- `#` から行末まではコメントです：`# pdftk` で名前を消さずにSkillを一時的に外したり、
  `engfix  # 英語添削` のようにメモを書いたりできます。

`.env` ファイルはマシンごとの設定なのでバックアップされません。`.env.example` ファイルはバックアップされます。

## 使い方

Claude Codeで `/ai-collection-skill-backup` と入力するか、「engfix Skillをバックアップして」と伝えます。直接実行することもできます：

```bash
python ~/.claude/skills/ai-collection-skill-backup/scripts/backup.py
```

| コマンド | 動作 |
|---|---|
| `backup.py` | `SKILL_BACKUP_LIST` のSkillをバックアップ |
| `backup.py engfix pdftk` | 指定したSkillだけをバックアップ（`SKILL_BACKUP_LIST` は無視） |
| `backup.py --dry-run` | コピー対象のファイル一覧を表示するだけで、コピーはしない |

実行後、バックアップ先のリポジトリで変更を確認し、自分でコミットします：

```bash
git -C D:/data/projects.it/openSource/ai-collection status --short
```

## コピーのルール

- `~/.claude/skills/<name>/` → `<SKILL_BACKUP_DIR>/<name>/`。同名のファイルは上書きします。
- **`*.env` はコピーしません** — APIキーやマシン固有のパスを含むことが多いためです。`*.env.example` はコピーします。
- `__pycache__/` と `*.pyc` は除外します。
- `SKILL.md` のないディレクトリはスキップし、`[BỎ QUA]`（スキップ）と表示します。
- `*` の場合、`.trash/` と `synced/` は対象外です — これらはClaude Code自身のディレクトリで、Skillではありません。

## あえてしないこと

**バックアップ内のファイルは削除しません。** 元のSkillで削除・リネームされたファイルもバックアップには残り、
`!` 付きで一覧表示されるだけです：

```
    ! chỉ còn trong backup: SamplePrompt.md
```

（「バックアップにのみ存在」という意味です。）

理由：バックアップ先には、あなたが手動で追加したファイル（リポジトリ専用のREADME、サンプルなど）があるかもしれません。
自動ミラーではそれらが消えてしまいます。`!` を見たら、本当に不要なものであれば自分で削除してください。

**自動でcommit/pushしません。** バックアップはファイルを書き込むだけです。何をコミットし、どんなメッセージを書くかはあなたが決めます。

## 技術メモ

- スクリプトはstdoutを強制的にUTF-8にします — 日本語版Windowsのコンソールは既定でcp932のため、
  ベトナム語を表示すると `UnicodeEncodeError` になります。
- スキップされたSkillがある場合（名前の誤り、`SKILL.md` がない）、終了コードは1になります。

## 構成

```
ai-collection-skill-backup/
├── SKILL.md                                <- Claude向けの指示
├── README.md                               <- あなた向けのメモ（ベトナム語）
├── README.en.md, README.ja.md              <- 英語・日本語訳
├── ai-collection-skill-backup.env.example  <- 設定テンプレート
├── ai-collection-skill-backup.env          <- 自分で作成、バックアップされない
└── scripts/
    └── backup.py                           <- コピー用スクリプト
```
