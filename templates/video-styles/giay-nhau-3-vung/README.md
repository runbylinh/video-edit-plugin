# Style "Giấy nhàu 3 vùng"

Video dọc 9:16 cắt từ buổi học, livestream hay video nói chuyện có chiếu màn hình. Kiểu tự nhiên, không cầu kì: người nói giữ khung ngang, màn hình và sơ đồ là cảnh riêng, phụ đề 1 dòng.

## Nhìn tổng thể

| Thành phần | Quy cách |
|---|---|
| Nền | Giấy trắng nhàu sáng (`scripts/tao_nen_giay.py`), không dùng ảnh có bản quyền |
| Màu | Đen `#111111` chữ · trắng thẻ/khung · tím `#6864AE` tiêu đề mở đầu, nhãn nhỏ, phần đang nói · hồng `#FF24A0` khối từ khoá chữ trắng, số bước, khung chỉ chỗ |
| Chữ | Be Vietnam Pro 700–900 |
| Vùng chữ (trên) | Tiêu đề mở đầu 5 giây (tím, cụm chốt trong khối hồng), sau đó là ý chính từng cảnh, có nhãn nhỏ tím phía trên ("Làm thử", "1/3"…) |
| Vùng nội dung (giữa) | Mỗi lúc **một thứ**: người nói 16:9 (không cắt, không zoom người) · màn hình để trọn trong khung (không cắt lẹm) · sơ đồ |
| Phụ đề (dưới) | **1 dòng**, ~5 chữ, không để trang 1–3 chữ, không ngắt giữa từ ghép; từ khoá trong khối hồng |
| Chuyển cảnh | Hiện dần nhẹ khi đổi loại nội dung; giữa các màn hình liên tiếp thì cắt cứng |
| Tiếng | ~1 tiếng / 15 giây: pop, chụp ảnh, gõ phím, chuyển cảnh nhẹ. Không nhạc nền. Không dùng ting, woosh |
| Âm lượng | Chuẩn hoá -14 LUFS sau khi render |

## Các kiểu sơ đồ (vẽ thành hình, chữ chỉ là nhãn ngắn)

| `type` | Dùng khi | Cấu hình |
|---|---|---|
| `hub` | Liệt kê nguồn, kênh, công cụ (3–6 mục) | tâm kính lúp + logo xung quanh, mỗi logo hiện đúng lúc nói (`logo`: facebook, threads, maps, target; khác thì ô chữ cái) |
| `pipeline` | Giải thích cơ chế, dữ liệu đi qua các bước | trang web → chụp màn hình → AI → bảng kết quả |
| `compare` | So sánh 2 cách làm | 2 danh sách đặt cạnh nhau, bên ít dòng, bên đầy dòng, ghi chú 2–5 chữ |
| `steps` | Hướng dẫn 2–4 bước | vòng tròn icon nối mũi tên, bước đang nói tô tím (`icon`: download, page, type, cursor, keys, camera, spark, ads, video, search, globe, lock) |
| `list` | Liệt kê có dấu ✓/✗ (việc làm được / bị bỏ qua, đọc được / không đọc được) | thẻ trắng icon + nhãn, dấu ✓ xanh hoặc ✗ hồng (chữ gạch), `hot` tô tím ô đầu, mỗi dòng hiện đúng lúc nói |
| `swap` | Cách cũ → cách mới | thẻ cách cũ bị gạch hồng → mũi tên → thẻ cách mới, mỗi thẻ 1 nhãn + 1 tag ngắn ("đắt" / "miễn phí") |

Khối khác trong `blocks`: `screen` có `tag` (nhãn tím góc trên: đang xem công cụ nào) và `from` (bắt đầu giữa file); `cta` (thẻ cuối: `big`, `small`). Logo của `hub` có thêm `ads` (thư viện quảng cáo).

Nhãn trong sơ đồ tối đa 2–4 chữ, viết như lời nói thường.

## Bài học khi cắt (đã gặp)

- **Viết lại mạch, đừng đi theo thứ tự buổi học**: chốt 1 câu thông điệp, mở bằng kết quả/bằng chứng, rồi mới "vì sao → ai cần → làm thế nào → CTA".
- **Bỏ lời dẫn demo** ("như thế này", "các anh chị thấy không ạ", "đây này") và từ đệm ("gọi là", "đấy ạ", "nhá"), câu lặp — cắt theo từng chữ bằng `scripts/cat_theo_cho_lang.py` để điểm cắt rơi vào chỗ lặng thật.
- **Không bắt đầu giữa câu**: chữ đầu tiên của video phải là đầu một câu.
- **Che chỗ nối**: người nói chỉ hiện ở đoạn nói liền; chỗ nối nằm dưới màn hình hoặc sơ đồ.
- **Phụ đề lấy từ bản chép gốc** rồi quy đổi mốc (không chép lại từ tiếng đã cắt — Whisper nghe sai ở chỗ nối); ngắt trang ở chỗ mở câu mới (`br`).
- **Màn hình**: chọn lúc đã có kết quả, tránh trang đang tải — màn hình trống thì thay bằng sơ đồ `list`.
- **Hook bằng nỗi đau thật**, là một câu nói liền (không cắt) có mặt người nói; tìm trong cả buổi, không chỉ quanh đoạn demo.

## Quy trình

1. **Storyboard trước** — trình storyboard HTML (khung hình từng cảnh, mốc cắt, lời, sơ đồ, tiếng) và chờ duyệt rồi mới dựng.
2. **Chọn đoạn**: ưu tiên một mạch nói liền, chỉ bỏ câu đệm. Ghép người nói (16:9) thành `public/speaker.mp4`, tiếng thành `public/voice.wav`, màn hình đã crop thành `public/scr-*.mp4` — tất cả cùng một timeline.
3. **Chép lời có mốc từng chữ** cho file gốc (whisper `word_timestamps`), sửa tên riêng; chọn khoảng chữ giữ (`keep.json`) rồi `python scripts/cat_theo_cho_lang.py words-goc.json keep.json goc.wav ra/` → `clips.json` (ghép tiếng, người nói, màn hình theo đúng các khoảng này) + `words.json`; chạy `python scripts/chia_phu_de.py words.json remotion/src/captions.json` (sửa danh sách từ khoá `KEY` cho hợp video).
4. **Nền**: `python scripts/tao_nen_giay.py remotion/public/giay-nhau.png`.
5. **Dữ liệu video**: chép `video.example.json` thành `remotion/src/video.json`, sửa `blocks` (vùng giữa), `tops` (vùng chữ), `diagrams`, `sfx`. Mốc lấy từ `words.json` để đồ hoạ hiện đúng lúc nói.
6. **Chạy**: trong `remotion/`, nối `node_modules` tới bộ Remotion của máy (`~/.video-agent/remotion/node_modules`), chụp thử `remotion still src/index.ts Main ra.png --frame=N`, rồi `remotion render src/index.ts Main ra.mp4 --crf=19`; cuối cùng chuẩn hoá tiếng `ffmpeg -i ra.mp4 -c:v copy -af "highpass=f=80,loudnorm=I=-14:TP=-1.5:LRA=11" -c:a aac -b:a 192k cuoi.mp4`.

Tiếng hiệu ứng lấy từ `shotcraft/template/public/audio/` của plugin (pop, click-camera, keyboard, transition-soft), chép vào `remotion/public/`.
