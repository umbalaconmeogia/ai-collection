---
name: rinri-ms
description: Thống kê một buổi モーニングセミナー (MS) của さいたま市見沼区倫理法人会 theo ngày chỉ định (mặc định là hôm nay), lấy trực tiếp từ trang memberapp (参加者情報参照・登録) — 参加社数 / 参加者数 của MS (総数, 自単会, 他単会, 非会員, 女性), của MS朝礼 (総数, 自単会, その他), số người 朝食会, số người là 役員 (có 役職); khi được hỏi thì liệt kê tên người đăng ký 朝食会 / MS朝礼. Mỗi lần chạy lưu số liệu của buổi vào ms-counting.csv; khi tham số là tháng (YYYY/MM) thì tạo ＭＳ状況報告 (trung bình 社数 / 名 của MS và MS朝礼, 全体 và 自単会, trong tháng). Chỉ đọc, không ghi gì lên trang. Dùng skill này khi user hỏi số người tham gia MS hôm nay / ngày X, số người MS朝礼, 朝食会, 役員 của một buổi MS, danh sách ai đăng ký 朝食会 / MS朝礼, ＭＳ状況報告 / 月実績 / trung bình MS của một tháng, hoặc gõ /rinri-ms.
argument-hint: "[YYYY/MM/DD | YYYY/MM] (mặc định: hôm nay)"
---

# /rinri-ms — thống kê một buổi モーニングセミナー từ memberapp

## Tham số

- **Ngày** (tuỳ chọn): `2026/11/04`, `2026-11-04`, `20261104`, `11/4` (năm hiện tại)...
  Không chỉ định → **hôm nay**. Chuẩn hoá thành `YYYY/MM/DD`.
- **Tháng** (`2026/11`, `2026-11`, `202611`, `11月`): không có ngày → **chế độ tháng**, tạo ＭＳ状況報告
  (trung bình các buổi trong tháng) — xem mục "Chế độ tháng" bên dưới.

Mỗi lần chạy theo ngày đều **lưu số liệu của buổi** vào
`my-ai-brain-files/associations/rinri-houjinkai/minurin/ms-counting/ms-counting.csv` (bước 5).

## Tài liệu tham chiếu

Kết nối và quy trình chi tiết (id của các phần tử, cách đọc dữ liệu) nằm trong repo
`~/.batsg-connections`:

- `connections/rinrihoujinkai/memberapp/README.md` — URL, biến môi trường, quy tắc **read-only**.
- `connections/rinrihoujinkai/memberapp/monthly-ms-participants.md` — quy trình đọc danh sách.

URL lấy từ `~/.batsg-connections-secrets/connections/rinrihoujinkai/memberapp/.env`
(`URL_LOGIN`, `URL_SEMINAR_PARTICIPANTS`).

## ⚠️ Read-only

Không bấm 更新, 新規登録, 登録, 編集, 日付変更, icon thùng rác, icon tìm 講師, nút 参加/不参加,
không đổi 自動更新. Dữ liệu chi tiết đã có sẵn trong HTML của trang chi tiết — không cần vào chế độ 編集.

## Các bước (dùng built-in browser `mcp__Claude_Browser__*`)

1. **Đăng nhập.** Mở `URL_SEMINAR_PARTICIPANTS`. Nếu bị chuyển về `/pca/login` (tab title サインイン):
   Claude **không được tự nhập mật khẩu** vào browser. Mở `URL_LOGIN`, cho hiện khung Browser
   (`mcp__ccd_view__show_pane` với `pane: "preview"` — tool này có thể là deferred: load bằng ToolSearch `select:mcp__ccd_view__show_pane` rồi **phải gọi**, đừng bỏ qua), nhờ user đăng nhập (tài khoản/mật khẩu là
   `LOGIN_ACCOUNT` / `LOGIN_PASSWORD` trong `.env`), rồi kết thúc lượt và chờ user báo đã đăng nhập.
   Đăng nhập ở Chrome của user không dùng chung với built-in browser.
