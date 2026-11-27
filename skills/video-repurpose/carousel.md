# Video → carousel

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va` (dùng đường dẫn đầy đủ nếu `va` không chạy). Chạy trong thư mục studio. Cần `work/timeline.json` (đã có transcript + đã cắt). Không cần dựng video trước.

## Các bước

1. **Đọc lời thoại**: `va carousel-text <ten>` → từng câu kèm giây trong video GỐC.
   Đọc thêm `input/script.txt` nếu có (thường gọn hơn lời nói).

2. **Viết nội dung** vào `work/carousel.json` (định dạng ở đầu `${CLAUDE_PLUGIN_ROOT}/engine/scripts/carousel.py`). Quy tắc:
   - **6–10 slide**: 1 `hook` → các slide nội dung → 1 `cta`. Nội dung: mỗi ý chính 1 `point`
     (đánh số nếu là mẹo/bước); có con số thì 1 `stat`; câu nói đắt giá → `quote`; trước CTA thường có
     1 `list` tóm tắt.
   - Viết lại cho **dạng đọc**, không chép nguyên lời nói: tiêu đề ≤ 8–10 từ, body ≤ 25 từ.
     Bỏ "à, thì, là, mình nghĩ là…". Giữ giọng văn của người dùng và theo `brand-kit/<brand>/brand.md` (xưng hô, thuật ngữ, CTA chuẩn).
   - **Không bịa** số liệu, tên, kết quả — chỉ dùng điều có trong video/kịch bản hoặc người dùng đưa.
   - Hook phải gây tò mò/hứa hẹn lợi ích; tô màu 1–3 chữ quan trọng bằng `**chữ**` (mỗi slide tối đa 1 cụm).
   - CTA phù hợp mục tiêu (theo dõi / lưu / bình luận từ khoá / nhắn tin) — hỏi người dùng nếu chưa rõ.
     `handle`: bỏ trống để lấy từ `brand.json > handle`; brand chưa có handle → hỏi rồi lưu vào brand.
   - Ảnh: hook nên có `"frame": <giây gốc>` — chọn lúc người nói nhìn thẳng camera, biểu cảm rõ
     (xem khung bằng `va gfx-still` hoặc trích khung từ raw). `point` có thể dùng `"image"` là B-roll ảnh
     hoặc `"frame"`. Không bắt buộc.

3. **Đưa người dùng duyệt nội dung chữ trước** (liệt kê slide dạng bảng: số — kiểu — tiêu đề — nội dung).

4. **Dựng ảnh**: `va carousel <ten>` → `output/carousel/slide-01.png …` + `tong-quan.png`.
   - Có cảnh báo "tràn chân trang" → rút gọn chữ slide đó, dựng lại.
   - **Tự xem** `tong-quan.png` và ít nhất slide hook bằng Read: chữ có đè lên phần quan trọng của ảnh nền,
     xuống dòng xấu (1 chữ mồ côi), sai dấu không. Sửa rồi dựng lại.
   - Gửi `tong-quan.png` + thư mục slide cho người dùng.

5. Sửa theo yêu cầu ("slide 3 ngắn lại", "đổi CTA thành bình luận 'TÀI LIỆU'", "thêm 1 slide về …") → sửa
   `carousel.json`, chạy lại bước 4. Màu/font/logo đổi trong `brand-kit/<brand>/brand.json` (dùng chung với video).

## Ghi chú kỹ thuật
- Mẫu giao diện: `carousel/style.css` (6 kiểu: hook, point, list, stat, quote, cta). Chữ tự co cho vừa khung.
- File HTML trung gian: `work/carousel.html` (mở bằng trình duyệt để xem nhanh).
- Xuất ảnh bằng Playwright (Chromium) — đã cài trong `.env`.
