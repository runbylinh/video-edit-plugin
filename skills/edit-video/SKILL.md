---
name: edit-video
description: Dựng trọn gói video dọc 9:16 từ video thô — hỏi brief, cắt lời vấp, phụ đề theo brand, B-roll, motion graphic, duyệt bởi video-qa, xuất MP4/CapCut, carousel. Dùng khi người dùng gõ /video-edit:edit-video, hoặc nói "dựng video", "edit video này", "làm trọn gói video".
argument-hint: <ten-video> [cứ làm luôn]
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Dựng video trọn gói

**Lệnh `va`** = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Nếu gõ `va` báo không tìm thấy, dùng đường dẫn đầy đủ đó.
Mọi lệnh chạy trong **thư mục studio** của người dùng (có file `.video-studio`). Luôn nói tiếng Việt, ngắn gọn.

## Bước 0 — Môi trường (chỉ làm khi cần)
1. `va doctor`. Báo "Chưa cài đặt" / ❌ công cụ → làm theo skill **setup**.
2. Chưa phải studio → hỏi người dùng muốn đặt studio ở đâu (gợi ý `~/Video Studio`), rồi `va studio-init <đường-dẫn>`
   và nhắc họ mở Claude Code tại thư mục đó cho các lần sau.
3. `va status` → xem có brand nào. **Chưa có brand thật** (chỉ `_mau`) → chạy skill **brand-setup** trước
   (học viên mới thường rơi vào trường hợp này).
4. `va drive status` → studio đã nối Google Drive (`Media Assets/02 Video`) chưa. Chưa nối → hỏi 1 câu có muốn nối không
   (skill **drive** mục A); không muốn thì bỏ qua, mọi bước dựng vẫn chạy.
5. `va sheet status` → đã nối Sheet "Hệ thống Dựng video" chưa (skill **sheet**). Đã nối → `va sheet pull-plan` + pull đầu phiên.

## Bước 1 — Brief (LUÔN hỏi trước khi làm, gộp thành 1 lần hỏi)
Dùng AskUserQuestion nếu có, hỏi những gì còn thiếu:
- **Brand** nào (liệt kê brand trong `brand-kit/`)
- **Kênh đăng**: TikTok / Reels / Shorts / Facebook
- **Độ dài mong muốn**: giữ nguyên nhịp / ≤ 60s / ≤ 90s
- **Phong cách**: theo brand.md / **chân thật — ít dấu hiệu AI** / phong cách đã học của brand (`va style list`) / năng động nhiều đồ hoạ / tối giản / học từ 3–5 video mẫu mới (skill **hoc-style**)
- **Mục tiêu / CTA**: theo dõi / lưu / comment từ khoá / nhắn tin / mua hàng
- **Đầu vào**: đường dẫn video thô (bắt buộc), kịch bản (nên có), B-roll riêng cho video này (tuỳ chọn).
  Người dùng đưa link Drive thay vì file → nhờ tải về máy (connector không tải được video) rồi đưa đường dẫn.
- **Chế độ**: duyệt từng bước (mặc định) hay "cứ làm luôn"
Rồi tạo dự án (chỉ SAO CHÉP file, không đụng file gốc):
`va new <ten> <video> --brand <b> --ten "<tên có dấu>" [--ct CT-…] --script <file> --broll <thư-mục> --platform <k> --length <giây> --style "<…>" --goal "<…>"`
Chọn **chân thật** → `--style chan-that` (tự áp thông số cắt, phụ đề, zoom, tiếng, nhạc; đọc [chan-that.md](chan-that.md) và làm theo ở mọi bước). Dự án đã có → `va style <ten> chan-that`.
Phong cách đã học (skill **hoc-style**) → `--style <id>` như trên; đọc `ghi_chu_nhin` trong `brand-kit/<b>/styles/<id>.json` và làm theo ở mọi bước.
Tên dự án: chữ thường không dấu, gạch ngang. `va new` tự cấp **mã việc VD-YYMMDD-NN** (tên thư mục/file trên Drive).
Việc từ Agent Content → luôn có `--ct`. Dự án đã có → `va status <ten>` và **làm tiếp từ bước dở**.
Đã nối Drive → hỏi có lưu video thô lên `01 Footage theo việc` không (skill **drive** mục B; làm song song, không chặn dựng).

