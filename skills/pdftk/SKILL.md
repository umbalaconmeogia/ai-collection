---
name: pdftk
description: Xử lý file PDF bằng lệnh pdftk có sẵn trong máy — quay trang, trích/ghép trang thành file mới, ghép nhiều file, chèn file vào file, trộn trang lẻ/chẵn từ 2 bản scan, tách từng trang. Dùng skill này BẤT CỨ KHI NÀO user muốn thao tác trên trang của file PDF ("quay trang cuối 90 độ", "ghép trang 1, 2, 6 thành ForViet.pdf", "lấy trang 1-3, 5-7, 9-cuối", "nối 3 file pdf", "chèn file B sau trang 3 của file A", "trộn bản scan mặt trước / mặt sau"), hoặc gõ /pdftk.
argument-hint: "<file.pdf> <thao tác, vd: quay trang cuối 90 độ>"
---

# /pdftk — xử lý trang PDF bằng pdftk

`pdftk` (2.02) có sẵn trong PATH, gọi thẳng `pdftk`, không cần đường dẫn.
Chạy qua Bash. Tên file/thư mục tiếng Nhật, tiếng Việt chạy bình thường; luôn để đường dẫn trong `"..."`.

## Quy tắc bắt buộc

1. **Xem số trang trước** khi chạy lệnh có số trang, để đổi "trang cuối", "đến cuối" thành số thật
   và báo lỗi sớm nếu user nói trang không tồn tại:
   ```bash
   pdftk "in.pdf" dump_data | grep NumberOfPages
   ```
   pdftk báo lỗi và **không tạo file** nếu khoảng trang vượt quá số trang (vd `9-end` với file 8 trang).
   Khi đó dừng lại, nói cho user file có bao nhiêu trang và hỏi lại — không tự đoán.

2. **Sửa trực tiếp trên file gốc** (output trùng tên input) → luôn backup trước:
   - Backup tên `<tên file bỏ .pdf>.backup.pdf`, cùng thư mục. Vd `20261103.AmuzaJapanLetter.pdf`
     → `20261103.AmuzaJapanLetter.backup.pdf`.
   - Có backup cũ thì **ghi đè**, không giữ nhiều phiên bản.
   - pdftk không ghi đè được chính file input, nên dùng backup làm input:
     ```bash
     cp -f "dir/name.pdf" "dir/name.backup.pdf" && pdftk "dir/name.backup.pdf" <thao tác> output "dir/name.pdf"
     ```
     `&&` bảo đảm không đụng file gốc nếu copy lỗi.
   - Nhiều thao tác liên tiếp trên cùng file: mỗi lần lại backup (backup = trạng thái ngay trước lần sửa cuối).

3. **Tạo file mới** (vd `ForViet.pdf`) → không cần backup. Mặc định lưu **cùng thư mục với file nguồn**
   trừ khi user chỉ định chỗ khác. Nếu file đích đã tồn tại thì vẫn ghi đè, nhưng nói rõ trong câu trả lời.

4. Lỗi `Failed to open output file` khi ghi đè file gốc = file đang mở trong viewer (thường là Adobe Acrobat
   khóa file). Kiểm tra: `Get-Process | Where-Object { $_.MainWindowTitle -like '*<tên file>*' }` (PowerShell).
   Báo user đóng file rồi chạy lại; không tự kill tiến trình. Backup đã copy thì vẫn còn, chạy lại sẽ ghi đè.

5. Sau khi chạy, kiểm tra nhanh kết quả (`dump_data | grep -E "NumberOfPages|PageMediaRotation"`)
   rồi báo user ngắn gọn: file nào được tạo/sửa, bao nhiêu trang, backup ở đâu.

## Cú pháp khoảng trang

| Viết | Nghĩa |
|---|---|
| `1 2 6` | trang 1, 2, 6 (theo đúng thứ tự viết — có thể đảo, lặp) |
| `1-3` | trang 1 đến 3 |
| `9-end` | trang 9 đến cuối |
| `end` hoặc `r1` | trang cuối; `r2` = trang áp chót, `r3`… |
| `end-1` | toàn bộ, thứ tự ngược |
| `1-endodd` / `1-endeven` | chỉ trang lẻ / chẵn trong khoảng |
| `A2-10` | trang 2–10 của file có handle `A` (khi có nhiều file input) |

