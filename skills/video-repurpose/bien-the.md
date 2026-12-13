# Biến thể, trước/sau, biên lai

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va`. Chạy trong thư mục studio. Dự án phải đã cắt vấp (có `work/timeline.json`).

## A. Biến thể hook (chạy thử ads)
1. `va hook <ten> --de-xuat` → `work/hook-de-xuat.md`: các câu trong video chấm điểm làm câu mở đầu (câu hỏi, con số, từ móc;
   trừ điểm câu nhắc câu trước / có "nó, cái đó"). Bản hiện tại = **A**.
2. Claude **đọc từng câu**, chọn 2–3 câu đứng một mình vẫn hiểu, gây tò mò và khác góc nhau (câu hỏi / con số / nỗi đau).
   Trình người dùng: A + các câu chọn, mỗi câu 1 dòng, kèm lý do ngắn.
3. `va hook <ten> --tao 2,5,6` → dự án `<ten>-hook-1`, `-hook-2`… Mỗi bản phát câu đó ở giây 0 rồi tới video như cũ; câu bị bỏ ở chỗ cũ
   (`--giu-cho-cu` để lặp lại kiểu cold open). Đồ hoạ, B-roll, phụ đề, phong cách tự đi theo. Thêm chữ tiêu đề cho câu hook nếu brief cần
   (skill **video-edit › hiệu ứng & đồ hoạ**; viết thường như câu nếu brand quy định).
4. Dựng xem thử từng bản (`va render <ten>-hook-N --preview` — chạy nền) hoặc thêm `--render` ở bước 3. Đặt tên khi bàn giao:
   `… · hook 1/2/3` để người chạy ads biết bản nào.

## B. Video trước/sau
`va so-sanh <ten> [--kieu canh|noi] [--giay 20] [--tieu-de "…"] [--nhan-truoc "Video gốc"] [--nhan-sau "Đã dựng"]`
- `canh`: 2 khung cạnh nhau trên nền màu brand, khung bản dựng viền màu nhấn. Hai bên chạy cùng lúc nên bên gốc lệch lời dần vì còn vấp.
- `noi`: gốc vài giây (`--giay-truoc 4`) rồi cắt sang bản dựng.
- Cần bản dựng (`output/final.mp4`, chưa có thì `final-preview.mp4`). Ra `output/so-sanh-<kieu>.mp4` 1080×1920.
- Xem 2–3 khung (`ffmpeg -ss … -frames:v 1`) trước khi đưa người dùng. Video gốc HDR thì khung "gốc" sẽ nhạt hơn, báo trước.

## C. Biên lai
`va bien-lai <ten>` → `output/bien-lai.md`:
- **Thời gian máy** từng bước, đo thật (mọi lệnh `va` trên dự án tự ghi vào `work/thoi-gian.jsonl`; dự án làm trước bản 1.14 không có).
- **Token Claude (ước tính)** đọc từ nhật ký Claude Code trên máy này (không gửi đi đâu): các phiên có nhắc tên dự án, từ lần nhắc đầu
  tới lần nhắc cuối. Phiên làm nhiều video cùng lúc sẽ bị tính dư. Nói rõ là ước tính khi báo người dùng.
- Muốn quy ra tiền / so với dựng tay: người dùng tự đặt giá và số phút trong `studio.json > bien_lai` (xem `va bien-lai --help`).
  Không tự bịa giá hay số phút dựng tay.
- Hợp làm content "dựng video này tốn bao nhiêu": dùng số trong biên lai, không làm tròn cho đẹp.
