# Phụ đề động & phong cách thương hiệu

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va` (dùng đường dẫn đầy đủ nếu `va` không chạy). Chạy trong thư mục studio. Cần có `work/timeline.json` (đã chạy skill `video-edit › cắt ghép`).

> **Phong cách chân thật** (`project.json > style_preset: chan-that`): làm theo [quy tắc chân thật](chan-that.md), mục **Phụ đề**.

## Các bước

1. **Brand**: dự án dùng brand trong `project.json`. Brand còn thiếu logo/nhạc/handle (xem `brand.md` mục "Còn thiếu") →
   nhắc người dùng 1 câu, không chặn quy trình. Tạo/sửa brand → skill **setup › thương hiệu**.

2. **Chia phụ đề**:
   ```
   va captions <ten>
   ```
   In ra từng trang phụ đề. **Bạn tự đọc lại** để phát hiện:
   - Lỗi chính tả / Whisper nghe sai (tên thương hiệu, tiếng Anh, số) → thêm vào
     `timeline.json > captions.fixes`, ví dụ `{"37": "Shopee"}` (37 = số `i` của từ trong `timeline.words`).
     Có thể đổi "3" → "ba" nếu người dùng thích chữ hơn số (hoặc ngược lại).
   - Từ ghép bị tách dòng (pyvi chưa nhận ra) → báo, hoặc sửa tay `captions.pages` rồi đặt `captions.locked = true`.
   Sau khi sửa `fixes` thì chạy lại `va captions <ten>`.

3. **Dựng bản xem thử** (~2 giây dựng cho 1 giây video):
   ```
   va render <ten> --preview      # → output/final-preview.mp4 (540×960)
   ```
   Chụp vài khung hình để tự kiểm tra (chữ có bị che, tràn mép, dấu tiếng Việt đủ không), rồi gửi file cho người dùng.
   Người dùng muốn tự tua từng khung: `va studio <ten>` (mở trình duyệt).

4. **Sửa theo yêu cầu** — dịch lời người dùng sang khoá trong `brand-kit/<brand>/brand.json`
   (đổi brand.json là đổi cho MỌI video của brand đó — hỏi lại nếu người dùng chỉ muốn đổi cho video này;
   khi đó ghi đè trong `timeline.json`, ví dụ `music: null`):
   | Người dùng nói | Sửa |
   |---|---|
   | "chữ to hơn / nhỏ hơn" | `captions.fontSize` (±10) |
   | "đưa chữ lên cao / xuống thấp" | `captions.y` (0 = trên, 1 = dưới; tránh > 0.8 vì nút TikTok che) |
   | "mỗi lần 1 dòng" / "ít chữ hơn" | `captions.maxLines: 1` hoặc giảm `maxCharsPerLine` → chạy lại `va captions` |
   | "chữ in hoa" | `captions.uppercase: true` |
   | "đổi màu nhấn" | `captions.highlightColor` (+ `highlightTextColor` cho kiểu box) |
   | "kiểu karaoke / đổi màu chữ thay vì khung" | `captions.style` |
   | "bỏ zoom" / "zoom mạnh hơn" | `zoom.intensity` (0 → 0.15) |
   | "nhạc nhỏ lại" | `music.volume` |
   | "bỏ logo / nhạc" | đặt `logo` / `music` = `null` |
   | "video này không cần nhạc" (chỉ 1 video) | `timeline.json > music: null` |
   | "thêm / bỏ tiếng whoosh, pop…" | `sfx.map` (loại đồ hoạ → file trong `music/sfx/`) hoặc `sfx.enabled`; riêng 1 đồ hoạ → skill **video-edit › hiệu ứng & đồ hoạ** mục "Tiếng hiệu ứng" |
   | "tiếng hiệu ứng nhỏ lại" | `sfx.volume` (0–1); nhạc giảm khi có tiếng → `sfx.duck` |
   | "video này không cần tiếng hiệu ứng" (chỉ 1 video) | `timeline.json > sfx: null` |
   | "đổi font" | chép .ttf vào `brand-kit/<brand>/fonts/`, đặt `font.file: "fonts/<tên>.ttf"` + `font.family`. **Font phải có dấu tiếng Việt** — kiểm tra bằng bản xem thử. |

5. Bản cuối: skill **video-edit › xuất file** (luôn hỏi duyệt trước).

## Phân tích video mẫu
Xem skill **setup › thương hiệu** (mục B).

## Lưu ý license
Remotion miễn phí cho cá nhân và công ty ≤ 3 người. Công ty lớn hơn cần mua license tại remotion.pro.
