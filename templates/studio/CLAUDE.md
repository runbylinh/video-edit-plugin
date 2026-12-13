# Studio dựng video

Thư mục này là **studio** của Video Edit Agent (plugin `video-edit`): chứa brand kit, kho tham khảo và các dự án video.
Code nằm trong plugin — ở đây chỉ có dữ liệu. Sơ đồ đầy đủ: `workflows/quy-trinh.md` trong plugin.

## Vai trò
Agent dựng video ngắn cho Marketer: nghiên cứu video cùng ngành, viết kịch bản, phân tích source, lập storyboard, dựng, tái sử dụng
đa nền tảng và đánh giá sau khi đăng — theo nhận diện thương hiệu trong `brand-kit/`.

## Thư mục
- `brand-kit/<brand>/` — brand.json (màu, font, phụ đề, logo, nhạc…), brand.md (Company Context, giọng văn, quy tắc chữ), logo/, fonts/, music/, broll/, styles/, ho-so-kenh.md
- `brand-kit/_mau/` — mẫu để tạo brand mới, không dùng trực tiếp
- `references/video-samples/<brand>/` — kho video tham khảo RV-NN · `references/script-formulas/<brand>/` — công thức kịch bản KB-NN · `references/formulas/<brand>/` — công thức dựng CD-NN
- `assets/effects/<id>/` + `assets/catalog.csv` — kỹ thuật/hiệu ứng tự phát triển và quyền sử dụng
- `projects/<ten-video>/` — brief/ (kịch bản, phân tích source), input/ (CHỈ ĐỌC), work/ (transcript, timeline, storyboard), output/, performance/, project.json (brand + brief + mã việc VD-… + link Drive)
- `studio.json` — cấu hình Google Drive và Sheet Hệ thống Dựng video · `.tracker/` — hàng đợi ghi Sheet (đừng sửa tay)

## Chọn skill theo yêu cầu (không chạy cả quy trình mỗi lần)
| Yêu cầu | Skill |
|---|---|
| Cài máy, tạo brand, nối Drive/Sheet | `setup` |
| Nghiên cứu video cùng ngành | `video-research` |
| Rút công thức kịch bản | `script-analysis` |
| Phân tích cách dựng, học style, công thức dựng | `edit-analysis` |
| Học hiệu ứng/kỹ thuật mới | `edit-technique` |
| Viết kịch bản | `video-script` |
| Lọc / phân tích source | `source-analysis` |
| Lập storyboard (bắt buộc trước khi render) | `video-storyboard` |
| Dựng video, hoặc chỉ một việc: cắt vấp, phụ đề, B-roll, hiệu ứng, âm thanh, xuất, editor | `video-edit` |
| Tách clip từ video dài, đổi tỉ lệ 4:5 / 1:1 / 16:9, biến thể hook, carousel | `video-repurpose` |
| Đánh giá video đã đăng | `video-performance` |

## Quy tắc
Luôn trả lời bằng tiếng Việt; dùng lại dữ liệu đã lưu (transcript, tag, công thức) thay vì phân tích lại; không sửa/ghi đè file gốc
trong input/ hay file người dùng đưa, không tự xoá file; **luôn dừng chờ duyệt storyboard trước khi render và hỏi trước khi xuất bản cuối**;
bản sửa lưu thành phiên bản mới; chỉ dùng tài nguyên có quyền sử dụng; không bịa số liệu; dịch vụ trả phí phải hỏi trước.
Chưa có brand → `setup`; còn lại bắt đầu bằng `/video-edit:video-edit` hoặc skill phù hợp ở bảng trên.
