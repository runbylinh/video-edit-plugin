---
name: video-storyboard
description: Lập Storyboard dựng video từ source thực tế đã phân tích (transcript, bảng cắt, danh mục cảnh/tag), brand và công thức dựng — mỗi cảnh có khung hình đại diện, mốc nguồn, thời điểm trong video, lời thoại, hình (người nói/màn hình/B-roll), đồ hoạ + từ khoá, tiếng, chuyển cảnh; xuất trang HTML nhẹ + ảnh lưới + bảng, rồi DỪNG chờ duyệt trước mọi lần render. Dùng khi người dùng nói "lập storyboard", "cho xem phương án dựng", "trình storyboard", hoặc là bước 4b của /video-edit:video-edit, video-edit (tự lái), video-repurpose.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Storyboard — bắt buộc trước mọi lần render

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio.
Trước `va render` (bản xem thử lẫn bản cuối, lần đầu lẫn dựng lại, kể cả chế độ "cứ làm luôn" / tự lái): trình storyboard và **chờ duyệt**.

## 1. Đọc dữ liệu có sẵn (không phân tích lại source)
- `work/transcript.json`, `work/cut-plan.json`, `work/timeline.json` (clips, captions, broll, graphics, scenes) — `va status <ten>`.
- Danh mục source nếu có (skill **source-analysis**: `_mo-ta.json`, nhóm, tag).
- `brand-kit/<b>/brand.md`, phong cách dự án (`project.json > style_preset`, `brand-kit/<b>/styles/<id>.json > ghi_chu_nhin`),
  công thức dựng `references/formulas/<b>/CD-NN-*.md` nếu dự án dùng → nói 1 câu vì sao chọn công thức đó.
- Danh mục tài nguyên: `va broll-scan <ten>`, `va fx-list --brand <b>`, `assets/catalog.csv`.

## 2. Chia cảnh
Mỗi cảnh = 1 câu/ý (dùng `timeline.scenes[]` nếu đã có). Mỗi cảnh ghi:
**#** · thời điểm trong video · mốc cắt nguồn (file + giây gốc) · lời thoại rút gọn · hình (người nói / màn hình / B-roll / khung minh hoạ) · đồ hoạ + từ khoá highlight · tiếng hiệu ứng · chuyển cảnh vào cảnh · tài nguyên dùng.
Video ghép từ buổi học/livestream dài: ưu tiên một mạch nói liền, chỉ bỏ câu đệm; tránh nhặt câu ở nhiều chỗ xa nhau.
Thiếu hiệu ứng/kỹ thuật → ghi "cần **edit-technique**", không tự cài công cụ hay tạo hàng loạt tài nguyên.

## 3. Xuất
- Khung hình đại diện mỗi cảnh: `va gfx-still <ten> <giây>` (sau khi có timeline) hoặc ffmpeg từ nguồn → `work/storyboard/c-NN.jpg`.
- `work/storyboard/storyboard.html`: trang tĩnh nhẹ (ảnh tương đối, không thư viện ngoài), mỗi cảnh một thẻ: ảnh + các trường ở bước 2; đầu trang: tổng thời lượng, công thức, những gì còn thiếu (cảnh quay, ảnh, tư liệu).
- `work/storyboard/storyboard.png`: lưới khung hình đánh số (gửi kèm khi không mở được HTML).
- `work/storyboard/storyboard.json`: danh sách cảnh có cấu trúc (các trường trên) để skill dựng dùng.
Mở HTML trong ô trình duyệt của app nếu có; gửi ảnh lưới + bảng cảnh trong chat.

## 4. Duyệt
⛔ Dừng. Người dùng sửa → cập nhật storyboard (và `timeline.json` tương ứng) → trình lại. Chỉ render khi người dùng nói duyệt.
Ghi `project.json > storyboard = {"duyet": true, "ngay": …, "ban": n}`; dựng lại sau góp ý → bản storyboard mới (n+1) và duyệt lại.
Đã nối Sheet → `va sheet recap <ten> --buoc Storyboard …` rồi `va sheet push`.

## Không làm
Không render, không sửa source trong `input/`, không đè phần tử editor đã khoá (`edited`/`locked`).
