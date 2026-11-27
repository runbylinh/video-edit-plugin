# Cắt lời vấp & khoảng lặng

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va` (dùng đường dẫn đầy đủ nếu `va` không chạy). Chạy trong thư mục studio; `<ten>` là tên dự án trong `projects/`.

> **Phong cách chân thật** (`project.json > style_preset: chan-that`): làm theo [quy tắc chân thật](chan-that.md), mục **Cắt**.

## Các bước

1. **Kiểm tra đầu vào**: có `projects/<ten>/input/raw.mp4` không? Có kịch bản (`script.txt`/`.docx`) không?
   Không có kịch bản vẫn chạy được (chỉ bắt câu nói lặp liền nhau + từ đệm + lặng), nhưng hãy báo người dùng
   là có kịch bản thì cắt chính xác hơn.

2. **Chuyển giọng nói thành chữ** (chạy nền, video 3 phút ~1–2 phút):
   ```
   va transcribe <ten>
   ```
   Bỏ qua nếu `work/transcript.json` đã có và mới hơn `raw.mp4`.

3. **Tạo đề xuất cắt**:
   ```
   va cut-plan <ten>            # thêm --silence 0.6 nếu người dùng muốn giữ nhịp chậm hơn
   ```
   Tuỳ chọn: `--keep-off-script` để giữ các câu nói thêm ngoài kịch bản.

4. **Bạn (Claude) tự rà soát** `work/cut-plan.md` và `work/transcript.json` trước khi đưa người dùng:
   - Câu kịch bản "KHÔNG TÌM THẤY" → tìm trong transcript xem có phải Whisper nghe sai (số viết "3" vs "ba",
     tên riêng, tiếng Anh) không. Nếu đúng là đã nói, sửa `cut-plan.json` (đặt `"apply": false` cho đoạn
     chứa câu đó) và ghi chú.
   - Đoạn "ngoài kịch bản" nhưng thực ra là câu nói thêm có giá trị (ví dụ một câu đùa, một ví dụ hay)
     → đề xuất giữ, hỏi người dùng.
   - Lời vấp nằm GIỮA câu được giữ (nói lắp 1–2 từ) mà script chưa bắt → thêm đoạn cắt mới vào
     `cuts` với `start`/`end` lấy từ mốc từ trong transcript, `reason` rõ ràng.

5. **Trình bày bảng cho người dùng duyệt** (copy bảng từ `cut-plan.md`, kèm nhận xét của bạn).
   Hỏi: "Bạn muốn giữ lại đoạn nào không, hay mình cắt theo đề xuất?"
   - Nếu người dùng đã nói "cứ cắt luôn" → bỏ qua bước hỏi.
   - "giữ đoạn 3, 5" → đặt `"apply": false` cho id 3, 5 trong `work/cut-plan.json`.

6. **Áp dụng và xuất bản xem thử**:
   ```
   va apply-cuts <ten>
   va render-cut <ten> --preview
   ```
   Gửi `output/cut-preview.mp4` cho người dùng xem (SendUserFile).

7. Khi người dùng duyệt bản xem thử → **hỏi lại trước khi** xuất bản đầy đủ:
   ```
   va render-cut <ten>          # → output/cut.mp4, 1080×1920, 30fps
   ```

## Cài đặt (config.json → "cut")

| Khoá | Ý nghĩa | Mặc định |
|---|---|---|
| `silence_max` | Khoảng lặng dài hơn mức này bị cắt (giây) | 0.4 |
| `pad` | Chừa lại trước/sau mỗi câu để không cụt tiếng (giây) | 0.08 |
| `match_threshold` | Độ giống tối thiểu (%) để coi là đã nói câu kịch bản | 70 |
| `near_best` | Các lần nói có điểm cách lần tốt nhất ≤ mức này coi như ngang nhau → giữ lần cuối | 8 |
| `cut_off_script` | Cắt câu nói ngoài kịch bản | true |
| `fillers` | Danh sách từ đệm bị cắt | ờ, ừm, … |

## Lỗi thường gặp
- Whisper nghe sai số/tên riêng → câu bị báo "không tìm thấy". Xử lý như bước 4.
- Video quay ngang → tự cắt giữa khung thành 9:16; báo người dùng nếu mặt người có thể bị lệch.
