# Tách video dài thành clip ngắn

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio.

> **Storyboard bắt buộc:** trước khi render bất kỳ bản nào, trình storyboard (ảnh lưới khung hình + bảng cảnh) và chờ người dùng duyệt — theo skill **video-storyboard**. Kể cả chế độ tự lái/không hỏi.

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
7. Dựng tiếp từng clip: `va autopilot <ten>-c01` (skill **video-edit › tự lái**) hoặc `/video-edit:video-edit`; mở editor để chỉnh.
   Mỗi clip có chủ đề, thông điệp và mã riêng (VD con, liên kết dự án gốc). Được ghép đoạn không liền nhau nếu mạch vẫn đúng ý;
   **không** thêm lời người nói chưa nói — thiếu Hook/kết thì đề xuất chữ trên màn hình hoặc quay bổ sung, chờ duyệt.
