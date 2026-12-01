"""Lưu số liệu từng buổi モーニングセミナー vào CSV và tạo ＭＳ状況報告 theo tháng.

  python ms_counting.py save   <csv> "<row>"     # row = dòng `csv` do script JS của skill trả về
  python ms_counting.py report <csv> <YYYY/MM>

CSV chỉ chứa con số (không có tên người). Mỗi 開催日 một dòng; save lại cùng ngày thì ghi đè.
"""
import csv
import sys
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

COLS = [
    "開催日",
    "MS総数_社", "MS総数_人", "MS自単会_社", "MS自単会_人", "MS他単会_社", "MS他単会_人",
    "MS非会員_社", "MS非会員_人", "MS女性_社", "MS女性_人",
    "朝礼総数_社", "朝礼総数_人", "朝礼自単会_社", "朝礼自単会_人", "朝礼その他_人",
    "朝食会_人", "役員_人",
    "取得日時",
]
N_VALUES = len(COLS) - 2  # số cột số liệu, không tính 開催日 và 取得日時


def load(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {r["開催日"]: r for r in csv.DictReader(f)}


def store(path: Path, rows: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for d in sorted(rows):
            w.writerow(rows[d])


def save(path: Path, row: str) -> None:
    parts = [p.strip() for p in row.split(",")]
    if len(parts) != N_VALUES + 1:
        sys.exit(f"cần {N_VALUES + 1} ô (開催日 + {N_VALUES} số), nhận được {len(parts)}")
    date = datetime.strptime(parts[0], "%Y/%m/%d").strftime("%Y/%m/%d")
    values = [str(int(p)) for p in parts[1:]]
    rows = load(path)
    old = rows.get(date)
    new = dict(zip(COLS, [date, *values, datetime.now().strftime("%Y-%m-%d %H:%M")]))
    rows[date] = new
    store(path, rows)
    if old is None:
        print(f"saved {date} (mới)")
    else:
        diff = [f"{c}: {old.get(c, '')}→{new[c]}" for c in COLS[1:-1] if old.get(c, "") != new[c]]
        print(f"saved {date} (ghi đè; " + ("thay đổi: " + ", ".join(diff) if diff else "không đổi") + ")")


def rnd(x: Decimal) -> int:
    return int(x.quantize(Decimal("1"), rounding=ROUND_HALF_UP))  # 四捨五入


def report(path: Path, ym: str) -> None:
    y, m = (int(x) for x in ym.replace("-", "/").split("/")[:2])
    prefix = f"{y:04d}/{m:02d}/"
    rows = [r for d, r in sorted(load(path).items()) if d.startswith(prefix)]
    if not rows:
        sys.exit(f"chưa có dữ liệu cho {prefix[:-1]} trong {path}")
    n = len(rows)
    avg = lambda c: Decimal(sum(int(r[c]) for r in rows)) / n  # noqa: E731
    line = lambda sha, hito: f"平均 {rnd(avg(sha))}社 {rnd(avg(hito))}名"  # noqa: E731
    print(f"ＭＳ状況報告 ({m}月実績)")
    print("● 全体")
    print("　◆ MS朝礼 " + line("朝礼総数_社", "朝礼総数_人"))
    print("　◆ MS " + line("MS総数_社", "MS総数_人"))
    print("● 自単会")
    print("　◆ MS朝礼 " + line("朝礼自単会_社", "朝礼自単会_人"))
    print("　◆ MS " + line("MS自単会_社", "MS自単会_人"))
    print()
    print(f"--- 内訳（{n}回: " + ", ".join(r["開催日"][5:] for r in rows) + "）---")
    for label, sha, hito in [
        ("全体 MS朝礼", "朝礼総数_社", "朝礼総数_人"), ("全体 MS", "MS総数_社", "MS総数_人"),
        ("自単会 MS朝礼", "朝礼自単会_社", "朝礼自単会_人"), ("自単会 MS", "MS自単会_社", "MS自単会_人"),
    ]:
        print(f"{label}: 社 " + "/".join(r[sha] for r in rows) + f" = {avg(sha):.2f}"
              + "、名 " + "/".join(r[hito] for r in rows) + f" = {avg(hito):.2f}")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("save", "report"):
        sys.exit(__doc__)
    (save if sys.argv[1] == "save" else report)(Path(sys.argv[2]), sys.argv[3])
