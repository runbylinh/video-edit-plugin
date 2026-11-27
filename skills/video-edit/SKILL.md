---
name: video-edit
description: Skill dựng video chính (một skill, nhiều chức năng) — dựng trọn gói video dọc 9:16 từ source và storyboard đã duyệt, hoặc chỉ làm một chức năng — cắt ghép (lời vấp, khoảng lặng, nói lặp), phụ đề theo brand, B-roll, hiệu ứng & đồ hoạ (motion graphic, chuyển cảnh, zoom), âm thanh (nhạc, SFX, âm lượng), xuất MP4/bộ file CapCut, editor tự chỉnh, tự lái không hỏi, video promo không cần footage. Dùng khi người dùng nói "dựng video", "edit video này", "cắt lời vấp", "thêm phụ đề", "chèn B-roll", "thêm chữ/hiệu ứng/chuyển cảnh", "nhạc nhỏ lại", "xuất video", "xuất cho CapCut", "mở editor", "tự lái", "làm video giới thiệu website/app", hoặc gõ /video-edit:video-edit.
argument-hint: <ten-video> [cứ làm luôn]
allowed-tools: Bash, Read, Write, Edit, Agent
---

# Edit Video — skill dựng chính

**Lệnh `va`** = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Nếu gõ `va` báo không tìm thấy, dùng đường dẫn đầy đủ đó.
Mọi lệnh chạy trong **thư mục studio** của người dùng (có file `.video-studio`). Luôn nói tiếng Việt, ngắn gọn.

## Chức năng — chỉ đọc file của chức năng đang làm
| Chức năng | File | Khi nào |
|---|---|---|
| Cắt ghép | [cat-ghep.md](cat-ghep.md) | chép lời, cắt vấp/lặng/nói lặp, sắp cảnh, nhịp |
| Phụ đề và chữ | [phu-de.md](phu-de.md) | phụ đề theo từng từ, font, màu, từ khoá |
| Hình ảnh và B-roll | [b-roll.md](b-roll.md) | chèn B-roll, ảnh minh hoạ theo câu |
| Hiệu ứng và đồ hoạ | [hieu-ung.md](hieu-ung.md) | motion graphic, zoom, chuyển cảnh, SFX đi kèm |
| Âm thanh | [am-thanh.md](am-thanh.md) | lời thoại, nhạc nền, SFX, âm lượng |
| Xuất file | [xuat-file.md](xuat-file.md) | MP4 cuối, bộ file có lớp cho CapCut/Premiere, .srt |
| Editor (người dùng tự chỉnh) | [editor.md](editor.md) | mở editor, làm theo ghi chú/"Nhờ AI" trong editor |
| Tự lái | [tu-lai.md](tu-lai.md) | ra bản xem thử không dừng hỏi, thư mục thả video |
| Promo không cần footage | [promo.md](promo.md) | video giới thiệu website/app/khoá học |
| Phong cách chân thật | [chan-that.md](chan-that.md) | dự án `style_preset = chan-that` |
Yêu cầu lẻ ("chỉ cắt vấp", "thêm phụ đề", "nhạc nhỏ lại") → đọc đúng file chức năng đó và làm, không chạy cả quy trình.
Tất cả chức năng dùng chung một timeline (`work/timeline.json`), transcript và bảng cắt — không render riêng sau mỗi thao tác.

## Bước 0 — Môi trường (chỉ làm khi cần)
1. `va doctor`. Báo "Chưa cài đặt" / ❌ công cụ → làm theo skill **setup**.
2. Chưa phải studio → hỏi người dùng muốn đặt studio ở đâu (gợi ý `~/Video Studio`), rồi `va studio-init <đường-dẫn>`
   và nhắc họ mở Claude Code tại thư mục đó cho các lần sau.
3. `va status` → xem có brand nào. **Chưa có brand thật** (chỉ `_mau`) → chạy skill **setup › thương hiệu** trước
   (học viên mới thường rơi vào trường hợp này).
4. `va drive status` → studio đã nối Google Drive (`Media Assets/02 Video`) chưa. Chưa nối → hỏi 1 câu có muốn nối không
   (skill **setup › Drive** mục A); không muốn thì bỏ qua, mọi bước dựng vẫn chạy.
5. `va sheet status` → đã nối Sheet "Hệ thống Dựng video" chưa (skill **setup › Sheet**). Đã nối → `va sheet pull-plan` + pull đầu phiên.

