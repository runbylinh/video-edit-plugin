# Cài đặt

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va` (dùng đường dẫn đầy đủ nếu `va` không chạy).

1. **Node.js**: `node -v`. Chưa có → hướng dẫn người dùng tải bản **LTS** ở https://nodejs.org, cài như phần mềm
   bình thường, rồi **khởi động lại Claude** và quay lại. (Agent không tự cài được vì cần quyền máy.)
2. **Cài phần còn lại** — không cần mật khẩu/quyền admin, chạy nền, 5–15 phút tuỳ mạng:
   ```
   va setup
   ```
   Cài vào `~/.video-agent` (Windows: `%USERPROFILE%\.video-agent`): Python 3.12, FFmpeg, thư viện chuyển giọng nói,
   Chromium (carousel), Remotion (dựng video). Dùng chung cho mọi studio, giữ nguyên khi cập nhật plugin.
3. `va doctor` → tất cả ✅ (riêng "Model chuyển giọng nói" ở `~/.video-agent/models` sẽ tự tải ~3GB ở lần đầu dùng — báo trước người dùng).
4. **Studio**: hỏi người dùng muốn đặt ở đâu (gợi ý Mac `~/Video Studio`, Windows `C:\Users\<tên>\Video Studio`) →
   `va studio-init "<đường-dẫn>"`. Nhắc: từ nay mở Claude Code (tab Code) **tại thư mục studio** này.
5. Chưa có brand → chuyển sang skill **setup › thương hiệu**.
6. (Tuỳ chọn) Nối Google Drive `Media Assets/02 Video` để lưu video thô, lấy thư viện chung và bàn giao bản cuối →
   skill **setup › Drive** mục A.

## Lưu ý theo máy
- **Mọi máy (kể cả Mac chip Apple)**: chuyển giọng nói bằng faster-whisper large-v3 chạy CPU, model cục bộ ở
  `~/.video-agent/models/faster-whisper-large-v3` (từ điển `vocabulary.json`, tự tải ~3GB lần đầu). Chậm: Mac M-series
  ~1,2 giây xử lý cho 1 giây video; Mac Intel / Windows có thể 5–15 phút cho video 3 phút.
  Mac chip Apple cần nhanh hơn: `va transcribe <ten> --backend mlx` (~1 phút cho video 3 phút, không dùng `vocabulary.json`).
  Máy yếu: dùng `va transcribe <ten> --model large-v3-turbo` (nhanh hơn ~3 lần, kém chính xác hơn chút),
  hoặc OpenAI API (trả phí — phải hỏi trước). Không sửa file bên trong plugin.
- **Windows**: Claude Code chạy lệnh bằng Git Bash nên `va` dùng được. Nếu người dùng tự mở CMD/PowerShell thì
  dùng `va.cmd` trong thư mục `bin` của plugin.
- Lỗi mạng khi cài → chạy lại `va setup` (phần đã cài sẽ được bỏ qua).