Đọc `brand-kit/<brand>/brand.md` một lần để nắm giọng văn, quy tắc chữ, CTA chuẩn — dùng cho mọi chữ agent viết.

## Bước 2 — Quy trình

| # | Việc | Skill | Điểm dừng (chế độ duyệt) |
|---|---|---|---|
| 1 | Chép lời + cắt vấp, lặng, nói lặp | **cut-stumbles** | ⏸ Duyệt bảng cắt → xuất **bản cắt thô** `va render-cut <ten> --preview` → ⏸ người dùng xem bản cắt thô **trước khi** làm hiệu ứng |
| 2 | Phụ đề theo brand | **captions** | — |
| 3 | B-roll (dự án + thư viện brand) | **broll** | ⏸ Duyệt bảng B-roll + cảnh còn thiếu |
| 4 | Motion graphic theo brief/brand | **motion** | ⏸ Duyệt bảng đồ hoạ (gộp với bước 3 nếu được) |
| 4b | **Storyboard** (mục Storyboard bên dưới) | — | ⛔ **LUÔN dừng chờ duyệt storyboard rồi mới render**, kể cả chế độ "cứ làm luôn" và kể cả khi dựng lại sau góp ý |
| 5 | Bản xem thử `va render <ten> --preview` | — | — |
| 6 | **Duyệt chất lượng**: gọi subagent **video-qa** (Agent tool, subagent `video-edit:video-qa`) với tên dự án | — | Sửa các lỗi ❌ nó báo, dựng lại bản xem thử nếu có sửa. Ghi kết quả: `va sheet recap <ten> --buoc QA --qa "…"` |
| 7 | Gửi bản xem thử + tóm tắt QA cho người dùng, **mời mở editor** để tự chỉnh (mục Editor bên dưới) | — | ⏸ Góp ý → sửa → lặp |
| 8 | Xuất bản cuối | **export** | ⛔ **LUÔN hỏi**, kể cả chế độ "cứ làm luôn". Hỏi luôn: chỉ MP4 hay thêm bộ file cho CapCut. Người dùng duyệt → `va approve <ten> --nguoi "<tên>"` trước khi xuất |
| 9 | Carousel (hỏi có muốn không) | **carousel** | ⏸ Duyệt chữ slide |
| 9b | Biến thể hook / video trước-sau (hỏi có muốn không — hợp khi video chạy ads hoặc làm content khoe quy trình) | **bien-the** | ⏸ Duyệt câu hook |
| 10 | Bàn giao lên Drive `02 Final/<tháng>/<VD · tên>` (nếu đã nối Drive) | **drive** mục D | ⏸ Người dùng kéo file lên → agent đối chiếu `va drive link … --kiem` mới báo xong |

Chế độ "cứ làm luôn": bỏ qua các ⏸, chỉ dừng ở ⛔. Vẫn chạy video-qa.

## Storyboard — bắt buộc trước mọi lần render
Trước `va render` (bản xem thử lẫn bản cuối, lần đầu lẫn dựng lại), trình người dùng **storyboard** và chờ duyệt:
- **Một ảnh tờ storyboard**: mỗi cảnh 1 khung hình chụp từ nguồn (`va gfx-still <ten> <giây>` hoặc ffmpeg), đánh số cảnh, ghép thành lưới; gửi ảnh cho người dùng.
- **Bảng cảnh**, mỗi dòng: # · thời điểm trong video · mốc cắt nguồn · lời thoại (rút gọn) · hình (người nói / màn hình / khung minh hoạ) · đồ hoạ + từ khoá highlight · tiếng hiệu ứng · chuyển cảnh vào cảnh.
- Kèm tổng thời lượng, vì sao các đoạn nối liền mạch (không nhặt rời rạc), những gì còn thiếu (cảnh quay, ảnh, tư liệu).
- Người dùng sửa storyboard → cập nhật rồi trình lại. Chỉ render khi người dùng nói duyệt.
Video ghép từ buổi học/livestream dài: ưu tiên một mạch nói liền, chỉ bỏ câu đệm; tránh nhặt câu ở nhiều chỗ xa nhau.
Đã nối Sheet: các lệnh `va` tự xếp hàng ghi tab 01 / 03 — **`va sheet push` ở mỗi ⏸, sau QA, và trước khi kết thúc** (skill **sheet** mục B).
Góp ý cần sửa → `va sheet recap <ten> --buoc Sửa --gop-y "…" --trang-thai "Cần sửa"`.

