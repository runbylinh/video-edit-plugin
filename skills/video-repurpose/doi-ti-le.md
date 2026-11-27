# Đổi tỉ lệ khung (Resize)

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio.

Dùng khi cần bản cho Feed (4:5, 1:1) hoặc YouTube ngang (16:9) từ video đã dựng — không dựng lại từ đầu.
1. Hỏi: kênh + vị trí đăng → tỉ lệ (9:16 Reels/TikTok/Shorts · 4:5 hoặc 1:1 Feed · 16:9 YouTube ngang).
2. Kiểm vùng an toàn: phụ đề, logo, đồ hoạ trong bản 9:16 có bị sát mép ở khung mới không — xem nhanh bằng
   editor (đổi tỉ lệ khung trong editor rồi Xem thử, không lưu) hoặc `va render <ten> --preview --ti-le 4:5`.
3. Xuất bản phụ: `va render <ten> --ti-le 4:5` → `output/final-4x5.mp4` (1080×1350; `1:1` → 1080×1080, `16:9` → 1920×1080).
   Video giữ trọn trong khung, nền nhoè — không kéo giãn, không cắt mất nội dung; đồ hoạ/phụ đề tự co theo khung.
   Bản 9:16 (`final.mp4`) giữ nguyên; tên file bản phụ = mã nội dung + hậu tố tỉ lệ.
4. Source dọc không đủ cho bố cục ngang đẹp → đề xuất bố cục khác (khung người nói giữa + chữ/đồ hoạ hai bên) và chờ duyệt;
   cần đổi mạch dựng → skill **video-storyboard**, dựng lại → **video-edit**.
5. ⛔ Hỏi duyệt trước khi xuất bản cuối như mọi lần render bản cuối.
