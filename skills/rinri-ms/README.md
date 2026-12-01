# rinri-ms — thống kê một buổi モーニングセミナー từ memberapp

Thống kê một buổi モーニングセミナー của さいたま市見沼区倫理法人会 theo ngày chỉ định (mặc định hôm nay),
đọc trực tiếp từ trang memberapp (参加者情報参照・登録):

- số người tham gia
- số người đăng ký MS朝礼
- số người đăng ký 朝食会
- số người là 役員 (có 役職)

mỗi mục kèm phân tách 自単会 / 他単会 / 非会員.

## Cách dùng

Trong Claude Code: `/rinri-ms` (hôm nay) hoặc `/rinri-ms 2026/11/04`.

Claude dùng built-in browser. Nếu chưa đăng nhập, Claude mở trang サインイン và nhờ user tự đăng nhập
(Claude không nhập mật khẩu). Chỉ đọc — không ghi gì lên trang.

## Tham chiếu

- `~/.batsg-connections/connections/rinrihoujinkai/memberapp/` — thông tin kết nối và quy trình đọc dữ liệu.
- `~/.batsg-connections-secrets/connections/rinrihoujinkai/memberapp/.env` — URL và tài khoản.

## Cấu trúc

- `SKILL.md` — hướng dẫn cho Claude khi skill được kích hoạt (bao gồm các đoạn JavaScript đọc trang)
- `README.md` — file này
