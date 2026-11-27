# Video promo sản phẩm (bộ công cụ shotcraft)

Phân vai với các skill khác của video-edit:
- **Có video thô người nói** (talking-head, buổi học, review) → skill `video-edit` (cắt vấp, phụ đề, B-roll, motion). Không dùng skill này.
- **Không có footage, chỉ có sản phẩm số** (web, app, dashboard, landing page) → skill này.
- Muốn **một cảnh động lẻ** kiểu shot card chèn vào video talking-head → làm cảnh đó bằng skill này, xuất MP4,
  rồi đưa vào `broll` như một clip B-roll.

## Bước 0 — Chuẩn bị shotcraft (chỉ làm khi cần)
Bộ công cụ nằm trong plugin: `${CLAUDE_PLUGIN_ROOT}/shotcraft` (bản Run By Linh chỉnh từ video-shotcraft, Apache-2.0 —
xem `LICENSE`, `NOTICE`; tài liệu đã tiếng Việt). Vì thư mục plugin bị thay mỗi lần cập nhật, chép ra chỗ làm việc cố định
rồi cài thư viện ở đó (`SC=$HOME/.video-agent/shotcraft`):
```bash
SRC="${CLAUDE_PLUGIN_ROOT}/shotcraft"; SC="$HOME/.video-agent/shotcraft"
if ! cmp -s "$SRC/.rbl-version" "$SC/.rbl-version"; then
  mkdir -p "$SC" && rsync -a --delete --exclude node_modules "$SRC/" "$SC/"
  (cd "$SC/template" && npm ci --no-audit --no-fund)
fi
```
Cần Node 18+ (`node -v`) và FFmpeg (dùng chung runtime `~/.video-agent` nếu đã chạy `va doctor`).
Workbench cần thì cài lần đầu: `cd "$SC/workbench" && npm ci --no-audit --no-fund`.

## Bước 1 — Brief (hỏi gộp 1 lần, chỉ hỏi phần còn thiếu)
- **Sản phẩm**: link web chạy được, thư mục dự án (có `npm run dev`) hoặc bộ ảnh chụp màn hình.
- **Khung hình**: 9:16 1080×1920 (TikTok/Reels/Shorts — mặc định) hay 16:9 1920×1080 (YouTube, web, slide).
  Mẫu Ink Press của shotcraft chỉ có 16:9; muốn 9:16 thì dùng chế độ tự do và báo trước điều này.
- **Brand**: brand trong `brand-kit/` của studio (nếu có) — lấy màu, font, logo, giọng văn từ `brand.json`/`brand.md`.
- **Độ dài**, **thông điệp chính / CTA**, **nhạc nền** (file riêng hay chọn trong 5 bài có sẵn của shotcraft).
- **Chế độ**: dùng mẫu Ink Press / tự do (agent tự quyết, chạy liền) / cùng làm (duyệt brief → hướng hình → map cảnh → storyboard).
  Người dùng đã nói "cứ làm luôn" = chế độ tự do.

## Bước 2 — Chạy shotcraft
Đọc `$SC/SKILL.md` và làm theo đúng quy trình trong đó; mọi đường dẫn tương đối trong tài liệu
(`references/…`, `template/…`, `demos/…`, `assets/…`, `workbench/…`) tính từ `$SC`. Đặt dự án tại
`<studio>/promo/<ten>/` (tên chữ thường không dấu, gạch ngang). **Quy tắc RBL đè lên quy tắc gốc:**

1. **Chữ trên video tiếng Việt**, có dấu đầy đủ; font phải hiển thị đủ dấu (mặc định Be Vietnam Pro nếu brand không
   chỉ định). Tiêu đề **không viết hoa toàn bộ** — viết thường như câu.
2. **Màu và font**: shotcraft lấy màu từ chính sản phẩm. Sản phẩm của brand đang làm → khớp với brand kit; khi hai
   bên lệch nhau thì ưu tiên brand kit cho chữ, CTA, logo, màn kết.
3. **Tiếng hiệu ứng**: không dùng file nào brand đã cấm (đọc `brand.json > sfx`; với RBL: không `ting`, không `woosh`,
   chỉ dùng pop). Tiếng tải từ Freesound chỉ lấy giấy phép CC0 (hoặc CC BY khi người dùng đồng ý ghi nguồn),
   kiểm file không có giọng nói trước khi dùng.
4. **Dữ liệu trong ảnh chụp**: che hoặc thay mọi tên khách, email, số điện thoại, doanh thu thật, link Sheet/Drive
   nội bộ bằng dữ liệu mẫu **trước khi** chụp.
5. **Không tự đăng lên mạng xã hội.** Việc đăng thuộc tab 05 Distribution của Agent Content.
6. Duyệt cuối: ngoài bước kiểm độc lập của shotcraft, gọi subagent `video-edit:video-qa` với đường dẫn file xem thử
   để soát chính tả, chữ tràn, đúng brand.

## Bước 3 — Bàn giao
- Xuất MP4 (khi có nhạc: một bản có nhạc + một bản chỉ tiếng hiệu ứng, đúng như shotcraft làm).
- Chỉnh tiếp: shotcraft mở Motion Workbench (`http://localhost:5198`) để sửa chữ/màu/tốc độ trên trình duyệt;
  (`node "$SC/workbench/scripts/open.mjs" <thư mục dự án>`). Không có file dự án CapCut cho video promo.
- Việc đến từ Agent Content (có mã CT-…) → ghi đường dẫn file vào phiếu tab 04 Production. Studio đã nối Drive
  → đưa MP4 vào `02 Final/<tháng>/` theo skill **setup › Drive** mục D (đặt tên `<CT hoặc ngày> · <tên>`).

## Trùng với phần có sẵn — dùng cái nào
| Việc | Dùng |
|---|---|
| Chuyển cảnh, chữ to, số nhảy trên video người nói | `motion` (28 component theo brand, neo theo lời nói) |
| Cảnh động phức tạp trên giao diện sản phẩm (camera 3D, bóc lớp UI, chữ bay đường hầm…) | shotcraft |
| Phụ đề theo từng từ cho video người nói | `captions` |
| Tiếng hiệu ứng | thư viện SFX của brand trước; thiếu mới tìm Freesound bằng `sfx-source.py` của shotcraft |
| Duyệt chất lượng | `video-qa` (cả hai luồng) |
| File chỉnh tiếp | `export` (bộ lớp CapCut/Premiere) cho video người nói; Motion Workbench cho promo |