2. **Tìm buổi MS của ngày đó** — chạy bằng `javascript_tool` trên trang `/pca/enrolleeregref`
   (thay `D` bằng ngày):

   ```js
   const D = '2026/11/04';
   document.getElementById('seminorType').value = '00001';   // モーニングセミナー
   document.getElementById('startDate').value = D;
   document.getElementById('endDate').value = D;
   document.getElementById('searchBtn').click();               // 検索 (chỉ là tìm kiếm)
   await new Promise(r => setTimeout(r, 1500));
   for (let i = 0; i < 20 && !document.querySelector('tr[id^=seminorhist_]'); i++)
     await new Promise(r => setTimeout(r, 500));
   const row = [...document.querySelectorAll('tr[id^=seminorhist_]')]
     .find(t => t.querySelector('td[id^=date_]')?.getAttribute('value') === D);
   row ? (row.click(), 'opened ' + D) : 'no seminar on ' + D;
   ```

   Không có dòng nào → báo user ngày đó không có モーニングセミナー (MS thường là thứ Tư), dừng lại.
   法人会名 mặc định là さいたま市見沼区倫理法人会, 都道府県 là 埼玉県 — không cần đổi.
3. **Đọc trang chi tiết** (`/pca/enrolleeregrefchild`) — chạy:

   ```js
   for (let i = 0; i < 20 && !document.querySelector('#updatepList'); i++)
     await new Promise(r => setTimeout(r, 500));
   await new Promise(r => setTimeout(r, 800));
   const v = (c, id) => { const e = c.querySelector('#' + id); return e ? e.value : ''; };
   const KUBUN = { '0': '自単会', '1': '他単会', '2': '非会員' };
   const norm = s => s.replace(/[\s　]/g, '');
   const ppl = [...document.querySelectorAll('#updatepList .js-member-info')].map((c, i) => ({
     kubun: KUBUN[v(c, 'updateKaiinFlg')] || '?',
     sex: v(c, 'updateSex'),                                    // 1=男性, 2=女性
     ms: v(c, 'updateEvent1'), chosyoku: v(c, 'updateEvent2'),
     yaku: v(c, 'updateYakusyoku'),
     // khoá để đếm 社: 区分 + (会社名 → 会員コード → từng người riêng).
     // KHÔNG dùng 会員コード làm khoá chính: nhiều người khác 会社 (kể cả khác 区分) có thể mang
     // cùng một 会員コード. Trang đếm 社 theo 会社名 trong từng 区分 rồi cộng lại.
     sha: v(c, 'updateKaiinFlg') + '|' + (norm(v(c, 'updateKaisyaName')) || v(c, 'updateKaiinCd') || 'p' + i),
     name: (v(c, 'updateNameSei') + ' ' + v(c, 'updateNameMei')).trim() }));
   const cnt = f => { const l = ppl.filter(f); return [new Set(l.map(p => p.sha)).size, l.length]; }; // [社数, 人数]
   const by = f => { const o = { 全体: 0, 自単会: 0, 他単会: 0, 非会員: 0 };
     ppl.filter(f).forEach(p => { o.全体++; o[p.kubun] = (o[p.kubun] || 0) + 1; }); return o; };
   const isMs = p => p.ms === '1';
   const T = {                                                  // mỗi cặp là [参加社数, 参加者数]
     MS総数: cnt(p => true), MS自単会: cnt(p => p.kubun === '自単会'),
     MS他単会: cnt(p => p.kubun === '他単会'), MS非会員: cnt(p => p.kubun === '非会員'),
     MS女性: cnt(p => p.sex === '2'),
     朝礼総数: cnt(isMs),
     朝礼自単会: ppl.filter(p => isMs(p) && p.kubun === '自単会').length,   // 人数
     朝礼その他: ppl.filter(p => isMs(p) && p.kubun !== '自単会').length,   // 人数 (他単会 + 非会員)
     朝食会: ppl.filter(p => p.chosyoku === '1').length };
   const 朝礼自単会社数 = cnt(p => isMs(p) && p.kubun === '自単会')[0];
   const 役員数 = ppl.filter(p => p.yaku !== '').length;
   const header = document.querySelector('main').innerText.split('参加者リスト')[0]
     .replace(/\s+/g, ' ').replace(/^.*?前画面に戻る/, '').replace(/新規登録.*$/, '');
   ({
     header,
     ...T, 朝礼自単会社数,
     // dòng để lưu vào CSV (bước 5): 開催日 + 17 số, đúng thứ tự cột của ms-counting.csv
     csv: [(header.match(/\d{4}\/\d{2}\/\d{2}/) || [''])[0],
           ...T.MS総数, ...T.MS自単会, ...T.MS他単会, ...T.MS非会員, ...T.MS女性,
           ...T.朝礼総数, 朝礼自単会社数, T.朝礼自単会, T.朝礼その他, T.朝食会, 役員数].join(','),
     // 15 ô theo đúng thứ tự cột của bảng báo cáo, cách nhau bằng tab (dán thẳng vào Excel)
     tsv: [...T.MS総数, ...T.MS自単会, ...T.MS他単会, ...T.MS非会員, ...T.MS女性,
           ...T.朝礼総数, T.朝礼自単会, T.朝礼その他, T.朝食会].join('\t'),
     役員: by(p => p.yaku !== ''),
     sexBlank: ppl.filter(p => p.sex === '').map(p => p.name),
     eventBlank: ppl.filter(p => p.ms === '' || p.chosyoku === '').map(p => p.name),
     // danh sách tên (chỉ dùng khi user hỏi "ai"): 区分・役職・氏名
     朝食会List: ppl.filter(p => p.chosyoku === '1').map(p => `${p.kubun}${p.yaku ? '・' + p.yaku : ''}　${p.name}`),
     MS朝礼List: ppl.filter(p => p.ms === '1').map(p => `${p.kubun}${p.yaku ? '・' + p.yaku : ''}　${p.name}`),
     dupNames: ppl.map(p => p.name.replace(/[\s　]/g, ''))
       .filter((n, i, a) => n && a.indexOf(n) !== i),
   })
   ```

