# Âm thanh — lời thoại, nhạc nền, tiếng hiệu ứng, âm lượng

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio. Phần chức năng của skill **video-edit**.

## Tự động khi dựng
- **Lời thoại**: `va render-cut` lọc tần thấp (highpass 80 Hz) và chuẩn hoá âm lượng 2 lượt về -14 LUFS (đo lưu ở `work/loudness.json`).
  Tắt riêng một dự án: `--no-loudnorm`; ghi đè thông số ở `project.json > audio`.
- **Nhạc nền**: theo `brand.json` (file trong `brand-kit/<b>/music/`, âm lượng, tự hạ nhạc khi có lời — duck, fade cuối). Phong cách
  `chan-that` và phong cách học được có thể tắt nhạc.
- **Tiếng hiệu ứng (SFX)**: gắn với đồ hoạ/chuyển cảnh (xem [hieu-ung.md](hieu-ung.md)); tiếng cấm trong brand (`sfx.cam`) không bao giờ dùng.
  File tổng hợp nhiều tiếng → `va sfx-split <file> --brand <b>`.

## Chỉnh riêng từng video (editor ghi, render đọc)
- **Âm thanh / màu riêng từng video** (editor ghi, render đọc): `timeline.audio` = `{voice, music, sfx}` (1 = giữ nguyên); `timeline.music` = `{file: "input/music/x.mp3" | "brand/music/x.mp3", volume, duck, fadeOut}` (null = không nhạc, thiếu = theo brand); `timeline.color` = `{brightness, contrast, saturate, warmth (−1 lạnh … +0,35 ấm), smooth (làm mịn da 0–1), vignette (tối viền 0–0,7)}` đè `brand.color_grade`. Người dùng nói "sáng lên", "mịn da", "nhạc nhỏ lại"… → sửa các trường này (hoặc gợi ý họ kéo trong tab Âm thanh / Màu & da).
- Tiếng hiệu ứng đặt riêng, không gắn đồ hoạ: `timeline.sounds[]` = `{"id", "file": "brand/music/sfx/pop.mp3" | "input/sfx/x.mp3", "word_from", "offset", "volume", "max"}`.
- Người dùng nói "nhạc nhỏ lại", "bỏ nhạc", "tiếng pop to quá" → sửa các trường trên rồi dựng lại bản xem thử (vẫn qua storyboard nếu đổi bố cục).

## Kiểm
`va qa <ten>` báo lời thoại quá nhỏ/to, nhạc át lời; xuất bộ file có lớp (xem [xuat-file.md](xuat-file.md)) tách riêng nhạc và SFX để chỉnh trong CapCut.