## Editor — người dùng tự chỉnh, không tốn token
- Sau bản xem thử: chạy nền `va editor <ten> --no-open` (cổng 5188, tăng dần nếu bận) rồi mở http://localhost:5188 trong ô trình duyệt của app (preview_start với url). Không có ô trình duyệt thì bỏ `--no-open` để mở trình duyệt mặc định.
- Trong editor người dùng: sửa chữ/màu/vị trí/kích cỡ, kéo thời điểm trên timeline, đổi phương án bố cục, đổi màu cả video, sửa chữ phụ đề, ẩn/xoá, Lưu, Xem thử/Render ra `output/edit-<n>.mp4`.
- Góp ý nhỏ kiểu "đổi chữ này", "dời đồ hoạ kia" → gợi ý người dùng sửa trong editor thay vì nhờ agent (nhanh, không tốn token).
- **Trước khi agent sửa `work/timeline.json`**: đọc lại file (editor có thể vừa lưu); **không đè phần tử có `edited: true` hoặc `locked: true`** trừ khi người dùng nói rõ; lưu xong tăng `rev` (dùng `timeline_v2.save`). Editor đang mở sẽ báo "có thay đổi mới" khi người dùng lưu tiếp.
- Khi tạo đồ hoạ (skill motion), với cảnh quan trọng (hook, số liệu, CTA) tạo thêm 1 phương án trong `variants` (cùng nội dung, bố cục/loại khác) để người dùng đổi bằng 1 click. Cấu trúc ở `engine/scripts/timeline_v2.py`.
- Xuất bản cuối từ bản đã chỉnh trong editor: `va render <ten>` như cũ (đọc đúng timeline đã lưu).
- **Âm thanh / màu riêng từng video** (editor ghi, render đọc): `timeline.audio` = `{voice, music, sfx}` (1 = giữ nguyên); `timeline.music` = `{file: "input/music/x.mp3" | "brand/music/x.mp3", volume, duck, fadeOut}` (null = không nhạc, thiếu = theo brand); `timeline.color` = `{brightness, contrast, saturate, warmth (−1 lạnh … +0,35 ấm), smooth (làm mịn da 0–1), vignette (tối viền 0–0,7)}` đè `brand.color_grade`. Người dùng nói "sáng lên", "mịn da", "nhạc nhỏ lại"… → sửa các trường này (hoặc gợi ý họ kéo trong tab Âm thanh / Màu & da).
- **Tốc độ / khung hình** nằm trong `work/cut-plan.json` (và `timeline.editor`): `speed` (cả video, 1.2 = nhanh 20%), `speeds`/`zooms` = `[{start, end (giây gốc), rate | scale, x, y, mode: still|in|out}]`. `va apply-cuts` sinh `clips[].rate` / `clips[].zoom`; giọng giữ cao độ. Người dùng nói "nói nhanh lên chút", "zoom vào mặt đoạn này" → sửa các trường này rồi `va apply-cuts`. **Vùng mặt**: `va faces <ten>` → `work/faces.json` (editor tự quét khi mở).
- **Cảnh** (`timeline.scenes[]`, mỗi cảnh = 1 câu, neo `word_from`–`word_to`): editor tự chia khi mở lần đầu. Phần tử thuộc cảnh nào = theo thời điểm bắt đầu.
- **"làm theo ghi chú / yêu cầu trong editor"** → đọc `work/timeline.json`:
  - `scenes[].note` (ghi chú người dùng cho cảnh) → sửa đúng cảnh đó theo ghi chú (đồ hoạ, B-roll, chữ…), xong xoá `note` hoặc ghi kết quả vào `editor.banner`.
  - `scenes[].ai_request` (bấm ✨ Nhờ AI trong Storyboard) → **không thay bố cục đang dùng**; dựng 1–2 phương án mới và thêm vào `scenes[].variants` dạng `{"label": "…", "layout": "<tên bố cục tiếng Việt>", "ai": true, "graphics": [...], "broll": [...]}` (phần tử neo theo từ trong cảnh, cùng định dạng `graphics[]`/`broll[]`), đặt `ai_layout: true`, xoá `ai_request`. Người dùng tự chọn trong Storyboard.
  - Cuối cùng đặt `editor.banner` = 1 câu tóm tắt (ví dụ "Claude đã dựng 2 bố cục cho cảnh 3 và 7 — mở Storyboard, xem nhãn ✨"), lưu bằng `timeline_v2.save` để tăng `rev`. Editor đang mở: người dùng tải lại trang.