Hướng quay gắn ngay sau trang/khoảng (không có dấu cách):

| Hậu tố | Nghĩa | Loại |
|---|---|---|
| `right` | +90° theo chiều kim đồng hồ | **tương đối** (cộng vào góc hiện có) |
| `left` | +90° ngược chiều kim đồng hồ | tương đối |
| `down` | +180° | tương đối |
| `east` / `south` / `west` / `north` | đặt góc tuyệt đối 90° / 180° / 270° / 0° | tuyệt đối |

**Mặc định khi user nói "quay 90 độ"**: dùng `right` (clockwise, cộng thêm 90° vào góc đang có).
"Quay ngược chiều" → `left`. Chỉ dùng `east`/`west`… khi user muốn đặt về một hướng cố định
(vd "trả về thẳng đứng" → `north`).

## Mẫu lệnh

### Quay trang (giữ nguyên các trang khác, sửa trên file gốc)
`rotate` chỉ quay các trang được chỉ định, giữ nguyên thứ tự và các trang còn lại.

```bash
# Quay trang cuối 90° clockwise
cp -f "dir/name.pdf" "dir/name.backup.pdf" && pdftk "dir/name.backup.pdf" rotate r1right output "dir/name.pdf"
# Quay trang 3 và trang 5-6 ngược chiều kim đồng hồ
cp -f "dir/name.pdf" "dir/name.backup.pdf" && pdftk "dir/name.backup.pdf" rotate 3left 5-6left output "dir/name.pdf"
# Quay toàn bộ 180°
cp -f "dir/name.pdf" "dir/name.backup.pdf" && pdftk "dir/name.backup.pdf" rotate 1-enddown output "dir/name.pdf"
```

### Trích / ghép trang của một file thành file mới
`cat` chỉ lấy đúng các trang liệt kê, theo thứ tự liệt kê.

```bash
# Ghép trang 1, 2, 6 thành ForViet.pdf
pdftk "dir/name.pdf" cat 1 2 6 output "dir/ForViet.pdf"
# Ghép trang 1-3, 5-7, 9-cuối thành output.pdf
pdftk "dir/name.pdf" cat 1-3 5-7 9-end output "dir/output.pdf"
# Lấy trang 2-10
pdftk "dir/name.pdf" cat 2-10 output "dir/02_10_name.pdf"
# Vừa trích vừa quay: trang 1, trang 2 quay phải
pdftk "dir/name.pdf" cat 1 2right output "dir/out.pdf"
```

### Xóa trang khỏi file gốc
Không có lệnh "xóa"; dùng `cat` với các trang còn giữ. Vd xóa trang 4 của file 8 trang:
```bash
cp -f "dir/name.pdf" "dir/name.backup.pdf" && pdftk "dir/name.backup.pdf" cat 1-3 5-end output "dir/name.pdf"
```

### Nối nhiều file
```bash
pdftk "file1.pdf" "file2.pdf" "file3.pdf" output "all.pdf"
```

### Lấy vài trang từ nhiều file
Đặt handle (chữ in hoa) cho từng file:
```bash
pdftk A="file1.pdf" B="file2.pdf" C="file3.pdf" cat A1-2 B1-2 C1-2 output "combine.pdf"
```

### Chèn cả file B vào sau trang 3 của file A
```bash
pdftk A="file1.pdf" B="file2.pdf" cat A1-3 B A4-end output "all.pdf"
```

### Trộn 2 bản scan: FileA = trang lẻ, FileB = trang chẵn
```bash
pdftk A="FileA.pdf" B="FileB.pdf" shuffle A B output "combine.pdf"
# FileB scan bằng cách lật cả xấp → thứ tự ngược
pdftk A="FileA.pdf" B="FileB.pdf" shuffle A Bend-1 output "combine.pdf"
```

### Tách mỗi trang thành một file
```bash
pdftk "dir/name.pdf" burst output "dir/name_%02d.pdf"
```
`burst` sinh thêm `doc_data.txt` ở thư mục đang đứng — xóa đi nếu không cần.
