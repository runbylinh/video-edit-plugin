# Google Drive — Media Assets / 02 Video

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va` (dùng đường dẫn đầy đủ nếu `va` không chạy). Chạy trong thư mục studio.
Dùng **connector Google Drive** của Claude (`search_files`, `create_file`, `get_file_metadata`). Chưa có connector → báo người
dùng bật trong cài đặt connector của claude.ai; agent vẫn dựng video bình thường, chỉ bỏ qua phần Drive.

```
Media Assets/
├── 01 Ảnh/                                     Agent Ảnh — logo, người, bối cảnh, sản phẩm DÙNG CHUNG nằm ở đây
│   └── 01 Source thô/ (01 Logo & nhận diện · 02 Người · 03 Sản phẩm - Dịch vụ · 04 Bối cảnh · …)
└── 02 Video/
    ├── 01 Source thô/
    │   ├── 01 Footage theo việc/<VD-… · tên>/   video thô + kịch bản của MỘT video
    │   ├── 02 B-roll dùng chung/                ↔ brand-kit/<b>/broll/
    │   ├── 03 Âm thanh/ Nhạc nền/  ↔ music/   ·   Hiệu ứng âm thanh/  ↔ music/sfx/
    │   ├── 04 Đồ hoạ động & Intro-Outro/        ↔ do-hoa-dong/ (kẻ line, film burn → va fx-import; intro/outro để dựng tay)
    │   └── 05 Video tham khảo/                  ↔ style-refs/
    └── 02 Final/
        ├── 00 Mẫu đã duyệt/
        └── <YYYY-MM>/<VD-… · tên>/              VD-…-9x16.mp4 · VD-….srt · VD-…-capcut.zip · VD-…-carousel-NN.png
                                                 · VD-…-nguon.zip (file để mở lại sửa) · _nguon/manifest.json
