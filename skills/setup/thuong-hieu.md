# Tạo / cập nhật brand kit

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Brand kit nằm ở `brand-kit/<brand>/` trong studio:
`brand.json` (con số cho máy: màu, cỡ chữ, vị trí, logo, nhạc, zoom, chỉnh màu) + `brand.md` (giọng văn, quy tắc chữ, CTA —
cho agent đọc) + `logo/ fonts/ music/ broll/ style-refs/`. Mẫu đầy đủ: `brand-kit/_mau/`.

## A. Tạo brand mới (học viên chưa có bộ nhận diện — làm từng bước, đừng hỏi dồn)
1. Hỏi tên thương hiệu + lĩnh vực + kênh đăng. Tạo: `va brand-new <ten-khong-dau>`.
2. **Màu** — theo thứ tự ưu tiên:
   - Có logo / ảnh bộ nhận diện → người dùng kéo-thả file vào chat → chép vào `logo/` → `va brand-colors <ảnh>`
     → đề xuất primary/secondary/highlight từ kết quả.
   - Có website / fanpage → hỏi 1–2 màu họ nhận ra.
   - Chưa có gì → đề xuất 3 bộ màu hợp lĩnh vực (mỗi bộ: primary, secondary tối, highlight) để họ chọn.
   Kiểm tra độ tương phản: chữ trắng trên `captions.highlightColor` hoặc chữ `highlightTextColor` phải đọc rõ.
3. **Logo**: PNG nền trong suốt → `logo/logo.png`, bật `"logo": {"file": "logo/logo.png", "position": "top-right", "width": 180, "margin": 60, "opacity": 0.95}`.
   Không có → để `null` (không sao).
4. **Font**: mặc định Be Vietnam Pro (đủ dấu). Font riêng → chép vào `fonts/`, đặt `font.file` + `font.family`,
   rồi KIỂM TRA dấu tiếng Việt bằng ảnh gallery (bước 7).
5. **Nhạc nền**: chỉ nhạc có quyền sử dụng → `music/`, bật `"music": {"file": "music/<tên>.mp3", "volume": 0.12, "duck": 0.45, "fadeOut": 1.5}`.
   **Tiếng hiệu ứng (SFX)**: file whoosh/pop/tick/ding có quyền sử dụng → `music/sfx/` (Drive: `va drive import sfx`), rồi
   `sfx.enabled: true` và sửa `sfx.map` cho khớp tên file (loại đồ hoạ → file). Không có file → để `enabled: false`.
6. **brand.md** — phỏng vấn ngắn rồi điền: xưng hô, tính cách giọng văn, thuật ngữ giữ nguyên, quy tắc viết hoa/số,
   từ cấm, CTA mặc định, handle (`brand.json > handle`).
7. **Xem thử**: `va gfx-gallery --brand <ten>` → gửi `brand-kit/<ten>/graphics-gallery.png` để người dùng duyệt màu/font.
8. Gợi ý bước sau: thêm B-roll dùng chung vào `broll/` (cảnh sản phẩm, cửa hàng, team…) và 1–3 video mẫu vào `style-refs/`.
   Studio đã nối Drive (`va drive status`) → lấy từ Drive thay vì hỏi file: logo ở `01 Ảnh/01 Source thô/01 Logo & nhận diện`,
   B-roll / nhạc nền / video tham khảo ở `02 Video/01 Source thô/…` — skill **setup › Drive** mục C (`va drive compare` → người dùng
   tải → `va drive import`).

## B. Học phong cách từ video mẫu ("làm giống video này")
1. Chép video mẫu vào `brand-kit/<b>/style-refs/` (sao chép, không di chuyển).
2. `va analyze-ref <video> --brand <b>` → `style-refs/_phan-tich/<tên>/`: report.json (nhịp cắt), contact.png,
   cuts.png, palette.png.
3. **Xem các ảnh** (Read). Nhận xét: nhịp cắt (giây/cảnh), phụ đề (vị trí, cỡ, in hoa, kiểu nhấn, màu, viền),
   màu chủ đạo, đồ hoạ hay dùng, có logo/lower-third không.
4. Đề xuất thay đổi brand.json + brand.md dạng bảng **trước → sau**; người dùng đồng ý mới ghi.
   Nhịp nhanh (< 2s/cảnh) → `zoom.intensity` cao hơn, ghi vào brand.md "nhịp dựng nhanh, nhiều B-roll".

## C. Cập nhật brand có sẵn
Dịch lời người dùng sang khoá trong brand.json (bảng trong `brand-kit/_mau/brand.json > _huong_dan`). Sau khi sửa: chạy lại
`va gfx-gallery --brand <b>`. Video đã dựng KHÔNG tự đổi — muốn áp dụng thì dựng lại.

## Lưu ý
- Mỗi khách hàng một brand riêng. Không chép logo/B-roll của brand này sang brand khác.
- Tên folder brand: chữ thường không dấu, gạch ngang (`ka-coffee`, `gamo`).
