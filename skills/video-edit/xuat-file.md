# Xuất video

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va` (dùng đường dẫn đầy đủ nếu `va` không chạy). Chạy trong thư mục studio.

⛔ **Luôn hỏi người dùng trước khi xuất** (kể cả chế độ "cứ làm luôn"), và hỏi họ cần loại nào:

| Người dùng cần | Lệnh | Kết quả |
|---|---|---|
| Đăng ngay | `va render <ten>` | `output/final.mp4` — 1080×1920, 30fps, H.264 + AAC |
| Chỉnh tiếp trong CapCut / Premiere / DaVinci | `va export <ten>` | `output/export/`: `1-video-cat.mp4`, `2-broll.mov`, `3-chu-va-do-hoa.mov` (nền trong suốt), `4-nhac-nen.m4a`, `5-hieu-ung-am-thanh.m4a` (nếu có tiếng hiệu ứng), `phu-de.srt`, `HUONG-DAN-GHEP.txt` |
| Chỉ cần phụ đề | `va export <ten> --srt-only` | `output/export/phu-de.srt` |

Chạy nền (video 3 phút: MP4 ~4–8 phút; bộ có lớp lâu hơn ~2–3 lần vì dựng từng lớp).

## Trước khi xuất
- Người dùng vừa nói duyệt → `va approve <ten> --nguoi "<tên người duyệt>"` (ghi Bản duyệt / Người duyệt / Ngày duyệt vào
  project.json và Sheet). Không tự suy ra là đã duyệt.
- `va status <ten>`: bản xem thử phải mới hơn timeline/brand (không có 🔄). Nếu cũ → dựng lại xem thử và chạy
  subagent **video-qa** trước.
- Kiểm tra dung lượng ổ (`va doctor`): bộ có lớp (ProRes 4444, đã nén) nặng ~0,5–1GB mỗi phút video; lúc dựng cần trống gấp 4 lần.

## Sau khi xuất
- `final.mp4`: gửi file (SendUserFile) + 1 câu: thời lượng, kích thước.
- Bộ có lớp: gửi `HUONG-DAN-GHEP.txt` và tóm tắt cách ghép: mọi file đặt tại 00:00, xếp
  video cắt → B-roll → chữ & đồ hoạ; nhạc và tiếng hiệu ứng ở 2 track âm thanh riêng (bỏ hết tiếng hiệu ứng = xoá track 5). Muốn tự làm phụ đề trong CapCut → nhập `phu-de.srt`
  và tắt lớp chữ.
- Nói rõ: file project CapCut (.draft) **chưa hỗ trợ** — CapCut không công bố định dạng, đổi theo phiên bản.
- Studio đã nối Drive (`va drive status`) → bàn giao luôn theo skill **setup › Drive** mục D (`va drive publish <ten>`): MP4, .srt,
  bộ CapCut (.zip), carousel và file nguồn vào `02 Final/<tháng>/<VD · tên>`. Muốn có bộ CapCut trên Drive thì `va export`
  trước `va drive publish`.
