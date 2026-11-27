---
name: setup
description: Hoạch định và thiết lập Agent Edit Video — cài công cụ lần đầu trên máy (Mac/Windows) và tạo studio; thiết lập thương hiệu (brand kit: màu, font, logo, nhạc, giọng văn, thư viện B-roll, video mẫu); tổ chức dữ liệu và lưu trữ với Google Drive (lưu source, bàn giao thành phẩm) và Google Sheet theo dõi dựng video. Dùng khi người dùng nói "cài đặt video agent", "setup", "kiểm tra máy", "tạo brand", "thêm brand khách hàng", "đổi màu/logo/font", "nối Drive", "đưa video lên Drive", "bàn giao video", "nối Sheet", "đồng bộ Sheet", hoặc khi va doctor báo thiếu công cụ, hoặc gõ /video-edit:setup.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Bash(node:*), Read, Write, Edit
---

# Thiết lập Agent Edit Video

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Bản đồ cả agent: `${CLAUDE_PLUGIN_ROOT}/workflows/quy-trinh.md`.

## Chức năng — chỉ đọc file của việc đang làm
| Việc | File | Khi nào |
|---|---|---|
| Cài đặt máy + tạo studio | [cai-dat.md](cai-dat.md) | lần đầu, `va doctor` báo thiếu, chưa có thư mục studio |
| Thiết lập thương hiệu | [thuong-hieu.md](thuong-hieu.md) | chưa có brand, thêm khách hàng, đổi nhận diện, học từ video mẫu |
| Google Drive | [drive.md](drive.md) | nối Drive, lưu footage, đồng bộ thư viện, bàn giao bản cuối |
| Google Sheet theo dõi | [sheet.md](sheet.md) | nối / tạo Sheet "Hệ thống Dựng video", đồng bộ sau mỗi bước |

## Thứ tự cho người mới
1. `va doctor` → thiếu thì làm theo [cai-dat.md](cai-dat.md) → `va studio-init <thư-mục>` (tạo `brand-kit/`, `projects/`, `references/`, `assets/`, `CLAUDE.md`).
2. Brand đầu tiên → [thuong-hieu.md](thuong-hieu.md).
3. Lưu trữ (tuỳ chọn): Drive → [drive.md](drive.md); theo dõi bằng Sheet → [sheet.md](sheet.md).
4. Xong: giới thiệu 10 skill (nghiên cứu → kịch bản → hậu kỳ → đánh giá) theo `workflows/quy-trinh.md`, gợi ý bắt đầu bằng `/video-edit:video-edit` nếu đã có video.
