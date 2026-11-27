---
name: script-analysis
description: Phân tích kịch bản các video tham khảo đã nghiên cứu (chủ đề, góc khai thác, Hook, mạch dẫn dắt, trình tự ý, ví dụ, kết luận, CTA) và đúc kết thành công thức kịch bản có mã KB-NN cho brand, lưu references/script-formulas/ để skill video-script dùng. Dùng khi người dùng nói "phân tích kịch bản mấy video này", "rút công thức kịch bản", "video này viết theo cấu trúc gì", "thêm công thức kịch bản", hoặc khi video-script chưa có công thức phù hợp, hoặc gõ /video-edit:script-analysis.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Phân tích kịch bản → công thức kịch bản

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio. Chỉ phân tích **nội dung**, không phân tích kỹ thuật dựng (việc đó của **edit-analysis**).

## 1. Đầu vào
- Kho `references/video-samples/<b>/` (skill **video-research**): `danh-sach.md`, `RV-NN/transcript.md`, `ghi-chu.md`. Chưa có kho → chạy **video-research** trước;
  người dùng đưa thẳng 1–2 video/transcript → vẫn ghi vào kho (mã RV mới) rồi mới phân tích.
- `brand-kit/<b>/brand.md` (khách hàng, giọng văn, điều cấm).
- Công thức đã có ở `references/script-formulas/<b>/` → đọc để không tạo trùng; chỉ bổ sung hoặc nâng phiên bản.

## 2. Phân tích từng video
Bảng theo mốc thời gian: [mm:ss] · đoạn (Hook / Dẫn dắt / Nội dung / Ví dụ / Kết / CTA) · nội dung · kỹ thuật viết (câu hỏi, số liệu, đối lập, kể chuyện…).
Ghi thêm: chủ đề, góc khai thác, người xem nhắm tới, lời hứa của video. Thiếu transcript / không nghe được → báo rõ, đề xuất người dùng đưa file hoặc phụ đề.

## 3. Đúc kết công thức
So sánh các video, gom cấu trúc lặp lại. Mỗi công thức một file `references/script-formulas/<b>/KB-NN-<ten-khong-dau>.md`:
```
# KB-NN · <Tên công thức>  (v1 · <ngày>)
Mục tiêu · Người xem · Format & thời lượng · Khi nào dùng / không dùng
Cấu trúc: từng đoạn — mục đích, thời lượng gợi ý, câu mẫu dạng khung (không chép lời gốc)
Mẫu Hook (3–5 khung câu) · Hướng dẫn lời thoại · CTA phù hợp
Ví dụ mới cho brand: 1 kịch bản ngắn minh hoạ, viết mới hoàn toàn
Nguồn tham khảo: RV-.. , RV-..
Lịch sử: v1 tạo từ …
```
Cập nhật `references/script-formulas/<b>/README.md` (bảng mã · tên · dùng khi · phiên bản).

## 4. Duyệt
Trình bảng công thức (tên, dùng khi, cấu trúc 1 dòng) → ⏸ người dùng duyệt / sửa → mới lưu file. Sửa công thức đã duyệt → tạo **phiên bản mới** (v2), giữ bản cũ trong mục Lịch sử.

## Không làm
- Không sao chép nguyên lời thoại của đơn vị khác (trích tối đa 1 câu ngắn làm dẫn chứng khi cần).
- Không kết luận kịch bản hiệu quả chỉ vì lượt xem cao; ghi rõ đâu là quan sát, đâu là giả thuyết.
- Không nghiên cứu thêm nguồn mới nếu kho hiện có đã đủ.
