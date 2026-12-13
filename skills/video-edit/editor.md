# Editor RBL

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio. Dự án phải đã dựng (có `work/timeline.json`).

## A. Mở editor
1. Chưa rõ dự án → `va status` liệt kê, hỏi người dùng chọn (1 câu).
2. Chạy **nền**: `va editor <ten> --no-open` (cổng 5188, bận thì tự lên 5189…). Đọc dòng "Editor: http://localhost:…" trong log.
   - Có ô trình duyệt của app → mở URL đó bằng preview_start với `url`. Không có → chạy lại không kèm `--no-open` để mở trình duyệt mặc định.
   - Video 4K / HEVC / HDR → editor tự tạo **bản xem nhẹ** (chỉ để xem; bản xuất vẫn dùng video gốc). `--proxy` để luôn tạo.
3. Báo người dùng 2–3 câu: chỗ sửa nhanh (bấm thẳng vào chữ trên video, tab Cảnh/Lời thoại/Kho bên trái, tab Chỉnh/Âm/Màu/Phụ đề bên phải, 🎬 Storyboard, 🎨 Màu chủ đạo), **Lưu** (⌘S) rồi **Xuất video**. Mọi chỉnh sửa trong editor không tốn token.
4. Lần đầu mở, editor tự nâng `timeline.json` lên bản 2 (bản cũ ở `work/timeline.v1.json`), tự chia cảnh, tự quét khuôn mặt (`work/faces.json`).

## B. "Làm theo ghi chú / yêu cầu trong editor"
Đọc `work/timeline.json` (luôn đọc lại — editor có thể vừa lưu):
- `scenes[].note` → sửa đúng cảnh đó theo ghi chú, xong xoá `note`.
- `scenes[].ai_request` → **không thay bố cục đang dùng**: dựng 1–2 phương án vào `scenes[].variants` dạng `{"label", "layout": "<tên tiếng Việt>", "ai": true, "graphics": [...], "broll": [...]}` (phần tử neo theo từ trong cảnh, định dạng như `graphics[]`/`broll[]`, xem skill video-edit › hiệu ứng & đồ hoạ/broll), đặt `ai_layout: true`, xoá `ai_request`.
- **Không đè phần tử `edited: true` hoặc `locked: true`** trừ khi người dùng nói rõ.
- Lưu bằng `timeline_v2.save(work_dir, tl, base_rev)` (tăng `rev`, lưu lịch sử); đặt `editor.banner` = 1 câu tóm tắt việc đã làm. Nhắc người dùng tải lại trang editor.

## C. Định dạng chính (xem `engine/scripts/timeline_v2.py`)
- Cắt/tốc độ/khung hình: `work/cut-plan.json` (`cuts`, `speed`, `speeds`, `zooms`) → `va apply-cuts`.
- Màu: `timeline.color` · Âm thanh: `timeline.audio`, `timeline.music` · Phụ đề: `captions.override`, `captions.keys`, `captions.fixes`.
- Tiếng đặt riêng: `timeline.sounds[]` · Tỉ lệ khung: `editor.aspect` (9:16 · 4:5 · 1:1 · 16:9).
- Mẫu dùng lại của brand: `brand-kit/<brand>/editor-mau.json`.

## C2. Tự động trong editor (bảng phải, khi chưa chọn gì)
Gợi ý đồ hoạ theo lời nói · Kiểm tra & tự sửa (điểm 0–100) · Template cả video (áp / lưu dự án thành template).
Người dùng nói "viết lại chữ template theo lời" → làm theo `work/template-fit.md`.

## D. Bàn giao
Nút **✅ Bàn giao** trong editor chạy: `va approve` (người duyệt người dùng nhập) → `va render <ten>` (output/final.mp4) → `va hoc <ten>` (học gu từ phần đã sửa) → `va drive publish <ten>` nếu studio đã nối Drive.
Sau đó làm tiếp phần Drive như skill **setup › Drive** mục D (người dùng kéo file lên, `va drive link … --kiem` đối chiếu) — chưa đối chiếu thì KHÔNG báo đã bàn giao.