4. Bấm **前画面に戻る** để rời trang chi tiết (không bắt buộc).
5. **Lưu số liệu của buổi vào CSV** (mỗi lần chạy, kể cả chạy lại — cùng ngày thì ghi đè):

   ```bash
   python ~/.claude/skills/rinri-ms/scripts/ms_counting.py save "D:/data/projects.it/Private/ai-brain/my-ai-brain-files/associations/rinri-houjinkai/minurin/ms-counting/ms-counting.csv" "<giá trị csv của bước 3>"
   ```

   Chỉ lưu khi số liệu đã khớp header của trang (nếu 社数 lệch header thì sửa theo header rồi mới lưu).
   Script in ra `mới` / `ghi đè` kèm các cột thay đổi — nếu ghi đè có thay đổi thì nói cho user.
   File chỉ chứa con số, không có tên người. Cột: 開催日, MS総数/自単会/他単会/非会員/女性 (社, 人),
   朝礼総数 (社, 人), 朝礼自単会 (社, 人), 朝礼その他_人, 朝食会_人, 役員_人, 取得日時.

## Chế độ tháng — `/rinri-ms <YYYY/MM>` → ＭＳ状況報告

Tham số là **tháng** (`2026/11`, `2026-11`, `202611`, `11月`...) chứ không phải ngày:

1. Đăng nhập như bước 1. Trên `/pca/enrolleeregref`, tìm với `startDate` = ngày đầu tháng,
   `endDate` = ngày cuối tháng (script bước 2, bỏ phần `row.click()`), lấy danh sách ngày:
   `[...document.querySelectorAll('td[id^=date_]')].map(t => t.getAttribute('value'))`.
2. Với **từng ngày** trong danh sách: mở lại `/pca/enrolleeregref`, chạy bước 2 → 3 → 5 (đọc lại và ghi đè
   CSV, vì số liệu trên trang có thể đã đổi từ lần đọc trước). Dùng `browser_batch` để gộp cả tháng vào
   một lượt, mỗi buổi 4 action: `navigate` → script bước 2 → `computer` `wait` 3 giây → script bước 3.
   **Phải có bước `wait`**: thiếu nó script bước 3 chạy khi trang chưa chuyển xong và bị cắt, mất kết quả.
   Buổi chưa diễn ra (ngày > hôm nay) thì bỏ qua và nói cho user.
3. Tạo báo cáo:

   ```bash
   python ~/.claude/skills/rinri-ms/scripts/ms_counting.py report "D:/data/projects.it/Private/ai-brain/my-ai-brain-files/associations/rinri-houjinkai/minurin/ms-counting/ms-counting.csv" 2026/11
   ```

