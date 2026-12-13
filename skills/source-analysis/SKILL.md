---
name: source-analysis
description: Phân tích và chọn lọc source — với một thư mục source thô (vài chục đến vài trăm video/ảnh/âm thanh) Claude xem 3 khung hình mỗi clip, phân loại A-roll/B-roll/màn hình/sản phẩm, viết mô tả + tag, đánh dấu clip hỏng/trùng/tối/rung, xếp vào thư mục (có dashboard trên trình duyệt, hoàn tác được), đưa nhóm hợp vào thư viện B-roll; với một dự án dựng thì chép lời có mốc thời gian, đánh dấu đoạn vấp/lặng, lập danh mục cảnh S01… (file, giây gốc, nội dung, tag, giữ/bỏ, ảnh đại diện) ở brief/analysis/ để video-storyboard dùng. Dùng khi người dùng nói "lọc source", "phân loại video thô", "xếp source vào thư mục", "phân tích source", "cảnh nào dùng được", hoặc gõ /video-edit:source-analysis.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit, Agent
---

# Phân tích và chọn lọc source

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Nên chạy trong thư mục studio (phiên lọc lưu ở `<studio>/loc-source/<ten>/`);
ngoài studio vẫn chạy được (lưu ở `<thư mục>/_loc-source/`). **File gốc không bị đụng tới**, trừ khi người dùng bảo "chuyển hẳn".

## 1. Hỏi gộp 1 lần (bỏ qua câu đã có trong yêu cầu)

- Thư mục source ở đâu (kéo thư mục vào khung chat cũng được).
- Muốn chia theo nhóm nào. Chưa có ý → Claude tự đề xuất ở bước 3, không hỏi lại.
- Kết quả để ở đâu. Mặc định là thư mục mới `<tên thư mục> (đã lọc)` nằm cạnh thư mục gốc, dùng bản ảo nên không tốn thêm dung lượng nếu cùng ổ đĩa.

## 2. Quét + mở dashboard

Chạy **nền** (thư mục lớn mất vài phút):
```
va loc-source quet "<thư mục>" [--ten <ten-ngan>]
```
Dòng đầu in tên phiên. Ngay sau đó mở dashboard, cũng chạy **nền**:
```
va loc-source xem <ten> --no-open
```
rồi mở địa chỉ nó in ra (`http://localhost:5189/`) bằng ô trình duyệt của app (preview_start với url) để người dùng xem. Không có ô
trình duyệt thì bỏ `--no-open` để tự mở trình duyệt máy. Dashboard tự cập nhật: lúc quét sẽ thấy khung hình hiện dần, lúc Claude
ghi kết quả sẽ thấy clip bay từ ô "Chưa phân loại" vào cột nhóm.

Lệnh quét tự gắn **cảnh báo kỹ thuật**: `tối`, `quá ngắn` (<1s), `trùng #N` (khung giữa gần giống + thời lượng gần bằng),
`không đọc được`. Âm thanh tự vào nhóm "Âm thanh", không cần xem.

## 3. Chốt nhóm

Người dùng đã nêu nhóm → đặt luôn. Chưa nêu → **xem 1–2 lưới đầu** rồi đề xuất 3–7 nhóm theo đúng nội dung đang có
(ví dụ: Người nói vào camera · Cận cảnh sản phẩm · Thao tác / quy trình · Bối cảnh, không gian · Khách hàng, sự kiện ·
Quay màn hình · Ảnh chụp). Báo người dùng một dòng rồi làm tiếp, không chờ duyệt. Dashboard đổi theo ngay, nên người dùng muốn đổi thì cứ nói.
```
va loc-source nhom <ten> "Người nói vào camera=talking head, nhìn vào ống kính" "Cận cảnh sản phẩm" "Bối cảnh"
```
(`Tên=mô tả ngắn`; thứ tự = số thứ tự thư mục 01, 02…). "Cần xem lại" là nhóm hệ thống, không cần đặt.

## 4. Xem và phân loại

```
va loc-source luoi <ten>
```
in đường dẫn các lưới ảnh còn chưa xong. Mỗi lưới có 16 clip, mỗi hàng 2 clip, mỗi clip 3 khung hình (đầu, giữa, cuối), số `#N`
màu vàng ở góc. Kèm theo là loại, thời lượng và cảnh báo kỹ thuật của từng số.