## Bước 1 — Brief (LUÔN hỏi trước khi làm, gộp thành 1 lần hỏi)
Dùng AskUserQuestion nếu có, hỏi những gì còn thiếu:
- **Brand** nào (liệt kê brand trong `brand-kit/`)
- **Kênh đăng**: TikTok / Reels / Shorts / Facebook
- **Độ dài mong muốn**: giữ nguyên nhịp / ≤ 60s / ≤ 90s
- **Phong cách**: theo brand.md / **chân thật — ít dấu hiệu AI** / phong cách đã học của brand (`va style list`) / năng động nhiều đồ hoạ / tối giản / học từ 3–5 video mẫu mới (skill **edit-analysis**)
- **Mục tiêu / CTA**: theo dõi / lưu / comment từ khoá / nhắn tin / mua hàng
- **Đầu vào**: đường dẫn video thô (bắt buộc), kịch bản (nên có), B-roll riêng cho video này (tuỳ chọn).
  Người dùng đưa link Drive thay vì file → nhờ tải về máy (connector không tải được video) rồi đưa đường dẫn.
- **Chế độ**: duyệt từng bước (mặc định) hay "cứ làm luôn"
Rồi tạo dự án (chỉ SAO CHÉP file, không đụng file gốc):
`va new <ten> <video> --brand <b> --ten "<tên có dấu>" [--ct CT-…] --script <file> --broll <thư-mục> --platform <k> --length <giây> --style "<…>" --goal "<…>"`
Chọn **chân thật** → `--style chan-that` (tự áp thông số cắt, phụ đề, zoom, tiếng, nhạc; đọc [chan-that.md](chan-that.md) và làm theo ở mọi bước). Dự án đã có → `va style <ten> chan-that`.
Phong cách đã học (skill **edit-analysis**) → `--style <id>` như trên; đọc `ghi_chu_nhin` trong `brand-kit/<b>/styles/<id>.json` và làm theo ở mọi bước.
Tên dự án: chữ thường không dấu, gạch ngang. `va new` tự cấp **mã việc VD-YYMMDD-NN** (tên thư mục/file trên Drive).
Việc từ Agent Content → luôn có `--ct`. Dự án đã có → `va status <ten>` và **làm tiếp từ bước dở**.
Đã nối Drive → hỏi có lưu video thô lên `01 Footage theo việc` không (skill **setup › Drive** mục B; làm song song, không chặn dựng).

Đọc `brand-kit/<brand>/brand.md` một lần để nắm giọng văn, quy tắc chữ, CTA chuẩn — dùng cho mọi chữ agent viết.

## Bước 2 — Quy trình

| # | Việc | Chức năng / skill | Điểm dừng (chế độ duyệt) |
|---|---|---|---|
| 1 | Chép lời + cắt vấp, lặng, nói lặp | [cat-ghep.md](cat-ghep.md) | ⏸ Duyệt bảng cắt → xuất **bản cắt thô** `va render-cut <ten> --preview` → ⏸ người dùng xem bản cắt thô **trước khi** làm hiệu ứng |
| 2 | Phụ đề theo brand | [phu-de.md](phu-de.md) | — |
| 3 | B-roll (dự án + thư viện brand) | [b-roll.md](b-roll.md) | ⏸ Duyệt bảng B-roll + cảnh còn thiếu |
| 4 | Motion graphic theo brief/brand | [hieu-ung.md](hieu-ung.md) + [am-thanh.md](am-thanh.md) | ⏸ Duyệt bảng đồ hoạ (gộp với bước 3 nếu được) |
| 4b | **Storyboard** | **video-storyboard** | ⛔ **LUÔN dừng chờ duyệt storyboard rồi mới render**, kể cả chế độ "cứ làm luôn" và kể cả khi dựng lại sau góp ý |
| 5 | Bản xem thử `va render <ten> --preview` | — | — |
| 6 | **Duyệt chất lượng**: gọi subagent **video-qa** (Agent tool, subagent `video-edit:video-qa`) với tên dự án | — | Sửa các lỗi ❌ nó báo, dựng lại bản xem thử nếu có sửa. Ghi kết quả: `va sheet recap <ten> --buoc QA --qa "…"` |
| 7 | Gửi bản xem thử + tóm tắt QA cho người dùng, **mời mở editor** để tự chỉnh | [editor.md](editor.md) | ⏸ Góp ý → sửa → lặp |
| 8 | Xuất bản cuối | [xuat-file.md](xuat-file.md) | ⛔ **LUÔN hỏi**, kể cả chế độ "cứ làm luôn". Hỏi luôn: chỉ MP4 hay thêm bộ file cho CapCut. Người dùng duyệt → `va approve <ten> --nguoi "<tên>"` trước khi xuất |
| 9 | Carousel (hỏi có muốn không) | **video-repurpose › carousel** | ⏸ Duyệt chữ slide |
| 9b | Biến thể hook / video trước-sau (hỏi có muốn không — hợp khi video chạy ads hoặc làm content khoe quy trình) | **video-repurpose › biến thể** | ⏸ Duyệt câu hook |
| 10 | Bàn giao lên Drive `02 Final/<tháng>/<VD · tên>` (nếu đã nối Drive) | **setup › Drive** mục D | ⏸ Người dùng kéo file lên → agent đối chiếu `va drive link … --kiem` mới báo xong |