4. Trả lời user: phần báo cáo (6 dòng đầu) đặt trong code block để copy, đúng mẫu:

   ```
   ＭＳ状況報告 (11月実績)
   ● 全体
   　◆ MS朝礼 平均 9社 10名
   　◆ MS 平均 16社 18名
   ● 自単会
   　◆ MS朝礼 平均 7社 8名
   　◆ MS 平均 11社 13名
   ```

   Sau đó ghi ngắn phần 内訳 (số buổi, các ngày, giá trị từng buổi và trung bình chưa làm tròn).

   平均 = trung bình cộng các buổi MS trong tháng, **làm tròn 四捨五入** tới số nguyên.
   全体 = 総数 (自単会 + 他単会 + 非会員). Nếu không đăng nhập được mà CSV đã có đủ các buổi của tháng
   thì có thể báo cáo từ CSV, nói rõ là số liệu lấy từ lần đọc trước (cột 取得日時).

## Quy tắc đếm

- **参加 (MS)**: mọi người trong 参加者リスト (kể cả 講師 — 講師 cũng có trong danh sách).
- **参加社数**: số 社 khác nhau trong nhóm đang đếm — phân biệt theo 会社名 (`updateKaisyaName`,
  bỏ khoảng trắng); nếu trống thì theo 会員コード (`updateKaiinCd`); cả hai trống thì mỗi người tính 1 社.
  Hai người cùng 会社名 → 1 社, 2 人. 社 chỉ gộp trong cùng 区分 (総数 = 自単会 + 他単会 + 非会員).
  会員コード không đáng tin để gộp 社: buổi 2026/11/18 có 5 người khác 会社, khác 区分 mang cùng một mã.
  Cách đếm theo 会社名 khớp cột 社数 ở header của trang trên ba buổi 2026/11/04, 11/11, 11/18 —
  **luôn đối chiếu 社数 với header; nếu lệch thì báo user và tin header cho 4 cặp 総数/自単会/他単会/非会員.**
- **女性**: người có `updateSex` = `2`. Ô 性別 trống (`sexBlank`) → không tính là 女性, nhưng báo cho user.
- **MS朝礼 / 朝食会**: người có giá trị `1` (参加) ở `updateEvent1` / `updateEvent2`. Ô trống → tính là 不参加, nhưng báo cho user.
- **MS朝礼 自単会 / その他**: số **người** dự MS朝礼 là 自単会 / không phải 自単会 (他単会 + 非会員).
- **役員**: người có `役職` (`updateYakusyoku`) không trống — ví dụ 会長, 副会長, 幹事, 相談役...
  Với 他単会, 役職 là chức vụ ở 単会 của họ. 非会員 không có 役職.
- Đếm theo **người**. Nếu cùng tên xuất hiện 2 lần (`dupNames`) → có thể là đăng ký trùng, báo user.

## Báo cáo

Tiêu đề `モーニングセミナー YYYY/MM/DD（さいたま市見沼区倫理法人会）`, rồi bảng (bố cục cột của bảng báo cáo user dùng):

| | | 参加社数 | 参加者数 |
|---|---|---|---|
| MS | 総数 | | |
| MS | 自単会 | | |
| MS | 他単会 | | |
| MS | 非会員 | | |
| MS | 女性 | | |
| MS朝礼 | 総数 | | |
| MS朝礼 | 自単会 | — | |
| MS朝礼 | その他 | — | |
| MS朝礼 | 朝食会 | — | |

Tiếp theo là **một dòng `tsv`** trong code block (15 ô, đúng thứ tự cột dưới đây) để user dán vào Excel:

```
MS: 総数(社,人) 自単会(社,人) 他単会(社,人) 非会員(社,人) 女性(社,人) | MS朝礼: 総数(社,人) 自単会 その他 朝食会
```

Cuối cùng một dòng `役員：N名（自単会 a / 他単会 b）`.

Nếu user hỏi **ai** đăng ký 朝食会 (hoặc MS朝礼) → liệt kê từ `朝食会List` / `MS朝礼List`, nhóm theo
区分 (自単会 → 他単会 → 非会員), mỗi dòng `氏名（役職）`. Danh sách chỉ trả lời trong chat.

Sau đó, nếu có: đối chiếu với header của trang (総数・自単会・他単会・未会員 mỗi mục 社数 / 人数, その他 MS朝礼 / 朝食会)
và nêu chênh lệch, ô 性別 / MS朝礼 / 朝食会 bị trống, tên bị trùng. Không ghi dữ liệu cá nhân (tên, email, số hội viên) vào file nào.