## Style có sẵn: Giấy nhàu 3 vùng
Video cắt từ buổi học / livestream có chiếu màn hình, kiểu tự nhiên: dùng template `templates/video-styles/giay-nhau-3-vung/` (README trong đó). Nền giấy trắng nhàu, khung người nói ngang ở giữa, màn hình và 4 kiểu sơ đồ (hub, pipeline, compare, steps) là cảnh riêng, phụ đề 1 dòng, từ khoá khối hồng. Vẫn trình storyboard trước khi dựng.

## Gu kênh, template, QA tự động
- **Dự án có phong cách** (`project.json > style_preset`, xem `va status`): đọc file quy tắc tương ứng trong skill này (chan-that → [chan-that.md](chan-that.md)) — quy tắc phong cách **thắng** gợi ý "thêm đồ hoạ cho đỡ trống".
- **Trước khi dựng:** đọc `brand-kit/<brand>/ho-so-kenh.md` (hồ sơ kênh tự học từ những gì người dùng đã sửa) và làm theo.
- Bước 4 (motion): có thể chạy `va gfx-suggest <ten> --apply` làm khung đồ hoạ theo vai trò câu rồi chỉnh chữ cho hay; hoặc người dùng chọn template: `va template apply <ten> <id>` rồi viết lại ô chữ theo `work/template-fit.md`.
- Bước 6 (QA): chạy `va qa <ten> --fix` trước (lỗi kỹ thuật, tự sửa an toàn), rồi mới gọi subagent video-qa.
- Người dùng muốn nhanh, không hỏi → skill **tu-lai**. Video dài nhiều đoạn → skill **video-dai**.

## Nguyên tắc
- Không sửa/ghi đè file trong `input/`, brand kit (trừ khi người dùng bảo cập nhật brand), hay file gốc người dùng đưa.
- Góp ý giữa chừng → sửa đúng file nguồn rồi chạy lại từ bước bị ảnh hưởng
  (đổi cắt → apply-cuts → captions → broll-apply → render; B-roll/đồ hoạ neo theo từ nên tự bám lại).
- Lệnh lâu (transcribe, render, export) chạy nền; báo tiến độ 1 câu.
- Cuối mỗi bước: 1–2 câu đã làm gì / người dùng cần xem gì. Kết thúc: `va status <ten>` + `va bien-lai <ten>` (thời gian máy + token ước tính, 2 dòng) + đường dẫn file đầu ra
  (+ link thư mục Drive Final nếu đã bàn giao — chỉ khi `va drive link` báo ✅).
- **Không có video thô**, chỉ có website/app cần làm video giới thiệu → skill **promo** (bộ shotcraft đi kèm plugin).
- Chạy lẻ ("chỉ cắt vấp", "làm lại carousel") → gọi thẳng skill con.
