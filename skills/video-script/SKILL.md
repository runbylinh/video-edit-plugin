---
name: video-script
description: Viết kịch bản video ngắn (Hook, dẫn dắt, nội dung chính, kết/CTA, ghi chú cảnh cần quay) theo mục tiêu Marketing, brand và kho công thức kịch bản references/script-formulas/; hỏi lại khi thiếu thông tin, chờ duyệt rồi lưu vào projects/<ten>/brief/script.md để quay và dựng. Dùng khi người dùng nói "viết kịch bản video", "viết script TikTok về…", "sửa kịch bản", "đổi hook", hoặc gõ /video-edit:video-script.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Viết kịch bản video

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio.
Đã cài Agent Content (`content-agent:write`) và việc đến từ đó (có mã CT-…) → dùng kịch bản đã duyệt bên Agent Content, không viết lại.

## 1. Brief (hỏi gộp 1 lần những gì còn thiếu)
Brand · chủ đề/ý tưởng · người xem · mục tiêu + thông điệp · Format + thời lượng (mặc định 45–60s) · kênh · thông tin/tài liệu phải dùng (sản phẩm, số liệu, kiến thức).
Chưa có ý tưởng → đọc `references/video-samples/<b>/danh-sach.md` và công thức để đề xuất 3 góc khai thác cho người dùng chọn.

## 2. Chọn công thức
Đọc `references/script-formulas/<b>/README.md` rồi file KB-NN phù hợp mục tiêu + Format; nói 1 câu vì sao chọn.
Chưa có công thức phù hợp → đề xuất chạy **script-analysis** (dùng lại kho video sẵn có), hoặc viết theo khung chung Hook → Vấn đề → Giải thích/ví dụ → Kết/CTA và ghi rõ là chưa theo công thức nào.

## 3. Viết
- Đọc `brand-kit/<b>/brand.md` (giọng văn, xưng hô, từ cấm, CTA chuẩn).
- Lời thoại nói được thành tiếng, câu ngắn, ~2,5–3 chữ/giây → kiểm độ dài theo thời lượng mục tiêu.
- Định dạng `script.md`:
```
# <Tiêu đề>  · KB-NN · <thời lượng> · <kênh>
## Hook (0–3s)      lời thoại + chữ trên màn hình (nếu có)
## Dẫn dắt
## Nội dung chính   từng ý: lời thoại · [cảnh/tư liệu cần quay]
## Kết / CTA
## Cảnh cần chuẩn bị khi quay   (danh sách ngắn)
```
- Đưa 2 phương án Hook để người dùng chọn. Không bịa số liệu, đánh giá, cam kết; thiếu thì hỏi.

## 4. Duyệt và lưu
⏸ Trình kịch bản → người dùng sửa → duyệt. Lưu:
`va new <ten> --brand <b> --ten "<tên có dấu>" --platform <k> --length <giây>` (chưa cần video — dự án chờ footage), rồi ghi `projects/<ten>/brief/script.md`.
Nhắc người dùng: đọc thành tiếng trước khi quay; quay xong → `/video-edit:video-edit <ten>` với video thô, dùng `--script projects/<ten>/brief/script.md` (lời thoại là chuẩn để cắt vấp).

## Không làm
- Không lập Storyboard dựng, tạo ảnh hay render ở bước này (Storyboard dựng làm sau khi có source — skill **video-storyboard**).
- Không sao chép lời thoại của đơn vị khác.
