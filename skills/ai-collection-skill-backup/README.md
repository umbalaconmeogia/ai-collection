[Tiếng Việt](README.md) | [English](README.en.md) | [日本語](README.ja.md)

# ai-collection-skill-backup — backup global skill vào ai-collection

Copy các global skill của Claude Code (`~/.claude/skills/<name>/`) vào thư mục backup — thường là
`ai-collection/skills` — để đưa lên git. Không copy file `*.env`.

Tạo ngày 2026-11-03.

> **Phân biệt hai file:** `SKILL.md` là chỉ thị cho Claude đọc và thi hành.
> `README.md` (file này) là ghi chú cho bạn — cách cài, cấu hình, lý do thiết kế.
> Sửa hành vi của skill thì sửa `SKILL.md` hoặc `scripts/backup.py`, không phải file này.

## Cài đặt

1. Copy thư mục `ai-collection-skill-backup/` vào `~/.claude/skills/`.
2. Copy `ai-collection-skill-backup.env.example` thành `ai-collection-skill-backup.env`
   (cùng thư mục), rồi điền giá trị:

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

| Tham số | Ý nghĩa |
|---|---|
| `SKILL_BACKUP_DIR` | Thư mục chứa backup. Phải tồn tại sẵn; mỗi skill thành một thư mục con trong đây. |
| `SKILL_BACKUP_LIST` | Tên các skill cần backup. `*` = mọi skill có `SKILL.md`. |

Cách viết `SKILL_BACKUP_LIST`:

- **Nhiều dòng** (nên dùng khi danh sách dài): bọc trong ngoặc kép `"..."`, mỗi dòng một tên.
  Sắp theo ABC cho dễ tìm, và git diff chỉ hiện đúng dòng thêm/bớt.
- **Một dòng**: `SKILL_BACKUP_LIST=engfix,trans-md` — vẫn dùng được.
- Dấu phẩy và xuống dòng dùng lẫn được.
- `#` tới cuối dòng là chú thích: `# pdftk` để tạm bỏ một skill mà không xoá tên,
  hoặc `engfix  # sửa tiếng Anh` để ghi chú.

File `.env` là cấu hình theo máy nên không được backup; file `.env.example` thì có.

## Cách dùng

Trong Claude Code gõ `/ai-collection-skill-backup`, hoặc nói "backup skill engfix". Hoặc chạy trực tiếp:

```bash
python ~/.claude/skills/ai-collection-skill-backup/scripts/backup.py
```

| Lệnh | Tác dụng |
|---|---|
| `backup.py` | Backup các skill trong `SKILL_BACKUP_LIST` |
| `backup.py engfix pdftk` | Chỉ backup các skill nêu tên, bỏ qua `SKILL_BACKUP_LIST` |
| `backup.py --dry-run` | Chỉ in danh sách file sẽ copy, không copy |

Sau khi chạy, vào repo backup xem thay đổi rồi tự commit:

```bash
git -C D:/data/projects.it/openSource/ai-collection status --short
```

## Quy tắc copy

- `~/.claude/skills/<name>/` → `<SKILL_BACKUP_DIR>/<name>/`, ghi đè file trùng tên.
- **Không copy `*.env`** — thường chứa API key, đường dẫn riêng của máy. `*.env.example` vẫn copy.
- Bỏ `__pycache__/` và `*.pyc`.
- Thư mục không có `SKILL.md` thì bỏ qua và báo `[BỎ QUA]`.
- Với `*`, không tính `.trash/` và `synced/` — đó là thư mục của Claude Code, không phải skill.

## Cố tình không làm

**Không xoá file trong backup.** File đã xoá hoặc đổi tên ở skill gốc vẫn nằm lại trong backup,
chỉ được liệt kê với dấu `!`:

```
    ! chỉ còn trong backup: SamplePrompt.md
```

Lý do: thư mục backup có thể chứa file bạn thêm tay ở đó (README riêng cho repo, ví dụ…).
Mirror tự động sẽ xoá mất những file này. Thấy dấu `!` thì tự xoá nếu đúng là rác.

**Không tự commit/push.** Backup chỉ ghi file; commit gì, viết message ra sao là việc của bạn.

## Ghi chú kỹ thuật

- Script tự ép stdout sang UTF-8 — console Windows tiếng Nhật mặc định cp932, in tiếng Việt sẽ lỗi
  `UnicodeEncodeError`.
- Exit code 1 khi có skill bị bỏ qua (gõ sai tên, thiếu `SKILL.md`).

## Cấu trúc

```
ai-collection-skill-backup/
├── SKILL.md                                <- chỉ thị cho Claude
├── README.md                               <- ghi chú cho bạn (file này)
├── README.en.md, README.ja.md              <- bản dịch tiếng Anh, tiếng Nhật
├── ai-collection-skill-backup.env.example  <- mẫu cấu hình
├── ai-collection-skill-backup.env          <- bạn tự tạo, không được backup
└── scripts/
    └── backup.py                           <- script copy
```
