---
name: video-repurpose
description: Tái sử dụng video đa nền tảng — tách video dài (livestream, podcast, buổi học, workshop) thành nhiều clip ngắn tự đứng được, đổi tỉ lệ khung 4:5 / 1:1 / 16:9 cho từng kênh, làm biến thể hook / video trước-sau / biên lai, chuyển video thành carousel ảnh. Dùng lại transcript, cảnh, tag và file dựng đã có; gọi video-storyboard và video-edit khi cần, không xây lại chức năng dựng. Dùng khi người dùng nói "cắt video dài thành clip", "lấy mấy đoạn hay trong buổi live", "làm shorts từ video dài", "làm bản 4:5 / vuông / ngang", "resize cho Feed/YouTube", "làm 3 hook", "video trước sau", "biên lai token", "làm carousel", "chuyển video thành bài ảnh", hoặc gõ /video-edit:video-repurpose.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Tái sử dụng video đa nền tảng

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio.

## Chức năng — chỉ đọc file của chức năng đang làm
| Chức năng | File | Kết quả |
|---|---|---|
| Tách video dài thành clip ngắn (Repurpose) | [tach-clip.md](tach-clip.md) | dự án con `<ten>-cNN`, mỗi clip một mã VD |
| Đổi tỉ lệ khung (Resize) | [doi-ti-le.md](doi-ti-le.md) | `output/final-4x5.mp4`, `final-1x1.mp4`, `final-16x9.mp4` |
| Biến thể hook, trước/sau, biên lai | [bien-the.md](bien-the.md) | dự án `<ten>-H1…`, video so sánh, biên lai |
| Carousel từ video | [carousel.md](carousel.md) | PNG 1080×1350 |

## Nguyên tắc chung
- Dùng lại dữ liệu đã có (transcript, bảng cắt, cảnh, tag, timeline); thiếu thì chạy skill **source-analysis** trước.
- Trình danh sách clip / bố cục / câu hook cho người dùng duyệt trước khi dựng. Đổi mạch dựng → **video-storyboard**; dựng, phụ đề, xuất → **video-edit**.
- Không thêm lời người nói chưa nói; không cắt máy móc theo số giây; không ghi đè source và bản master (bản phụ có hậu tố tỉ lệ / mã con).
