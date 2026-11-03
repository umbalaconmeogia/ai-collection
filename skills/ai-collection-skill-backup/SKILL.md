---
name: ai-collection-skill-backup
description: Backup các global skill (thư mục trong ~/.claude/skills) vào thư mục backup (repo ai-collection), theo cấu hình trong file ai-collection-skill-backup.env. Không copy file *.env (file *.env.example vẫn được copy). Dùng skill này khi user muốn backup skill, sao lưu skill, đồng bộ skill sang ai-collection, cập nhật bản backup của skill, hoặc gõ /ai-collection-skill-backup.
---

# /ai-collection-skill-backup — backup global skill

## Cấu hình

File `~/.claude/skills/ai-collection-skill-backup/ai-collection-skill-backup.env`
(mẫu: `ai-collection-skill-backup.env.example`):

| Tham số | Ý nghĩa |
|---|---|
| `SKILL_BACKUP_DIR` | Thư mục chứa backup, vd `D:\data\projects.it\openSource\ai-collection\skills` |
| `SKILL_BACKUP_LIST` | Tên các skill cần backup, cách nhau bởi dấu phẩy hoặc xuống dòng (nhiều dòng thì bọc trong `"..."`); `#` là chú thích; `*` = mọi skill |

Nếu file `.env` chưa có, báo user tạo từ file `.env.example` — đừng tự đoán giá trị.

## Cách chạy

```bash
python ~/.claude/skills/ai-collection-skill-backup/scripts/backup.py
```

- Kèm tên skill (`backup.py engfix pdftk`) để chỉ backup các skill đó, bỏ qua `SKILL_BACKUP_LIST`.
  Dùng khi user nêu tên skill cụ thể.
- `--dry-run` để xem danh sách file sẽ copy mà không copy.

## Quy tắc (đã cài trong script)

- Copy `~/.claude/skills/<name>/` → `<SKILL_BACKUP_DIR>/<name>/`, ghi đè file trùng tên.
- **Không copy file `*.env`**; `*.env.example` vẫn copy. Cũng bỏ `__pycache__/`, `*.pyc`.
- Thư mục không có `SKILL.md` thì bỏ qua. `*` không tính `.trash/`, `synced/`.
- File chỉ còn trong backup (đã xoá/đổi tên ở skill gốc) **không bị xoá**, chỉ được liệt kê
  với dấu `!` — báo lại cho user để họ quyết định.

## Sau khi chạy

- Tóm tắt cho user: skill nào đã backup, skill nào bị bỏ qua, file nào chỉ còn trong backup.
- Thư mục backup thường là git repo: có thể chạy `git -C <SKILL_BACKUP_DIR> status --short`
  để cho user thấy thay đổi. **Không tự commit/push** trừ khi user yêu cầu.
