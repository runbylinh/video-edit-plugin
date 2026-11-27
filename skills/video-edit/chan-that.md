# Phong cách "chân thật" — dựng video ít dấu hiệu AI

Bật: `va new … --style chan-that` hoặc `va style <ten> chan-that` (dự án đang làm). Bỏ: `va style <ten> --bo`.
Thông số máy làm ở `engine/styles/chan-that.json`. File này là **quy tắc cho agent**: những việc lệnh không tự làm được.

Video bị thấy là "AI edit" không do một lỗi riêng nào. Nguyên nhân là mọi thứ quá đều, quá sạch, quá nhiều.
Nguyên tắc: **ít hơn, và hiệu ứng nào cũng phải có lý do**. Bỏ một đồ hoạ mà người xem vẫn hiểu thì bỏ.

## Lệnh tự làm (sau khi bật)
| Phần | Theo brand thường | Chân thật |
|---|---|---|
| Cắt vấp | lặng ≤ 0,4s, đệm 0,08s, cắt mọi từ đệm | lặng ≤ 0,7s, đệm 0,15s; chỉ cắt tiếng ậm ừ kéo dài (ờm, ừm), giữ "ờ", "à", "thì" ngắn |
| Phụ đề | tô từng từ đang nói, nảy (pop) | chữ trơn, hiện mờ dần, viết thường; **chỉ tô từ khoá** (`captions.keywords`) |
| Zoom | xen kẽ theo đoạn | tắt zoom theo nhịp |
| Tiếng hiệu ứng | theo `sfx.map` | chỉ **pop** lúc tiêu đề mở đầu, tối đa 2 tiếng |
| Nhạc nền | theo brand | tắt (`--nhac` để giữ) |
| `va gfx-suggest` | mức vừa | mức ít, tối đa 4 đồ hoạ, không chuyển cảnh/sticker/mũi tên |
| `va qa` | báo "mở đầu trống", "đoạn trống" rồi tự chèn zoom | **không** ép thêm hiệu ứng; báo khi vượt giới hạn, `--fix` bỏ chuyển cảnh/đồ hoạ kiểu template |

## Agent phải tự giữ
**Cắt**
- Đoạn nói tốt thì để **một cảnh quay liền**, không cắt nhỏ ra cho "nhanh nhịp".
- Bỏ tick đề xuất cắt nếu đoạn cắt làm câu nghe dính, mất hơi thở, hoặc mất câu đùa, cảm xúc thật.
- Không tăng tốc cả video (`speed`) trừ khi người dùng xin.

**Phụ đề (captions)**
- Mỗi trang tô **tối đa 2 từ khoá**: con số, tên công cụ, kết quả, từ phủ định quan trọng. Không tô hư từ.
- Giữ nguyên cách nói: không sửa văn nói thành văn viết, không thêm emoji.

**Đồ hoạ (motion)**
- Chỉ dùng loại giúp **hiểu**: tiêu đề mở đầu (1 cái, viết thường), số liệu thật (`BigStat`/`CounterNumber`), tên người (`LowerThird`), CTA cuối (nhẹ).
- Zoom nhấn (`ZoomPunch`) ≤ 3 lần, chỉ ở câu nhấn ý chính. Đổi cỡ khung bằng **cắt cứng** 1.0 → 1.07, không zoom trượt.
- **Không** chuyển cảnh hiệu ứng (glitch, whip pan, light leak, film burn…). Chỗ nối là cắt thẳng.
- Không đặt hai đồ hoạ cùng lúc. Đồ hoạ không được che mặt người nói.

**B-roll (broll)**
- Ưu tiên cảnh quay thật: màn hình thao tác, lớp học, sản phẩm, khách hàng thật. Không có cảnh khớp nghĩa thì **để mặt người nói**.
- Không dùng stock "người lạ gõ laptop" chỉ để lấp chỗ, không dùng ảnh AI tạo.
- Một B-roll dài 2–4 giây, không chèn liên tục.

**Màu & âm thanh**
- Màu da phải đúng thật: video iPhone HDR để render-cut tự chuyển SDR, không tăng bão hoà.
- Không làm mịn da mạnh (`smooth` ≤ 0,2 nếu người dùng xin).
- Giọng chuẩn hoá -14 LUFS như thường. Nhạc nếu có thì ≤ 0,08.

**Chữ agent viết (tiêu đề, CTA, carousel)**
- Tránh mở đầu kiểu "Bạn có biết…?", "Bí mật mà…", "X điều bạn cần biết". Dùng chính câu người nói hoặc kết quả cụ thể.
- Viết thường như câu, không viết HOA cả câu, không dấu chấm than dồn dập.

## Trước khi gửi bản xem thử
Chạy `va qa <ten> --fix`, rồi tự xem lại theo 3 câu hỏi:
1. Có đoạn nào nghe như máy nói liền mạch, không có chỗ thở không?
2. Có hiệu ứng nào chỉ để "cho có" không?
3. Nếu tắt tiếng, chữ trên màn hình có còn tự nhiên như người thật viết không?

Gửi kèm 1 câu: "Bản dựng theo phong cách chân thật: X đồ hoạ, Y zoom, không chuyển cảnh, không nhạc."