```
Mỗi dự án có **mã việc `VD-YYMMDD-NN`** (`va new` tự cấp, xem trong `va status <ten>`). Dự án cũ chưa có mã →
`va new <ten> --ten "<tên có dấu>"` (không cần video) để cấp. `--ct CT-…` gắn mã Content của Agent Content.

**Cách chuyển file (Linh chốt 2026-10-23): Google Drive for Desktop** — agent đọc footage và ghi thành phẩm thẳng trong thư mục
đồng bộ (`--che-do dong-bo --sync-root "<thư mục 02 Video trên máy>"`). Máy chưa cài Drive for Desktop → chế độ `thu-cong` bên dưới
(người dùng kéo file). Mac: thư mục thường nằm trong `~/Library/CloudStorage/GoogleDrive-<email>/My Drive/…/Media Assets/02 Video`.

**Giới hạn đã đo:** connector chỉ chở an toàn file nhị phân ~20KB → **video, ảnh, zip luôn do người dùng kéo thả**
(hoặc Drive for Desktop). Connector chỉ dùng để tìm, lấy ID/link, tạo thư mục, ghi `manifest.json`. Không đổi quyền chia sẻ.
Chưa đối chiếu được file trên Drive (`va drive link … --kiem`) → **không** nói "đã bàn giao".

## A. Nối Drive (1 lần cho mỗi studio)
1. Hỏi link thư mục **02 Video** (trong `Media Assets` của brand). `search_files parentId = '<id 02 Video>'` → tìm
   `01 Source thô`, `02 Final`; rồi từng cấp con theo cây trên. Thiếu thư mục nào → `create_file` (mimeType
   `application/vnd.google-apps.folder`) đúng tên. Chỉ tạo mới, không sửa/chuyển file có sẵn.
2. Lấy thêm link `01 Ảnh/01 Source thô` (logo, người, bối cảnh dùng chung) nếu có.
3. Có Drive for Desktop → kiểm thư mục `02 Video` thấy được trên máy (`ls`), rồi thêm `--che-do dong-bo --sync-root "<đường dẫn>"`.
   ```
   va drive setup --url <link 02 Video> --anh-source-url <link 01 Ảnh/01 Source thô> \
     --ids '{"source":"…","footage":"…","broll":"…","am_thanh":"…","nhac":"…","sfx":"…","do_hoa":"…","tham_khao":"…","final":"…","mau":"…"}'
   ```
   `va drive status` → mọi dòng ✅. Máy có Google Drive for Desktop và người dùng muốn tự động:
   `--che-do dong-bo --sync-root "<thư mục 02 Video trên máy>"` (agent chép thẳng, chỉ còn lấy link).
4. Kiểm quyền ghi: `create_file` một file chữ nhỏ `_kiem-thu-agent-video.txt` vào `02 Final` → thấy là được (để nguyên
   hoặc nhờ người dùng xoá; agent không tự xoá file trên Drive).

## B. Lưu video thô (sau `va new`, hỏi 1 câu — không bắt buộc)
"Lưu video thô lên Drive để sau này mở lại sửa được không?" Có →
`va drive footage <ten>` → làm đúng các bước lệnh in ra (tạo `01 Footage theo việc/<VD · tên>`, gửi link, người dùng kéo
`VD-…-raw.mp4` + kịch bản) → `search_files parentId = <id thư mục việc>` → `va drive link <ten> footage --url … --folder-id … --kiem '{…}'`.
Người dùng đưa video bằng link Drive thay vì file → nhờ họ tải về máy (connector không tải được video) rồi đưa đường dẫn.

## C. Thư viện brand (khi thiết lập thương hiệu / chèn B-roll, hoặc người dùng hỏi "Drive có gì mới")
Chế độ `dong-bo`: `va drive compare <nhom>` (không cần --file) đọc thẳng thư mục đồng bộ; lấy về:
`va drive import <nhom> "<sync_root>/01 Source thô/…"`. Footage trong `01 Footage theo việc/<VD · tên>/` dùng thẳng: `va new <ten> "<đường dẫn file>"`.
Đã nối Sheet: compare ghi các file Drive vào tab 02 Source (kèm Drive File ID); import ghi thời lượng / độ phân giải.
1. `va drive library` → xem máy đang có gì.
2. Mỗi nhóm cần: `search_files parentId = '<id nhóm>'` (excludeContentSnippets) → ghi kết quả ra file JSON (vd. trong
   thư mục scratchpad) → `va drive compare <broll|nhac|sfx|tham-khao|do-hoa> --file <file>`.
3. ⬇️ chỉ có trên Drive → nhờ người dùng chọn các file đó → Tải xuống (nhiều file Drive gom .zip) →
   `va drive import <nhom> <file|thư mục|.zip>` (không ghi đè). B-roll mới → `va broll-scan` + mô tả (skill **video-edit › B-roll**).
   Nhạc mới → hỏi có đặt làm nhạc mặc định không; **chỉ nhạc có giấy phép**.
   Tiếng hiệu ứng mới (`sfx` → `music/sfx/`) → bật `brand.json > sfx.enabled` và sửa `sfx.map` cho khớp tên file
   (loại đồ hoạ → file), rồi `va gfx-check` trên 1 dự án để kiểm tra không còn "thiếu file tiếng". File tổng hợp nhiều tiếng
   → `va sfx-split` (skill **video-edit › hiệu ứng & đồ hoạ**).
   Đồ hoạ động mới (`do-hoa`): kẻ line nền trong suốt / film burn ngắn → `va fx-import <zip|thư mục> --brand <b>` thay vì
   `va drive import do-hoa` — đọc thẳng trong .zip, đổi sang bản nhẹ (ProRes 4K 80MB → WebM ~20KB), không giữ bản gốc trên máy
   (bản gốc ở lại Drive). Xong gửi người dùng ảnh `do-hoa-dong/_preview-<nhóm>.jpg`.
4. ⬆️ chỉ có trên máy → nhờ người dùng kéo lên đúng thư mục (gửi link) để đồng bộ cho người khác trong đội.
Logo/ảnh người cần cho video (LowerThird, CTA, thumbnail) → tìm trong `01 Ảnh/01 Source thô` (anh_source_id), file nhỏ
(≤ 20KB) lấy bằng `download_file_content`, lớn hơn → nhờ người dùng tải về.

## D. Bàn giao bản cuối (sau skill **video-edit › xuất file** — mặc định làm luôn khi đã nối Drive, không hỏi lại)
1. `va drive publish <ten>` — gom `output/ban-giao/`: `VD-…-9x16.mp4` (bắt buộc, phải mới hơn timeline), `VD-….srt`,
   `VD-…-capcut.zip` (nếu đã `va export`), `VD-…-carousel-NN.png` (nếu có), `VD-…-nguon.zip`, `_nguon/manifest.json`.
2. Làm đúng các bước lệnh in ra: tìm/tạo `02 Final/<YYYY-MM>/<VD · tên>/_nguon` → ghi `manifest.json` bằng `textContent`
   (`disableConversionToGoogleType: true`) → gửi link thư mục việc + danh sách file để người dùng kéo.
3. Người dùng báo xong → `search_files parentId = <id thư mục việc>` và `<id _nguon>` → `va drive link <ten> final --url
   <viewUrl thư mục việc> --folder-id <id> --kiem '{"tên": fileSize, …}'`. ❌ (thiếu / lệch dung lượng — thường do đang tải
   dở) → báo đúng file, chờ rồi kiểm lại.
4. Có mã CT (Agent Content) → báo link thư mục Final để ghi vào phiếu 04 Production.
5. Sửa video sau khi đã bàn giao → xuất lại → `va drive publish` lại → người dùng **thay** file cũ cùng tên trên Drive
   (Drive giữ lịch sử phiên bản) → `va drive link` lại.

## E. Mở lại video cũ từ Drive
Tải `VD-…-nguon.zip` + video thô (`01 Footage theo việc/<VD · tên>`) về máy → `va new <ten> <raw>` → giải nén:
`project.json` vào `projects/<ten>/`, các file còn lại vào `projects/<ten>/work/` → `va status <ten>` → sửa → dựng lại.
B-roll riêng của video (input/broll) không nằm trong zip — cần tải lại nếu video có dùng.