**BẮT BUỘC Read từng ảnh lưới.** Không đoán theo tên file. Với mỗi số `#N` ghi:
- `nhom`: đúng một nhóm đã đặt. Clip thật sự không hợp nhóm nào thì được tạo nhóm mới, nhưng đừng tạo nhóm chỉ có 1–2 clip.
- `mo_ta`: 1 câu tiếng Việt về cảnh gì, ai hoặc vật gì, hành động, góc máy (cận, trung, toàn), bối cảnh, màu chủ đạo.
- `tags`: 3–6 từ khoá tiếng Việt, tức là chủ đề mà clip có thể minh hoạ (dùng lại khi ghép B-roll).
- `loai_bo` (chỉ khi hỏng): `"mờ"`, `"rung"`, `"tối"`, `"cháy sáng"`, `"quay nhầm"` (sàn, túi, che ống kính), `"trùng #N"`, `"quá ngắn"`.
  Cảnh báo kỹ thuật tự động chỉ là gợi ý: clip tối mà vẫn dùng được (cảnh đêm có chủ ý) thì đừng đánh dấu. Clip có `loai_bo` sẽ vào thư mục
  `00 Cần xem lại` chứ không bị xoá.

Ghi mỗi lưới xong một lần để dashboard chạy dần, không gom hết rồi mới ghi:
```
va loc-source ghi <ten> <file.json>        # file: [{"so": 12, "nhom": "…", "mo_ta": "…", "tags": ["…"], "loai_bo": null}, …]
```
Để file kết quả trong thư mục phiên (`<studio>/loc-source/<ten>/ket-qua/luoi-NN.json`).

**Từ 6 lưới trở lên** thì chia cho subagent chạy song song, mỗi subagent 4–6 lưới, gửi tất cả trong một lượt. Brief cho mỗi subagent gồm:
đường dẫn `va`, tên phiên, danh sách nhóm kèm mô tả, đường dẫn các lưới được giao, các quy tắc ở trên, cách `ghi` và chỗ để file.
`ghi` có khoá file nên nhiều subagent ghi cùng lúc được. Xong thì chạy `va loc-source luoi <ten>` để chắc không còn sót lưới nào.

## 5. Xếp vào thư mục

```
va loc-source xep <ten> [--dich "<thư mục đích>"]
```
→ `<đích>/01 <nhóm>/…`, `00 Cần xem lại/…`. Mỗi thư mục có `_mo-ta.json` (mô tả + từ khoá từng file, cùng dạng thư viện B-roll).
Mặc định là **bản ảo** (hard link), cùng ổ đĩa thì không tốn dung lượng và file gốc vẫn nằm nguyên chỗ.
- `--chuyen` chỉ dùng khi người dùng nói rõ "chuyển hẳn" hoặc "dọn luôn thư mục gốc". Hoàn tác bằng `va loc-source hoan-tac <ten>`.
- Chưa phân loại xong mà người dùng muốn xếp trước thì thêm `--ca-chua-xong`.

## 6. Đưa vào thư viện B-roll (khi hợp)

Nhóm nào làm cảnh minh hoạ được (sản phẩm, thao tác, bối cảnh, khách hàng…) thì **hỏi** người dùng có đưa vào thư viện B-roll của brand không:
```
va loc-source broll <ten> --brand <b> --nhom "Cận cảnh sản phẩm" "Bối cảnh"
```
Lệnh chép bản ảo vào `brand-kit/<b>/broll/` và gộp mô tả vào `_mo-ta.json`, nên lần dựng sau `va broll-scan` không phải mô tả lại.
Bỏ qua clip `loai_bo` và âm thanh.

## 7. Báo cáo

Báo ngắn: tổng số file, số clip mỗi nhóm, số clip cần xem lại kèm lý do chính, nơi chứa kết quả, có vào B-roll hay chưa.
Không dán cả danh sách vì dashboard đã có, bấm vào từng ô là xem được mô tả. Dashboard còn chạy nền thì báo người dùng là cứ để mở,
tắt khi không cần nữa.

## 8. Phân tích source cho một dự án dựng
Khi source thuộc một video cụ thể (bước đầu của dựng — trước **video-storyboard**), lập thêm danh mục cảnh cho dự án:
- Clip có lời: `va new <ten> <clip chính> --brand <b>` + `va transcribe <ten>` (chạy nền) → transcript có mốc từng từ; đoạn vấp, lặp, lặng do **video-edit › cắt ghép** đánh dấu.
- `projects/<ten>/brief/analysis/source.md`: bảng Cảnh (S01…) · file + giây gốc · nội dung · tag (A-roll/B-roll/màn hình/sản phẩm, nhân vật, bối cảnh, góc quay, mục đích) · đề xuất Giữ / Bỏ / Xem lại · ảnh đại diện (`brief/analysis/S01.jpg`).
- Source không đổi → dùng lại kết quả đã lưu, chỉ phân tích phần mới. Không báo đã phân tích phần chưa thực sự đọc/nghe được; không xoá source.