Chế độ "cứ làm luôn": bỏ qua các ⏸, chỉ dừng ở ⛔. Vẫn chạy video-qa.

## Storyboard — bắt buộc trước mọi lần render
Trước `va render` (xem thử lẫn bản cuối, lần đầu lẫn dựng lại): chạy skill **video-storyboard** (khung hình từng cảnh + bảng cảnh + trang HTML) và ⛔ chờ duyệt.
Đã nối Sheet: các lệnh `va` tự xếp hàng ghi tab 01 / 03 — **`va sheet push` ở mỗi ⏸, sau QA, và trước khi kết thúc** (skill **setup › Sheet** mục B).
Góp ý cần sửa → `va sheet recap <ten> --buoc Sửa --gop-y "…" --trang-thai "Cần sửa"`.

## Style có sẵn: Giấy nhàu 3 vùng
Video cắt từ buổi học / livestream có chiếu màn hình, kiểu tự nhiên: dùng template `templates/video-styles/giay-nhau-3-vung/` (README trong đó). Nền giấy trắng nhàu, khung người nói ngang ở giữa, màn hình và 4 kiểu sơ đồ (hub, pipeline, compare, steps) là cảnh riêng, phụ đề 1 dòng, từ khoá khối hồng. Vẫn trình storyboard trước khi dựng.

## Gu kênh, template, QA tự động
- **Dự án có phong cách** (`project.json > style_preset`, xem `va status`): đọc file quy tắc tương ứng trong skill này (chan-that → [chan-that.md](chan-that.md)) — quy tắc phong cách **thắng** gợi ý "thêm đồ hoạ cho đỡ trống".
- **Trước khi dựng:** đọc `brand-kit/<brand>/ho-so-kenh.md` (hồ sơ kênh tự học từ những gì người dùng đã sửa) và làm theo.
- Bước 4 (motion): có thể chạy `va gfx-suggest <ten> --apply` làm khung đồ hoạ theo vai trò câu rồi chỉnh chữ cho hay; hoặc người dùng chọn template: `va template apply <ten> <id>` rồi viết lại ô chữ theo `work/template-fit.md`.
- Bước 6 (QA): chạy `va qa <ten> --fix` trước (lỗi kỹ thuật, tự sửa an toàn), rồi mới gọi subagent video-qa.
- Người dùng muốn nhanh, không hỏi → [tu-lai.md](tu-lai.md). Video dài nhiều đoạn → skill **video-repurpose** (tách clip).

## Nguyên tắc
- Không sửa/ghi đè file trong `input/`, brand kit (trừ khi người dùng bảo cập nhật brand), hay file gốc người dùng đưa.
- Góp ý giữa chừng → sửa đúng file nguồn rồi chạy lại từ bước bị ảnh hưởng
  (đổi cắt → apply-cuts → captions → broll-apply → render; B-roll/đồ hoạ neo theo từ nên tự bám lại).
- Lệnh lâu (transcribe, render, export) chạy nền; báo tiến độ 1 câu.
- Cuối mỗi bước: 1–2 câu đã làm gì / người dùng cần xem gì. Kết thúc: `va status <ten>` + `va bien-lai <ten>` (thời gian máy + token ước tính, 2 dòng) + đường dẫn file đầu ra
  (+ link thư mục Drive Final nếu đã bàn giao — chỉ khi `va drive link` báo ✅).
- **Không có video thô**, chỉ có website/app cần làm video giới thiệu → [promo.md](promo.md) (bộ shotcraft đi kèm plugin).
- Chưa có video, mới có ý tưởng → skill **video-script** (dự án chờ footage, kịch bản ở `brief/script.md`). Source thô lộn xộn nhiều file → **source-analysis** trước.
- Cần bản 4:5 / 1:1 / 16:9 cho Feed hoặc YouTube → `va render <ten> --ti-le 4:5` (bản phụ, giữ bản 9:16) — skill **video-repurpose** (đổi tỉ lệ).
- Video đã đăng có số liệu → skill **video-performance**. Toàn bộ 10 nhóm skill và thư mục: `${CLAUDE_PLUGIN_ROOT}/workflows/quy-trinh.md`.
