# Sheet "Hệ thống Dựng video"

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio. Cấu trúc tab/cột: `${CLAUDE_PLUGIN_ROOT}/templates/tracker.json`
(tiêu đề cột ở dòng 3; agent tìm cột theo TÊN). Cùng cơ chế với Sheet "Hệ thống Design ảnh" của Agent Ảnh.
Lệnh `va` **không tự gọi Google** — nó xếp hàng thay đổi trên máy, Claude chạy connector Google Sheets theo kế hoạch lệnh in ra.
Chưa nối Sheet → mọi bước dựng vẫn chạy, chỉ bỏ qua phần Sheet.

| Tab | Mỗi dòng | Agent tự ghi khi |
|---|---|---|
| 01 Brief & Việc | 1 VD ID | `va new` (tạo dòng: tên, brand, nguồn, CT/TASK, kênh, tỷ lệ, thời lượng, kịch bản, phong cách, CTA) · mỗi bước (Trạng thái, Bước đang làm) · `va approve` (Bản duyệt, Người duyệt, Ngày duyệt) · `va drive link` (Link footage thô, Link final) |
| 02 Source | 1 VS ID | `va drive compare` (file trên Drive + Drive File ID) · `va drive import` (thời lượng, độ phân giải) · `va drive link … footage` |
| 03 Recap dựng | 1 bước | `cut-plan`, `render-cut` (Cắt thô) · `captions` (Phụ đề) · `broll-apply` (B-roll) · `gfx-check` (Motion) · `render --preview` (Xem thử vN) · `approve` (Duyệt) · `render` / `export` (Xuất) · `drive publish` / `link` (Bàn giao). Chạy lại y hệt không sinh dòng trùng. |
| 04 Tiêu chuẩn | 1 nền tảng | không ghi — để người đọc biết video-qa kiểm theo gì |

Kịch bản từ Agent Content (có `--ct`) ghi kèm nhãn `[CHỈ ĐỌC — sửa ở Agent Content]` — không sửa lời ở Sheet này.
Agent chỉ ghi **ô nó đổi**, không ghi đè cả dòng — cột Ghi chú, Hạn và ô người dùng tự điền giữ nguyên.

## A. Nối Sheet (1 lần mỗi studio)
- **Bộ mẫu đã có Sheet** (Media Assets/02 Video › "<BRAND> | Hệ thống Dựng video"): `va sheet connect --url <link>` → mục B.
  Link Sheet có dạng `https://docs.google.com/spreadsheets/d/<ID>/edit` (do chủ studio cấp).
- **Chưa có:** connector Drive `create_file` (title "<BRAND> | Hệ thống Dựng video", mimeType
  `application/vnd.google-apps.spreadsheet`, parentId = thư mục 02 Video) → `va sheet connect --url <viewUrl>` →
  `va sheet init-plan` → `update_spreadsheet` với `requests` trong `.tracker/init-plan.json`, rồi lần lượt `update_values`.
  Field mask phải liệt kê từng trường (`userEnteredFormat.textFormat,userEnteredFormat.wrapStrategy`) — connector **từ chối**
  dạng `userEnteredFormat(a,b)`. Chỉ dùng init-plan cho Sheet trống.

## B. Vòng đọc / ghi
1. **Đầu phiên, hoặc khi người dùng nói đã sửa Sheet:** `va sheet pull-plan` → `get_values` từng vùng → lưu nguyên kết quả JSON
   ra file (thư mục scratchpad) → `va sheet pull <Viec|Source|Recap|TieuChuan> --file <file>`. Không pull khi còn lệnh chưa push.
2. Làm việc bình thường — các lệnh `va` tự xếp hàng (`📝 Sheet: n lệnh ghi đang chờ`).
3. **Sau mỗi điểm dừng duyệt, trước khi gửi bản xem thử, và trước khi kết thúc phiên:** `va sheet push` → với mỗi phần tử
   trong `calls` chạy `update_values` từng `range` → `va sheet push --xong <số calls>`. Còn lệnh → push tiếp (tối đa ~12/lượt).
4. Thấy `thiếu cột …` khi pull → người dùng đã đổi tên cột: hỏi lại, không tự đổi tên trên Sheet.

## C. Ghi tay những gì lệnh không tự biết
- Kết quả subagent **video-qa**: `va sheet recap <ten> --buoc QA --qa "<tóm tắt: n ❌, n ⚠️, đã sửa gì>"`.
- Người dùng góp ý cần sửa: `va sheet recap <ten> --buoc Sửa --gop-y "<nguyên văn ngắn>" --trang-thai "Cần sửa"`.
- Người dùng **nói rõ** đã duyệt bản xem thử: `va approve <ten> --nguoi "<tên>" [--ban vN] [--gop-y "…"]` (trước khi xuất bản cuối).
- Ô khác (Hạn, TASK ID, Link đồ hoạ từ Agent Ảnh…): `va sheet set <VD-…> "Cột=giá trị" …`.
- `va sheet show <VD-…|VS-…>` xem một dòng trong bộ đệm · `va sheet status` tổng quan.
