---
name: tu-lai
description: Tự lái — từ video thô ra bản xem thử gần hoàn chỉnh không dừng hỏi (chép lời, cắt vấp, phụ đề, gu đã học của kênh, đồ hoạ theo lời nói hoặc theo template, QA tự sửa), và thư mục thả video để tự lái hàng loạt. Bản cuối vẫn chờ duyệt. Dùng khi người dùng nói "tự lái", "làm nhanh không cần hỏi", "thả video vào là ra", "bật thư mục tự động", "dựng hàng loạt các video này", "dùng template X cho video này", hoặc gõ /video-edit:tu-lai.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Tự lái

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio.

> **Storyboard bắt buộc:** trước khi render bất kỳ bản nào, trình storyboard (ảnh lưới khung hình + bảng cảnh) và chờ người dùng duyệt — xem mục Storyboard trong skill **edit-video**. Kể cả chế độ tự lái/không hỏi.

## A. Một video
1. Hỏi gộp 1 lần (nếu chưa rõ): brand, có dùng template nào không (`va template list`), mật độ đồ hoạ (ít / vừa / nhiều),
   phong cách **chân thật — ít dấu hiệu AI** không (→ thêm `--style chan-that`, mật độ tự về ít; xem [quy tắc](../edit-video/chan-that.md)),
   hay phong cách đã học từ video mẫu (`va style list` → `--style <id>`, mật độ theo phong cách; học mới: skill **hoc-style**).
2. Chạy **nền**: `va autopilot <đường-dẫn-video> --brand <b> [--ten "Tên"] [--template <id>] [--muc-do vua] [--style chan-that]`
   (hoặc tên dự án đã có thay cho đường dẫn). ~1,5–2 phút cho clip 1 phút + thời gian chép lời.
3. Xong: đọc `projects/<ten>/work/autopilot.json` + `work/qa.md`. Với đồ hoạ tự thêm (`auto_role` trong timeline) — **đọc lại chữ**,
   viết lại cho gọn/đúng ý nếu vụng (chữ máy lấy từ lời nói, có thể dài hoặc lủng củng), giữ viết thường như câu; lưu bằng `timeline_v2.save`.
   Có template → làm theo `work/template-fit.md` (viết lại từng ô chữ theo câu đang nói).
4. Báo kèm `va bien-lai <ten>` (thời gian máy + token ước tính). Mở editor (skill **editor**) để người dùng xem / chỉnh. Bản cuối chỉ xuất khi người dùng duyệt (Bàn giao trong editor).

## B. Thư mục thả video
- `va watch --brand <b> [--template <id>] [--muc-do vua]` chạy **nền** (để mở). Thư mục mặc định `~/Movies/RBL Video/Thả video vào đây`
  (`--thu-muc` để đổi). Thả video (Finder, AirDrop) → tự lái lần lượt → kết quả ở `…/Đã xong/<tên>/` (video gốc, bản xem thử, báo cáo QA) + thông báo trên máy.
- Hàng đợi: `<studio>/autopilot-queue.json`. Dừng: dừng tiến trình `va watch`.

## C. Các mảnh dùng riêng
- `va gfx-suggest <ten> [--muc-do] [--apply]` — đồ hoạ theo vai trò câu (số liệu, công cụ, liệt kê, so sánh, mở đầu, nhấn mạnh, kêu gọi), mỗi cái có 1 phương án khác.
- `va qa <ten> [--fix]` — điểm 0–100 + tự sửa an toàn (không đụng phần edited/locked). Vẫn gọi subagent **video-qa** để soát chính tả, thẩm mỹ.
- `va template list | save <ten> --id … --ten … | apply <ten> <id>` — template cả video của brand.
- `va hoc <ten>` — học gu từ phần người dùng đã sửa (tự chạy khi Bàn giao trong editor); `va hoc --xem --brand <b>` xem hồ sơ kênh.

## Nguyên tắc
- Trước khi dựng cho một brand: đọc `brand-kit/<b>/ho-so-kenh.md` (gu đã học) và làm theo.
- Không tự xuất bản cuối, không tự bàn giao. Không tự tải stock.
- Dự án thử nghiệm (không phải việc thật) → không để mã VD (tránh ghi lên Sheet).
