---
name: video-performance
description: Đánh giá hiệu quả video đã đăng — đọc số liệu (file xuất, ảnh chụp báo cáo, connector được cấp quyền) gồm lượt xem, tiếp cận, thời gian xem trung bình, giữ chân, xem hết, thích, bình luận, chia sẻ, lưu, click/lead/đơn; so với video cùng điều kiện; đối chiếu đoạn rơi người xem với kịch bản, timeline và công thức dựng; đề xuất 1–3 thử nghiệm và cách cải tiến công thức (phiên bản thử, không ghi đè). Lưu báo cáo projects/<ten>/performance/. Dùng khi người dùng nói "video này chạy thế nào", "đánh giá video đã đăng", "vì sao video ít view", "nên sửa gì cho video sau", hoặc gõ /video-edit:video-performance.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Đánh giá hiệu quả video và cải tiến

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio. Đã cài Agent Content (`content-agent:track`) → số liệu tab 06 Performance là nguồn chính, đọc từ đó.

## 1. Dữ liệu
- Dự án (`va status <ten>`): video thành phẩm, `brief/script.md` hoặc `input/script.*`, `work/timeline.json`, công thức đã dùng (`project.json > style_preset`, mã KB/CD nếu có).
- Số liệu người dùng đưa: link bài, ảnh chụp/CSV từ TikTok Studio, Business Suite, YouTube Studio; ads qua connector Meta Ads/TikTok Ads nếu có quyền. Lưu bản sao vào `performance/` (chỉ số, không thông tin cá nhân người xem).
- Ghi rõ: kênh, ngày đăng, kỳ đo (48 giờ / 7 ngày), tự nhiên hay quảng cáo, mục tiêu. **Thiếu số nào để trống, không tự điền.**

## 2. Phân tích
| Nhóm | Đọc gì |
|---|---|
| Phân phối | lượt xem, tiếp cận, nguồn traffic |
| Giữ chân | thời gian xem TB so với thời lượng, % xem hết, điểm rơi trên biểu đồ giữ chân |
| Phản hồi | thích, bình luận (đọc nội dung), chia sẻ, lưu |
| Kết quả | click, lead, đơn (khi có tracking) |
- So với video **cùng kênh, cùng mục tiêu, thời lượng gần, cùng kỳ đo**; tách video chạy ads khỏi video tự nhiên.
- Có biểu đồ giữ chân → lấy mốc rơi, đối chiếu đúng giây đó trong `timeline.json` / transcript: lời gì, hình gì, phụ đề, nhịp, tiếng.
- Phân loại vấn đề: **nội dung** (Hook, mạch) · **cách dựng** (nhịp, bố cục, phụ đề) · **phân phối** (kênh, giờ, tệp). Ghi rõ quan sát vs giả thuyết; không kết luận từ 1 video hay 1 chỉ số.

## 3. Báo cáo
`projects/<ten>/performance/bao-cao-<yymmdd>.md`: bảng số + so sánh, điểm giữ, điểm cần cải thiện (kèm mốc giây), **1–3 thử nghiệm** cho video sau (thay đổi gì, chỉ số theo dõi, kỳ đo, điều kiện so sánh). Tóm tắt 5 dòng cho người dùng.

## 4. Cải tiến (không tạo skill mới — dùng skill sẵn có)
| Kết quả | Hướng xử lý |
|---|---|
| Hook / mạch nội dung yếu | **script-analysis** → công thức KB phiên bản thử |
| Nhịp, bố cục, phụ đề chưa hợp | **edit-analysis** → công thức dựng CD phiên bản thử |
| Cần kỹ thuật/hiệu ứng mới | **edit-technique** → dựng thử trước khi đưa vào kho |
| Phân phối thấp | xem lại kênh, giờ đăng, tệp người xem — không mặc định lỗi do dựng |
⏸ Người dùng duyệt → tạo **phiên bản thử** (v2-thu) của công thức, không ghi đè bản đang dùng; chỉ nâng thành bản chính khi có kết quả thật và người dùng duyệt.
Gặp lỗi người dùng sửa lặp lại nhiều lần → cập nhật hồ sơ kênh (`va hoc <ten>`).
