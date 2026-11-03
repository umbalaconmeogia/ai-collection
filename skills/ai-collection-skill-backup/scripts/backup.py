"""Backup các global skill (~/.claude/skills/<name>) vào thư mục backup.

Cấu hình đọc từ ai-collection-skill-backup.env (cùng cấp SKILL.md):
    SKILL_BACKUP_DIR   thư mục chứa backup
    SKILL_BACKUP_LIST  danh sách tên skill, cách nhau bởi dấu phẩy hoặc xuống dòng
                       (nhiều dòng thì bọc trong ngoặc kép); "*" = mọi skill

Luật: không copy file *.env (file *.env.example vẫn được copy).

Dùng:
    python backup.py                 # backup theo SKILL_BACKUP_LIST
    python backup.py engfix pdftk    # chỉ backup các skill nêu tên (bỏ qua LIST)
    python backup.py --dry-run       # chỉ in ra, không copy
"""
import shutil
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SKILLS_ROOT = SKILL_DIR.parent
ENV_FILE = SKILL_DIR / "ai-collection-skill-backup.env"
# Thư mục trong ~/.claude/skills không phải skill người dùng.
NON_SKILL_DIRS = {".trash", "synced"}
IGNORE_DIRS = {"__pycache__"}


def load_env(path):
    if not path.is_file():
        sys.exit(f"Không thấy file cấu hình: {path}\n"
                 f"Copy {path.name}.example thành {path.name} rồi điền giá trị.")
    env = {}
    lines = iter(path.read_text(encoding="utf-8-sig").splitlines())
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        quote = value[:1]
        if quote in ('"', "'"):
            # Giá trị trong ngoặc được phép kéo dài nhiều dòng tới ngoặc đóng.
            value = value[1:]
            while not value.rstrip().endswith(quote):
                nxt = next(lines, None)
                if nxt is None:
                    sys.exit(f"{path.name}: {key.strip()} thiếu ngoặc đóng {quote}")
                value += "\n" + nxt
            value = value.rstrip()[:-1]
        env[key.strip()] = value
    return env


def parse_list(spec):
    """Tên skill cách nhau bởi dấu phẩy hoặc xuống dòng; '#' tới cuối dòng là chú thích."""
    names = []
    for line in spec.splitlines():
        line = line.split("#", 1)[0]
        names += [n.strip() for n in line.split(",") if n.strip()]
    return names


def is_skipped(path):
    return path.name.endswith(".env") or path.suffix == ".pyc"


def list_files(src):
    """Các file sẽ backup, đường dẫn tương đối tính từ src."""
    for p in sorted(src.rglob("*")):
        rel = p.relative_to(src)
        if any(part in IGNORE_DIRS for part in rel.parts):
            continue
        if p.is_file() and not is_skipped(p):
            yield rel


def backup_skill(name, backup_dir, dry_run):
    src = SKILLS_ROOT / name
    if not (src / "SKILL.md").is_file():
        print(f"[BỎ QUA] {name}: không có {src / 'SKILL.md'}")
        return False
    dst = backup_dir / name
    files = list(list_files(src))
    print(f"[{'DRY' if dry_run else 'OK'}] {name}: {len(files)} file -> {dst}")
    for rel in files:
        print(f"    {rel.as_posix()}")
        if not dry_run:
            (dst / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src / rel, dst / rel)

    # File có trong backup nhưng không còn trong skill gốc: chỉ báo, không xoá.
    if dst.is_dir():
        current = set(files)
        stale = [p.relative_to(dst) for p in dst.rglob("*")
                 if p.is_file() and p.relative_to(dst) not in current
                 and not is_skipped(p)]
        for rel in sorted(stale):
            print(f"    ! chỉ còn trong backup: {rel.as_posix()}")
    return True


def main(argv):
    # Console Windows tiếng Nhật mặc định cp932, không in được tiếng Việt.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    dry_run = "--dry-run" in argv
    names = [a for a in argv if not a.startswith("--")]

    env = load_env(ENV_FILE)
    backup_dir = env.get("SKILL_BACKUP_DIR")
    if not backup_dir:
        sys.exit(f"Thiếu SKILL_BACKUP_DIR trong {ENV_FILE}")
    backup_dir = Path(backup_dir).expanduser()
    if not backup_dir.is_dir():
        sys.exit(f"Thư mục backup không tồn tại: {backup_dir}")

    if not names:
        names = parse_list(env.get("SKILL_BACKUP_LIST", ""))
        if not names:
            sys.exit(f"Thiếu SKILL_BACKUP_LIST trong {ENV_FILE}")
    if names == ["*"]:
        names = sorted(p.name for p in SKILLS_ROOT.iterdir()
                       if p.is_dir() and p.name not in NON_SKILL_DIRS
                       and (p / "SKILL.md").is_file())

    ok = sum(backup_skill(n, backup_dir, dry_run) for n in names)
    print(f"\nĐã backup {ok}/{len(names)} skill vào {backup_dir}"
          + (" (dry-run, chưa copy)" if dry_run else ""))
    return 0 if ok == len(names) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