## Nguyên tắc
- Không tự bấm Lưu / Xuất / Bàn giao thay người dùng trong editor.
- Không sửa `input/` hay brand kit (trừ `editor-mau.json` do người dùng lưu mẫu).
- Tắt editor: dừng tiến trình `va editor` đã chạy nền khi người dùng xong việc.

## Agent và editor dùng chung timeline
- Sau bản xem thử: chạy nền `va editor <ten> --no-open` (cổng 5188, tăng dần nếu bận) rồi mở http://localhost:5188 trong ô trình duyệt của app (preview_start với url). Không có ô trình duyệt thì bỏ `--no-open` để mở trình duyệt mặc định.
- Trong editor người dùng: sửa chữ/màu/vị trí/kích cỡ, kéo thời điểm trên timeline, đổi phương án bố cục, đổi màu cả video, sửa chữ phụ đề, ẩn/xoá, Lưu, Xem thử/Render ra `output/edit-<n>.mp4`.
- Góp ý nhỏ kiểu "đổi chữ này", "dời đồ hoạ kia" → gợi ý người dùng sửa trong editor thay vì nhờ agent (nhanh, không tốn token).
- **Trước khi agent sửa `work/timeline.json`**: đọc lại file (editor có thể vừa lưu); **không đè phần tử có `edited: true` hoặc `locked: true`** trừ khi người dùng nói rõ; lưu xong tăng `rev` (dùng `timeline_v2.save`). Editor đang mở sẽ báo "có thay đổi mới" khi người dùng lưu tiếp.
- Khi tạo đồ hoạ (skill video-edit › hiệu ứng & đồ hoạ), với cảnh quan trọng (hook, số liệu, CTA) tạo thêm 1 phương án trong `variants` (cùng nội dung, bố cục/loại khác) để người dùng đổi bằng 1 click. Cấu trúc ở `engine/scripts/timeline_v2.py`.
- Xuất bản cuối từ bản đã chỉnh trong editor: `va render <ten>` như cũ (đọc đúng timeline đã lưu).
- **Tốc độ / khung hình** nằm trong `work/cut-plan.json` (và `timeline.editor`): `speed` (cả video, 1.2 = nhanh 20%), `speeds`/`zooms` = `[{start, end (giây gốc), rate | scale, x, y, mode: still|in|out}]`. `va apply-cuts` sinh `clips[].rate` / `clips[].zoom`; giọng giữ cao độ. Người dùng nói "nói nhanh lên chút", "zoom vào mặt đoạn này" → sửa các trường này rồi `va apply-cuts`. **Vùng mặt**: `va faces <ten>` → `work/faces.json` (editor tự quét khi mở).
- **Cảnh** (`timeline.scenes[]`, mỗi cảnh = 1 câu, neo `word_from`–`word_to`): editor tự chia khi mở lần đầu. Phần tử thuộc cảnh nào = theo thời điểm bắt đầu.
- **"làm theo ghi chú / yêu cầu trong editor"** → đọc `work/timeline.json`:
  - `scenes[].note` (ghi chú người dùng cho cảnh) → sửa đúng cảnh đó theo ghi chú (đồ hoạ, B-roll, chữ…), xong xoá `note` hoặc ghi kết quả vào `editor.banner`.
  - `scenes[].ai_request` (bấm ✨ Nhờ AI trong Storyboard) → **không thay bố cục đang dùng**; dựng 1–2 phương án mới và thêm vào `scenes[].variants` dạng `{"label": "…", "layout": "<tên bố cục tiếng Việt>", "ai": true, "graphics": [...], "broll": [...]}` (phần tử neo theo từ trong cảnh, cùng định dạng `graphics[]`/`broll[]`), đặt `ai_layout: true`, xoá `ai_request`. Người dùng tự chọn trong Storyboard.
  - Cuối cùng đặt `editor.banner` = 1 câu tóm tắt (ví dụ "Claude đã dựng 2 bố cục cho cảnh 3 và 7 — mở Storyboard, xem nhãn ✨"), lưu bằng `timeline_v2.save` để tăng `rev`. Editor đang mở: người dùng tải lại trang.

Âm thanh và màu riêng từng video: xem [am-thanh.md](am-thanh.md).
