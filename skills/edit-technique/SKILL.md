---
name: edit-technique
description: Học một kỹ thuật/hiệu ứng dựng mới từ video tham khảo (chuyển cảnh, hiệu ứng chữ, đồ hoạ, sơ đồ, B-roll, cách phối âm, sound effect) — phân tích cách xuất hiện, chuyển động, thời lượng, tiếng; tìm cách làm bằng công cụ sẵn có (motion, fx-import, template, ffmpeg) hoặc đề xuất mã mới; dựng thử 5–15 giây trên tư liệu của người dùng; khi duyệt thì lưu vào kho assets/effects/ kèm hướng dẫn và catalog. Dùng khi người dùng nói "học hiệu ứng này", "làm chuyển cảnh giống video X giây Y", "tạo hiệu ứng chữ kiểu…", "thêm kỹ thuật mới vào kho", hoặc gõ /video-edit:edit-technique.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Phát triển kỹ thuật dựng mới

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio. Một kỹ thuật = một mục trong kho, **không** tạo skill riêng cho mỗi hiệu ứng.

## 1. Đầu vào (hỏi gộp)
Video/file tham khảo (hoặc mã RV-NN trong `references/video-samples/`) · mốc thời gian · điều muốn học · brand · tư liệu của người dùng để dựng thử.
Link mạng xã hội → nhờ người dùng tự tải file hoặc ghi màn hình; không tự tải video của người khác.

## 2. Phân tích
- Trích khung dày quanh mốc: `ffmpeg -ss <t-0.5> -t <dur+1> -i <file> -vf fps=12,scale=360:-1 <thư-mục>/f-%03d.jpg` (ffmpeg trong runtime `~/.video-agent`), xem lần lượt.
- Mô tả: cách xuất hiện, chuyển động, thời lượng (số khung), màu/font, tiếng đi kèm và thời điểm. Tách **quan sát được** với **giả thuyết cách làm**.

## 3. Chọn cách làm (theo thứ tự, dừng ở cách đầu tiên đạt)
1. Đã có trong plugin: đồ hoạ/chuyển cảnh của skill **video-edit › hiệu ứng & đồ hoạ** (`va gfx-gallery --brand <b>` xem mẫu), template (`va template list`), style giấy nhàu… → chỉ cần thông số.
2. Hiệu ứng dạng file (overlay trong suốt, film burn, light leak, kẻ line) → người dùng đưa file có quyền dùng → `va fx-import <zip|thư-mục> --brand <b>`; tiếng → `va sfx-split`.
3. Làm được bằng ffmpeg (zoom, tốc độ, màu, che, ghép khung) → viết lệnh/script nhỏ.
4. Cần component Remotion mới → viết mã trong `assets/effects/<id>/` và đề xuất đưa vào plugin (người phát triển plugin gộp). Giải thích mục đích, chờ duyệt trước khi viết mã lớn.
Thiếu tài nguyên → đề xuất nguồn có quyền dùng (tự tạo, thư viện miễn phí bản quyền như Mixkit/Pixabay) hoặc tự tạo.

## 4. Dựng thử
⏸ Duyệt phương án → dựng đoạn **5–15 giây** trên tư liệu của người dùng (dự án thử `va new _thu-<id> <file> --brand <b>` hoặc ffmpeg trực tiếp), xem lại từng khung, sửa → ⏸ người dùng xem bản thử.

## 5. Lưu vào kho (khi duyệt)
`assets/effects/<id>/`: `README.md` (tên, dùng khi nào, cách gọi: lệnh va/thông số/mã, tham số chỉnh được, công cụ cần, giới hạn), `preview.mp4` (bản thử), file/mã đi kèm, `nguon.md` (nguồn + quyền sử dụng).
Thêm 1 dòng vào `assets/catalog.csv` (tạo nếu chưa có, dòng đầu: `id,ten,loai,duong_dan,nguon_quyen,dung_khi,cong_cu,trang_thai`); `trang_thai` = `da-thu` hoặc `chua-thu`.
Kỹ thuật thuộc một công thức dựng → ghi mã CD-NN vào README và thêm vào công thức đó (skill **edit-analysis**).

## Không làm
- Không tải/dùng nguyên video, nhạc, tài nguyên của đơn vị khác khi chưa có quyền.
- Không báo đã tái tạo được nếu bản thử chưa giống; nói rõ phần chưa làm được.
- Không cài công cụ mới khi chưa hỏi.
