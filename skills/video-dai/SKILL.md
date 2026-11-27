---
name: video-dai
description: Cắt một video dài (livestream, podcast, buổi học, workshop 10–90 phút) thành nhiều clip ngắn tự đứng được — chấm điểm từng đoạn (hook 3 giây đầu, trọn ý, không nhắc câu trước, có số liệu), Claude chọn và đặt tiêu đề, mỗi clip thành một dự án đã cắt vấp + phụ đề sẵn (video ngang tự đặt khung theo mặt khi ra khổ dọc), rồi tự lái hoặc dựng tiếp. Dùng khi người dùng nói "cắt video dài thành clip", "lấy mấy đoạn hay trong buổi live", "podcast này ra được mấy clip", "làm shorts từ video dài", hoặc gõ /video-edit:video-dai.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Video dài → clip ngắn

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio.

> **Storyboard bắt buộc:** trước khi render bất kỳ bản nào, trình storyboard (ảnh lưới khung hình + bảng cảnh) và chờ người dùng duyệt — xem mục Storyboard trong skill **edit-video**. Kể cả chế độ tự lái/không hỏi.

1. **Hỏi gộp 1 lần:** brand, muốn mấy clip (mặc định 6), độ dài mỗi clip (mặc định 30–90 giây), chủ đề/ý nào ưu tiên.
2. Tạo dự án chứa video dài: `va new <ten> <video> --brand <b> --ten "…"`.
3. Chạy **nền**: `va highlights <ten> --de-xuat --n <n> --min <s> --max <s>` (tự chép lời nếu chưa có — lâu ~1,8× thời lượng).
4. **Đọc `work/highlights-de-xuat.md`** — danh sách đoạn (gấp 3 lần số clip) kèm điểm, câu mở, câu kết, nội dung. Chọn n đoạn:
   - đứng được một mình (người xem không cần biết đoạn trước), có hook mạnh 3 giây đầu, trọn ý, kết bằng câu chốt;
   - được phép **chỉnh mốc** (bỏ câu mồi đầu, kéo tới hết câu chốt), không chọn đoạn chồng nhau;
   - đặt **tiêu đề** ngắn (viết thường như câu) và ghi câu hook.
   Ghi `work/highlights.json`: `[{"start": giây, "end": giây, "ten": "…", "hook": "…"}]` (hoặc `va highlights <ten> --chon 1,4,…`).
5. Trình danh sách cho người dùng duyệt (mốc, tiêu đề) — 1 lần.
6. `va highlights <ten> --tao` → dự án con `<ten>-c01…` (đã cắt vấp + phụ đề; mỗi clip có mã VD riêng).
7. Dựng tiếp từng clip: `va autopilot <ten>-c01` (skill **tu-lai**) hoặc `/video-edit:edit-video`; mở editor để chỉnh.
