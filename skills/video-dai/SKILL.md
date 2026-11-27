---
name: video-dai
description: Cắt một video dài (livestream, podcast, buổi học, workshop 10–90 phút) thành nhiều clip ngắn tự đứng được — chấm điểm từng đoạn (hook 3 giây đầu, trọn ý, không nhắc câu trước, có số liệu), Claude chọn và đặt tiêu đề, mỗi clip thành một dự án đã cắt vấp + phụ đề sẵn (video ngang tự đặt khung theo mặt khi ra khổ dọc), rồi tự lái hoặc dựng tiếp; và đổi tỉ lệ khung (Resize 4:5, 1:1, 16:9) cho từng kênh. Đây là skill tái sử dụng video đa nền tảng. Dùng khi người dùng nói "cắt video dài thành clip", "làm bản 4:5 / vuông / ngang", "resize cho Feed/YouTube", "lấy mấy đoạn hay trong buổi live", "podcast này ra được mấy clip", "làm shorts từ video dài", hoặc gõ /video-edit:video-dai.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Tái sử dụng video: video dài → clip ngắn, đổi tỉ lệ khung

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio.

> **Storyboard bắt buộc:** trước khi render bất kỳ bản nào, trình storyboard (ảnh lưới khung hình + bảng cảnh) và chờ người dùng duyệt — theo skill **storyboard**. Kể cả chế độ tự lái/không hỏi.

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
   Mỗi clip có chủ đề, thông điệp và mã riêng (VD con, liên kết dự án gốc). Được ghép đoạn không liền nhau nếu mạch vẫn đúng ý;
   **không** thêm lời người nói chưa nói — thiếu Hook/kết thì đề xuất chữ trên màn hình hoặc quay bổ sung, chờ duyệt.

## Đổi tỉ lệ khung (Resize)
Dùng khi cần bản cho Feed (4:5, 1:1) hoặc YouTube ngang (16:9) từ video đã dựng — không dựng lại từ đầu.
1. Hỏi: kênh + vị trí đăng → tỉ lệ (9:16 Reels/TikTok/Shorts · 4:5 hoặc 1:1 Feed · 16:9 YouTube ngang).
2. Kiểm vùng an toàn: phụ đề, logo, đồ hoạ trong bản 9:16 có bị sát mép ở khung mới không — xem nhanh bằng
   editor (đổi tỉ lệ khung trong editor rồi Xem thử, không lưu) hoặc `va render <ten> --preview --ti-le 4:5`.
3. Xuất bản phụ: `va render <ten> --ti-le 4:5` → `output/final-4x5.mp4` (1080×1350; `1:1` → 1080×1080, `16:9` → 1920×1080).
   Video giữ trọn trong khung, nền nhoè — không kéo giãn, không cắt mất nội dung; đồ hoạ/phụ đề tự co theo khung.
   Bản 9:16 (`final.mp4`) giữ nguyên; tên file bản phụ = mã nội dung + hậu tố tỉ lệ.
4. Source dọc không đủ cho bố cục ngang đẹp → đề xuất bố cục khác (khung người nói giữa + chữ/đồ hoạ hai bên) và chờ duyệt;
   cần đổi mạch dựng → skill **storyboard**, dựng lại → **edit-video**.
5. ⛔ Hỏi duyệt trước khi xuất bản cuối như mọi lần render bản cuối.
