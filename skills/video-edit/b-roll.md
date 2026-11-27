# Chèn B-roll

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va` (dùng đường dẫn đầy đủ nếu `va` không chạy). Chạy trong thư mục studio. Cần có `work/timeline.json` (đã cắt).

**Nguồn B-roll, theo thứ tự ưu tiên:**
1. `projects/<ten>/input/broll/` — cảnh quay riêng cho video này (đưa vào bằng `va new <ten> --broll <thư-mục>`).
2. `brand-kit/<brand>/broll/` — thư viện dùng chung của brand. Mô tả lưu lại ở `broll/_mo-ta.json` → chỉ mô tả 1 lần.
   Bản gốc dùng chung cho cả đội nằm trên Drive `02 Video/01 Source thô/02 B-roll dùng chung` — studio đã nối Drive thì
   trước khi ghép chạy `va drive compare broll` (skill **setup › Drive** mục C) để biết Drive có clip mới chưa tải về.
   Người dùng có cả thư mục source lộn xộn (hàng chục, hàng trăm clip) → lọc trước bằng skill **source-analysis**, rồi
   `va loc-source broll <phiên> --brand <b> --nhom "…"` đưa nhóm hợp vào thư viện brand, kèm mô tả có sẵn.
3. Stock bên ngoài (Pexels, Pixabay…) — **KHÔNG tự tải**.
   (Clip người dùng tự chụp/quay cho riêng video này → `input/broll/`; cảnh dùng lại lâu dài → đề nghị họ đưa lên Drive
   `02 B-roll dùng chung` rồi `va drive import broll …`.) Chỉ gợi ý từ khoá tìm kiếm trong mục "cảnh còn thiếu";
   người dùng tự tải về (kiểm tra giấy phép) rồi bỏ vào 1 trong 2 thư mục trên.

> **Phong cách chân thật** (`project.json > style_preset: chan-that`): làm theo [quy tắc chân thật](chan-that.md), mục **B-roll**.

## Các bước

1. **Quét & trích khung hình**:
   ```
   va broll-scan <ten>
   ```
   → `work/broll-catalog.json` (cột `source`: "dự án" / "thư viện brand") + ảnh khung hình (đường dẫn ở trường `frames`).
   Lệnh in danh sách clip **chưa có mô tả** — chỉ cần xem những clip đó.

2. **Mô tả từng clip — BẮT BUỘC XEM ẢNH** (Read từng file .jpg), kể cả khi tên file đã rõ nghĩa
   (tên file có thể sai; `IMG_4471.mp4` thì chỉ xem mới biết). Ghi vào `broll-catalog.json`:
   - `description`: 1 câu tiếng Việt — cảnh gì, ai/vật gì, hành động, cảm xúc, màu chủ đạo.
   - `tags`: 3–6 từ khoá tiếng Việt (chủ đề mà clip có thể minh hoạ).
   Quét lại không làm mất mô tả đã viết.

3. **Ghép nháp** (so khớp từ khoá, chỉ để tham khảo):
   ```
   va broll-match <ten>          # --skip-first 0 nếu được phép phủ cả câu hook đầu tiên
   ```

4. **Bạn (Claude) rà lại theo NGHĨA** — đọc `work/broll-map.md` (có danh sách câu đánh số) và sửa
   `work/broll-map.json`:
   - Ghép theo ý nghĩa, không chỉ trùng chữ ("dưới 60 giây" ↔ đồng hồ; "khách hàng hài lòng" ↔ người cười).
   - Câu hook đầu tiên nên để thấy mặt người nói. Không phủ B-roll lên 2 câu liền nhau quá nhiều — xen kẽ
     để người xem vẫn thấy người nói.
   - Ảnh vuông/ngang hoặc ảnh chụp màn hình, logo, sản phẩm → `"mode": "card"` (khung bo góc phía trên,
     vẫn thấy người nói). Clip dọc toàn cảnh → `"full"`.
   - Mỗi B-roll mặc định 3 giây (`max_duration`), bắt đầu sau đầu câu 0.2s (`offset`). Câu dài và clip đẹp
     có thể để 4–5s. Muốn dùng đoạn giữa clip → `clip_start`.
   - Ưu tiên cảnh của dự án, rồi tới thư viện brand.
   - Clip không hợp câu nào → để ở "chưa dùng", đừng ép.
   - **Câu NÊN có minh hoạ mà không có clip hợp** (nói về sản phẩm, con số, địa điểm, khách hàng, thao tác…) →
     thêm vào `missing`: `{"sentence": 5, "need": "cận cảnh tay mở hộp sản phẩm (từ khoá stock: unboxing hands)"}`.
     TUYỆT ĐỐI không chèn clip không khớp chỉ để lấp chỗ.
   - Viết `reason` ngắn bằng tiếng Việt cho từng dòng.

5. **Ghi vào timeline và cho người dùng duyệt bảng**:
   ```
   va broll-apply <ten>
   ```
   Gửi bảng trong `work/broll-map.md` + mục **"Cảnh còn thiếu"** (để người dùng quay/tìm thêm nếu muốn) (nội dung câu ↔ B-roll ↔ lý do) + danh sách chưa dùng.
   Hỏi: "Bạn muốn đổi chỗ nào không?". Sửa theo lời người dùng:
   | Người dùng nói | Sửa trong broll-map.json |
   |---|---|
   | "câu 4 dùng clip đồng hồ" | thêm/sửa item `sentence: 4` |
   | "bỏ B-roll số 2" | xoá dòng thứ 2 trong `items` |
   | "B-roll số 3 dài 4 giây" | `max_duration: 4` |
   | "hiện dạng khung nhỏ" | `mode: "card"` |
   Sau mỗi lần sửa chạy lại `va broll-apply <ten>`. Thông báo ⚠️ (chồng nhau, câu quá ngắn) phải xử lý.

6. **Dựng xem thử** `va render <ten> --preview`, chụp vài khung hình tự kiểm tra, gửi người dùng.
   Bản cuối: skill **video-edit › xuất file** (luôn hỏi duyệt trước).

## Ghi chú
- B-roll luôn tắt tiếng; tiếng người nói gốc được giữ nguyên.
- B-roll neo theo **từ** (word_from/word_to), không theo giây → cắt lại video thì B-roll vẫn đúng câu.
  Câu bị cắt hẳn → B-roll đó tự bỏ và có cảnh báo khi dựng.
- Ảnh tĩnh được phóng chậm (Ken Burns) để không bị đứng hình.
