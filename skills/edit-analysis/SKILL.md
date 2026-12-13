---
name: edit-analysis
description: Phân tích cách dựng và học phong cách từ 3–5 video mẫu người dùng thích (của mình hoặc kênh tham khảo) rồi lưu thành một phong cách có tên — nhịp cắt, độ chặt khoảng lặng, nhịp nói, kiểu phụ đề, vị trí chữ, zoom, mật độ đồ hoạ, chuyển cảnh, nhạc nền — để áp cho mọi video sau (va style / tự lái); và đúc kết công thức dựng theo timeline (mã CD-NN, references/formulas/) dùng cho storyboard. Dùng khi người dùng nói "học style từ mấy video này", "dựng giống các video này", "làm theo gu kênh X", "lưu thành bộ style", "tạo preset từ video mẫu", "phân tích cách dựng", "rút công thức dựng", hoặc gõ /video-edit:edit-analysis.
allowed-tools: Bash(va:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/va:*), Read, Write, Edit
---

# Phân tích cách dựng → phong cách + công thức dựng

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio.

## 1. Lấy video mẫu
- Cần **3–5 file video** trên máy, cùng một gu (1 video dễ học nhầm đặc điểm riêng của clip đó). Link TikTok/Reels: nhờ người dùng tự tải
  về rồi đưa đường dẫn — không tự tải video của người khác.
- Hỏi gộp 1 lần: brand nhận phong cách, tên gọi (vd "Gu Hồng Phương"), id không dấu (vd `gu-hongphuong`).

## 2. Máy đo
`va style-hoc phan-tich <id> <video1> <video2> … --brand <b> --ten "Tên"` — chạy **nền**: chép lời từng video ~1–2× thời lượng
(`--khong-chep-loi` nhanh hơn nhưng mất phần nhịp nói, khoảng lặng, nhạc nền). Ra:
- `brand-kit/<b>/styles/<id>.json` — bản nháp, đã điền phần máy đo: `cut` (khoảng lặng giữ lại, đệm, giữ từ đệm), `nhip_noi_tu_giay`,
  `music` / `audio.music` (có nhạc nền không, to hay nhỏ), `do_luong` (số đo từng video + trung vị + độ lệch).
- `brand-kit/<b>/styles/<id>/phan-tich.md` — bảng số đo + việc Claude cần điền. Ảnh cho từng video trong `ref-N/`:
  `contact.png` (12 khung), `cuts.png` (khung sau cắt), `khung-1..3.jpg` (đọc phụ đề).

## 3. Claude nhìn và điền
Đọc `phan-tich.md`, **xem hết ảnh ref-N/** rồi sửa `styles/<id>.json`:
- `captions_override`: style, animation, uppercase, y, fontSize, maxLines, maxCharsPerLine — theo phụ đề thấy trong khung.
- `zoom` (mode, intensity), `do_hoa_moi_phut` + `muc_do`, `gioi_han.chuyen_canh` + `chuyen_canh`, `sfx.toi_da`, `cam_do_hoa`.
- `ghi_chu_nhin`: 2–4 câu về những gì máy không đo được (bố cục, B-roll, chèn màn hình, kiểu tiêu đề). Agent đọc khi dựng.
- Quy tắc brand vẫn thắng: tiếng hiệu ứng bị cấm trong brand (`sfx.cam`) không bao giờ dùng, tiêu đề viết thường như câu nếu brand quy định.
- Độ lệch giữa các video > 2 → nói với người dùng là các mẫu không cùng gu, hỏi có bỏ bớt video nào không.
- Xong: **xoá khoá `can_dien`**, chạy `va style-hoc kiem <id>`. Lệnh in tóm tắt: trình người dùng duyệt bằng lời thường
  (ví dụ "cắt chặt, giữ lặng tối đa 0,3 giây; phụ đề 1 dòng giữa khung tô màu từ đang nói; ~4 đồ hoạ/phút; không nhạc").

## 3b. Công thức dựng (CD-NN)
Phong cách (`styles/<id>.json`) là **thông số máy áp**; công thức dựng là **cách dựng theo dạng nội dung** để lập storyboard. Làm khi người dùng
muốn rút công thức, hoặc các video mẫu thuộc kho `references/video-samples/<b>/` (skill **video-research** — dùng lại ảnh, transcript đã có, không đo lại).
- Phân tích từng video theo mốc: Timeline · lời/nội dung · cảnh quay, bố cục · điểm cắt, nhịp · phụ đề, chữ nhấn · B-roll, đồ hoạ · nhạc, sound effect · hiệu ứng, chuyển cảnh.
  Ghi bằng chứng quan sát được; phần không chắc ghi "chưa xác định". Không mặc định video nào cũng đủ thành phần.
- So sánh, rút cách dựng lặp lại → `references/formulas/<b>/CD-NN-<ten>.md`:
  dạng nội dung + khi dùng · mạch video và cách chia cảnh (bảng mốc mẫu) · quy tắc cắt, chữ, hình, tiếng, hiệu ứng ·
  tư liệu/tài nguyên/công cụ cần (gắn `style: <id>` nếu có phong cách đi kèm) · cách kiểm chất lượng · kỹ thuật còn phải học (→ **edit-technique**) ·
  nguồn RV-.. · phiên bản + lịch sử. Cập nhật `references/formulas/<b>/README.md`.
- ⏸ Trình người dùng duyệt rồi mới lưu. Sửa công thức đã duyệt → phiên bản mới, giữ bản cũ.

## 4. Dùng
- Video mới: `va autopilot <video> --brand <b> --style <id>` hoặc `va new … --style <id>`.
- Dự án đã có: `va style <ten> <id>` rồi chạy lại các bước bị ảnh hưởng (cut-plan → apply-cuts → captions → gfx-suggest → render).
- Áp phong cách học được: cắt theo độ chặt của mẫu, tăng tốc tối đa 15% nếu người nói chậm hơn mẫu rõ rệt, phụ đề/zoom/nhạc theo mẫu,
  số đồ hoạ theo phút của mẫu; `va qa` báo khi vượt giới hạn.
- `va style list` / `va style-hoc list --brand <b>` xem các phong cách. Phân tích lại (thêm video mẫu) giữ phần Claude đã điền.

## Không làm
- Không chép nội dung, chữ, logo, nhạc của video mẫu — chỉ học cách dựng.
- Không coi lượt xem cao là bằng chứng một kỹ thuật dựng hiệu quả.
- Không áp bản nháp còn `can_dien` (va style sẽ từ chối).
