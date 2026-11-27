---
name: video-research
description: Nghiên cứu video cùng ngành — tìm và chọn các video đáng học (về kịch bản, cách dựng, hoặc cả hai) theo ngành hàng, nền tảng, tài khoản/từ khoá; ghi mã RV-NN, link, ngày đăng, số liệu công khai, transcript có mốc thời gian nếu đọc được, khung hình, điểm đáng học; lưu kho dùng chung references/video-samples/ để các skill script-analysis, edit-analysis (công thức dựng) và edit-technique dùng lại. Dùng khi người dùng nói "nghiên cứu video cùng ngành", "xem đối thủ/kênh X dựng video thế nào", "tìm video mẫu để học", "lập kho video tham khảo", hoặc gõ /video-edit:video-research.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Nghiên cứu video cùng ngành

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio. Nghiên cứu **một lần**, các skill sau phân tích theo hai hướng:
kịch bản → **script-analysis**; cách dựng → **edit-analysis** (công thức dựng); kỹ thuật lẻ → **edit-technique**.

## 1. Brief nghiên cứu (hỏi gộp 1 lần)
- Brand (đọc `brand-kit/<b>/brand.md` để hiểu khách hàng, giọng, mục tiêu), ngành hàng.
- Nền tảng: TikTok / Reels / Facebook / YouTube Shorts.
- Tài khoản hoặc từ khoá muốn tham khảo, khoảng thời gian (mặc định 90 ngày gần nhất).
- Muốn học gì: kịch bản, cách dựng, hay cả hai. Số video cần chọn (mặc định 8–12).
Có kho cũ ở `references/video-samples/<b>/danh-sach.md` → đọc trước, chỉ tìm thêm phần còn thiếu.

## 2. Tìm và chọn video
- Dùng trình duyệt (Claude in Chrome nếu có, không thì trình duyệt trong app) mở trang tài khoản / kết quả tìm kiếm. Chỉ ghi điều **thực sự thấy**.
- Chọn video đáng học về nội dung hoặc cách dựng, **không chỉ theo lượt xem**; trộn video nổi bật và video bình thường cùng kênh để so.
- Video cần xem kỹ hình/tiếng: nhờ người dùng **tự tải file** (hoặc ghi màn hình) vào `references/video-samples/<b>/files/` — không tự tải video của người khác.

## 3. Ghi kho
Thư mục `references/video-samples/<b>/`:
- `danh-sach.md` — bảng: Mã (RV-01…) · Link · Kênh · Ngày đăng · Thời lượng · Số liệu thấy được (lượt xem, thích, bình luận, chia sẻ, ngày ghi) · Học về (Kịch bản / Dựng / Cả hai) · Điểm đáng học · Vì sao hợp brand · Truy cập được (hình/tiếng/chỉ trang).
- `RV-NN/` cho video có file trên máy:
  - `va analyze-ref <file> --brand <b>` → khung hình (contact.png, cuts.png), số cảnh, nhịp cắt; chép ảnh/`report.json` sang `RV-NN/`.
  - Transcript có mốc thời gian: tạo dự án tạm `va new _rv-nn <file> --brand <b>` rồi `va transcribe _rv-nn` (chạy nền); chép `work/transcript.json` thành `RV-NN/transcript.json` + bản đọc `transcript.md` ([mm:ss] câu). Xong xoá dự án tạm nếu người dùng đồng ý.
  - `ghi-chu.md`: Hook 0–3s, bố cục, phụ đề, B-roll, tiếng, hiệu ứng **quan sát được**; phần chưa xác định ghi rõ "chưa thấy/chưa nghe được".
- Video không có file: chỉ ghi dòng trong `danh-sach.md` + ghi chú từ trang công khai.

## 4. Báo cáo
Tóm tắt 5–8 dòng: số video, nhóm Format nổi bật, 3–5 điều đáng học về kịch bản, 3–5 điều về cách dựng, video nào nên phân tích kỹ.
Hỏi người dùng muốn đi tiếp: **script-analysis** / **edit-analysis** (công thức dựng) / **edit-technique**.

## Không làm
- Không coi lượt xem cao là bằng chứng một kỹ thuật dựng tạo ra hiệu quả.
- Không sao chép lời thoại, video, nhạc, logo của đơn vị khác; kho chỉ để học cách làm.
- Không bịa số liệu; số liệu ghi kèm ngày xem. Không ghi email, số điện thoại, thông tin cá nhân của người xem/bình luận.
