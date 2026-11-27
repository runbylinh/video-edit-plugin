# Video Edit Agent — Hướng dẫn sử dụng

Đưa video thô quay điện thoại vào, nói chuyện bằng tiếng Việt, nhận lại video dọc 9:16 hoàn chỉnh
(cắt lời vấp, phụ đề động theo thương hiệu, B-roll, đồ hoạ) — hoặc bộ file để chỉnh tiếp trong CapCut — và carousel ảnh.
Không cần biết code. Chạy trên máy bạn, miễn phí (trừ tuỳ chọn OpenAI API).

---

## 1. Cài đặt (1 lần, ~20 phút)

**Cần có:** Claude app (desktop) có tab **Code**, máy **Mac** (khuyên dùng chip M1–M4) hoặc **Windows 10/11**, ổ trống **≥ 15GB**.

1. **Cài Node.js**: tải bản **LTS** ở https://nodejs.org → cài như phần mềm bình thường → khởi động lại Claude.
   *(Windows: Claude Code cần thêm **Git for Windows** — https://git-scm.com — nếu app chưa yêu cầu thì bỏ qua.)*
2. **Cài plugin** trong Claude app → tab **Code** → nút **+** (hoặc **Plugins**) → **Add plugins / Browse plugins** →
   thêm marketplace **`linhtranworkcontact-alt/video-edit-plugin`** → cài **video-edit**.
   *(Repo đang để riêng tư: tài khoản GitHub của bạn cần được RBL mời vào repo, và máy phải đăng nhập GitHub.)*
3. Mở 1 thư mục bất kỳ trong tab Code và nói: **"cài đặt video agent"**. Agent tự cài phần còn lại
   (Python, FFmpeg, bộ chuyển giọng nói, Remotion, Chromium) vào `~/.video-agent` — không cần mật khẩu máy.
4. Agent hỏi nơi đặt **studio** (thư mục chứa thương hiệu + video của bạn). Gợi ý: `Video Studio` trong thư mục cá nhân.
   **Từ đó về sau, luôn mở tab Code tại thư mục studio này.**

> Lần đầu chuyển giọng nói, máy tải thêm model ~3GB (chỉ 1 lần).

---

## 2. Tạo thương hiệu (brand kit)

Mỗi thương hiệu / khách hàng một **brand kit** riêng trong `brand-kit/<tên>/`:

| File / thư mục | Chứa gì |
|---|---|
| `brand.json` | màu, font, kiểu phụ đề, vị trí chữ, logo, nhạc nền, zoom, chỉnh màu, tên kênh |
| `brand.md` | giọng văn, xưng hô, quy tắc chữ, từ cấm, CTA chuẩn |
| `logo/` | logo PNG nền trong suốt |
| `fonts/` | font riêng (phải có dấu tiếng Việt) |
| `music/` | nhạc nền **đã có bản quyền** |
| `broll/` | thư viện cảnh quay dùng chung mọi video |
| `style-refs/` | video mẫu để agent học phong cách |

**Chưa có bộ nhận diện?** Nói: **"tạo brand mới cho mình"**. Agent hỏi từng bước: tên, lĩnh vực, lấy màu từ logo
(hoặc đề xuất 3 bộ màu để chọn), font, nhạc, giọng văn — rồi gửi ảnh xem trước tất cả kiểu đồ hoạ theo màu của bạn.

**Có video mẫu muốn làm giống?** Kéo video vào chat: *"làm giống phong cách video này cho brand X"*.

---

## 3. Dựng video

Gõ **`/video-edit:video-edit`** (hoặc nói *"dựng video này giúp mình"* rồi kéo video vào).

Agent hỏi **brief** 1 lần: brand nào · đăng kênh nào · dài bao nhiêu · phong cách · mục tiêu/CTA · kịch bản · B-roll.
Rồi làm và **dừng cho bạn duyệt**:

1. **Bảng cắt** (đoạn vấp, nói lặp, khoảng lặng + lý do) → **bản cắt thô** để xem trước khi làm hiệu ứng
2. **Bảng B-roll** (câu nào dùng cảnh nào) + **cảnh còn thiếu** (agent không chèn bừa — báo bạn quay/tìm thêm)
3. **Bảng đồ hoạ** (chữ hook, số liệu, list, CTA…)
4. **Bản xem thử** — đã qua bước **tự kiểm tra chất lượng** (agent riêng soi chính tả, chữ bị che, đúng brand)
5. **Xuất bản cuối** — agent **luôn hỏi** trước: chỉ MP4, hay thêm bộ file cho CapCut
6. **Carousel** (nếu muốn) — duyệt chữ trước khi xuất ảnh

Bận? Nói **"cứ làm luôn"** → agent tự quyết bước 1–4, chỉ hỏi trước khi xuất bản cuối.
Làm dở? Gõ lại lệnh với tên video → agent làm tiếp đúng chỗ.

**Không muốn video "trông như AI edit"?** Khi agent hỏi phong cách, chọn **chân thật** (hoặc nói *"dựng kiểu chân thật"*).
Agent giữ nhịp thở tự nhiên, phụ đề gọn chỉ tô từ khoá, không zoom theo nhịp, không chuyển cảnh hiệu ứng, tiếng hiệu ứng chỉ pop,
không nhạc nền, tối đa 4 đồ hoạ. Video đang làm: nói *"chuyển video X sang kiểu chân thật"* (agent chạy `va style X chan-that`).

**Muốn dựng giống mấy video mình thích?** Tải 3–5 video mẫu về máy, nói *"học style từ mấy video này, đặt tên Gu X"*.
Agent đo nhịp cắt, độ chặt khoảng lặng, tốc độ nói, nhạc nền; xem khung hình để chép kiểu phụ đề, zoom, số đồ hoạ; rồi đọc tóm tắt
cho bạn duyệt. Từ đó nói *"dựng video này theo Gu X"* là xong. Agent chỉ học cách dựng, không chép chữ, logo hay nhạc của video mẫu.

**Chạy ads / làm content khoe quy trình:** sau khi dựng xong, nói *"làm 3 hook"* (mỗi bản mở đầu bằng một câu khác lấy từ chính lời bạn),
*"làm video trước/sau"* (gốc cạnh bản dựng), hoặc *"video này tốn bao nhiêu token, mất bao lâu?"* (biên lai: thời gian máy đo thật,
token Claude ước tính từ nhật ký trên máy).

### Lọc source (thư mục video/ảnh lộn xộn)

Gõ **`/video-edit:source-analysis`** (hoặc nói *"lọc source trong thư mục …"*). Agent xem 3 khung hình (đầu, giữa, cuối) của từng
clip, xếp vào nhóm, viết mô tả và từ khoá, đánh dấu clip mờ, tối, rung, quay nhầm hoặc trùng. Dashboard trên trình duyệt
(`http://localhost:5189`) cho bạn xem trực tiếp từng clip bay vào nhóm của nó.
- Kết quả là thư mục mới `<tên> (đã lọc)/01 <nhóm>/…`, `00 Cần xem lại/…`. **File gốc giữ nguyên**: thư mục mới chỉ chứa bản ảo nên không tốn thêm dung lượng.
- Muốn dọn hẳn thư mục gốc thì nói *"chuyển hẳn"*. Đổi ý thì có lệnh hoàn tác.
- Nhóm nào làm cảnh minh hoạ được thì agent hỏi bạn có đưa vào **thư viện B-roll** của brand không. Mô tả đi theo luôn, lần dựng sau không phải xem lại.

### Tự chỉnh bằng Editor (không tốn token)

Gõ **`/video-edit:video-edit`** (hoặc nói *"mở editor cho video …"*). Editor mở trên trình duyệt (`http://localhost:5188`):

- **Bấm thẳng vào chữ / đồ hoạ trên video** để chọn — kéo để dời, kéo góc để đổi cỡ; bảng bên phải sửa nội dung, font, màu, vị trí, thời gian.
- **Timeline**: kéo khối để dời, kéo hai đầu để đổi lúc hiện/tắt; **chuột phải** để nhân bản / ẩn / khoá / xoá / tách; nút **+** đầu mỗi hàng để thêm chữ, đồ hoạ, B-roll, tiếng. Phím: Space phát, ←→ từng khung, Delete xoá, ⌘D nhân bản, S tách.
- Bên trái: **Cảnh** (mỗi câu một cảnh) · **Lời thoại** (bôi chữ → Cắt / Giữ lại) · **Kho** (kéo file B-roll, tiếng, nhạc từ máy vào).
- Bên phải: **Chỉnh** · **Âm thanh** (giọng, nhạc nền, tiếng hiệu ứng) · **Màu** (sáng, ấm/lạnh, làm mịn da) · **Phụ đề** (kiểu, vị trí, cỡ, từ khoá).
- **Storyboard**: đổi bố cục từng cảnh bằng 1 click; muốn bố cục riêng → *Nhờ AI* rồi nói với agent *"làm theo yêu cầu trong editor"*.
- **Màu chủ đạo**, **tỉ lệ khung** (9:16 · 4:5 · 1:1 · 16:9), **tốc độ** (cả video / từng đoạn), **ảnh bìa**.
- **Lưu** (⌘S) → **Xuất video** (ra `output/edit-<n>.mp4`, không ghi đè bản cũ) → **Bàn giao** khi đã duyệt.

---

### Trước khi quay và sau khi đăng

Agent gồm **11 skill**: `setup` + 10 skill nghiên cứu → kịch bản → hậu kỳ → đánh giá (sơ đồ đầy đủ: `workflows/quy-trinh.md` trong plugin).
Không cần nhớ tên skill — cứ nói việc cần làm, Claude tự chọn.

| Việc | Gõ / nói | Kết quả lưu ở studio |
|---|---|---|
| Nghiên cứu video cùng ngành | `/video-edit:video-research` — *"nghiên cứu video ngành mỹ phẩm trên TikTok"* | `references/video-samples/` |
| Rút công thức kịch bản | `/video-edit:script-analysis` | `references/script-formulas/` |
| Rút công thức dựng + học style | `/video-edit:edit-analysis` — *"phân tích cách dựng mấy video này"* | `references/formulas/`, `brand-kit/<b>/styles/` |
| Học một hiệu ứng mới | `/video-edit:edit-technique` — *"học chuyển cảnh ở giây 0:12 video này"* | `assets/effects/`, `assets/catalog.csv` |
| Viết kịch bản | `/video-edit:video-script` — *"viết kịch bản 45 giây về…"* | `projects/<ten>/brief/script.md` |
| Duyệt phương án dựng | `/video-edit:video-storyboard` (tự chạy trước mọi lần render) | `projects/<ten>/work/storyboard/` |
| Bản 4:5, vuông, ngang | *"làm bản 4:5 cho Feed"* (skill `video-repurpose`) | `output/final-4x5.mp4` |
| Đánh giá video đã đăng | `/video-edit:video-performance` — gửi ảnh chụp số liệu | `projects/<ten>/performance/` |

## 4. Câu lệnh mẫu

| Bạn nói | Agent làm |
|---|---|
| "giữ lại đoạn 3", "cắt luôn câu cuối", "giữ nhịp chậm hơn" | sửa bảng cắt |
| "chữ phụ đề to hơn / lên cao / 1 dòng / in hoa" | sửa kiểu phụ đề |
| "phụ đề câu 4 sai chữ Shopee" | sửa chính tả |
| "câu 3 dùng cảnh cửa hàng", "bỏ B-roll số 2" | sửa bảng B-roll |
| "câu hook chữ to bay lên, nền mờ" · "số 300% nhảy lên" · "liệt kê 3 bước" · "zoom nhấn chữ miễn phí" · "CTA cuối: comment TÀI LIỆU" · "hiện tên mình ở đầu" | thêm đồ hoạ |
| "có những kiểu đồ hoạ nào?" | gửi ảnh mẫu |
| "bỏ nhạc video này", "nhạc nhỏ lại", "màu ấm hơn" | sửa riêng video / sửa brand |
| "dựng kiểu chân thật", "bớt hiệu ứng, nhìn đỡ AI" | phong cách chân thật (`va style <ten> chan-that`) |
| "học style từ 4 video này", "dựng theo Gu X" | học phong cách từ video mẫu (`va style-hoc`), áp bằng `va style <ten> <id>` |
| "làm 3 hook để chạy ads" | biến thể mở đầu (`va hook`) |
| "làm video trước/sau", "so sánh gốc với bản edit" | video so sánh 1080×1920 (`va so-sanh`) |
| "video này tốn bao nhiêu token / mất bao lâu" | biên lai (`va bien-lai`) |
| "xuất cho CapCut", "cho mình file phụ đề srt" | xuất bộ file có lớp / .srt |
| "làm bản 4:5 / vuông / ngang cho video X" | bản phụ đổi tỉ lệ, giữ bản 9:16 (`va render <ten> --ti-le 4:5`) |
| "làm carousel 8 slide, CTA là lưu bài" | carousel 1080×1350 |
| "video X đang tới đâu?", "có những dự án nào?" | báo tiến độ |
| "kiểm tra máy giúp mình" | kiểm tra cài đặt |
| "làm video giới thiệu website/app này", "video ra mắt tính năng" | video promo từ ảnh chụp sản phẩm (skill `video-edit › promo`, lần đầu agent tự cài thư viện ~1 phút) |

---

## 5. File kết quả

`projects/<tên-video>/output/`

| File | Dùng để |
|---|---|
| `final.mp4` | đăng ngay — 1080×1920, 30fps |
| `final-preview.mp4` | bản xem thử nhẹ |
| `cut-preview.mp4` | bản cắt thô (chưa phụ đề/hiệu ứng) |
| `export/` | bộ file cho CapCut/Premiere/DaVinci: `1-video-cat.mp4`, `2-broll.mov`, `3-chu-va-do-hoa.mov` (nền trong suốt), `4-nhac-nen.m4a`, `5-hieu-ung-am-thanh.m4a` (nếu có tiếng hiệu ứng), `phu-de.srt`, `HUONG-DAN-GHEP.txt` |
| `carousel/` | ảnh slide + `tong-quan.png` |

**Mở trong CapCut:** kéo mọi file vào timeline, **tất cả đặt tại 00:00**, xếp từ dưới lên: video cắt → B-roll → chữ & đồ hoạ;
nhạc ở track âm thanh. *(File project CapCut gốc chưa hỗ trợ — CapCut không công bố định dạng.)*

### Lưu lên Google Drive (tuỳ chọn)
Nói "nối Drive" và dán link thư mục **Media Assets/02 Video** của brand. Agent tạo các thư mục còn thiếu rồi dùng chung cấu trúc:

```
02 Video/
├── 01 Source thô/   01 Footage theo việc/<VD · tên> · 02 B-roll dùng chung · 03 Âm thanh (Nhạc nền, Hiệu ứng âm thanh)
│                    04 Đồ hoạ động & Intro-Outro · 05 Video tham khảo
└── 02 Final/        00 Mẫu đã duyệt · <năm-tháng>/<VD · tên>/  (MP4, .srt, bộ CapCut .zip, carousel, file nguồn .zip)
```
Mỗi video có mã **VD-YYMMDD-NN**. Video lớn không đi qua Claude được → agent tạo sẵn thư mục, gửi link, **bạn kéo file vào**,
rồi agent kiểm lại tên + dung lượng trên Drive mới báo "đã bàn giao". Máy có Google Drive for Desktop thì agent chép thẳng.

### Sheet "Hệ thống Dựng video" (tuỳ chọn)
Nói "nối Sheet" và dán link Sheet trong `02 Video`. Agent tự ghi tiến độ từng video: tab 01 (brief, trạng thái, bước đang làm,
duyệt, link), tab 02 (tư liệu trên Drive), tab 03 (nhật ký từng bước). Agent chỉ ghi ô nó đổi — ô bạn tự ghi được giữ nguyên.

---

## 6. Mẹo quay để agent cắt chuẩn

- Vấp thì **dừng 1 giây rồi nói lại CẢ CÂU** — agent giữ lần nói tốt nhất/cuối cùng.
- Có kịch bản thì cắt chính xác hơn nhiều. Nói thêm ngoài kịch bản → agent hỏi giữ hay bỏ.
- Mic cài áo, phòng ít vang. Quay **dọc**. Chừa khoảng trống phía trên đầu (đồ hoạ hay nằm ở đó).

---

## 7. Mac và Windows

| | Mac chip Apple (M1–M4) | Mac Intel / Windows |
|---|---|---|
| Chuyển giọng nói (video 3 phút) | ~1–2 phút (dùng chip đồ hoạ) | ~5–15 phút (chạy CPU) |
| Dựng video, carousel | như nhau | như nhau (tuỳ máy) |
| Máy chậm quá? | — | nói *"dùng bản chuyển giọng nói nhanh"* (model turbo) hoặc OpenAI API (**trả phí**, agent hỏi trước) |

---

## 8. Xử lý sự cố

| Hiện tượng | Làm gì |
|---|---|
| Agent không biết lệnh / không thấy skill | Kiểm tra plugin **video-edit** đã bật (Plugins). Mở đúng thư mục studio. |
| "Chưa cài đặt" / thiếu công cụ | Nói "cài đặt video agent" — chạy lại an toàn, phần đã cài được bỏ qua |
| Câu kịch bản "KHÔNG TÌM THẤY" | Thường do máy nghe sai số/tên riêng — agent tự kiểm tra, bạn xác nhận |
| Phụ đề sai chính tả | "phụ đề câu X sai chữ Y, đúng là Z" |
| Hết ổ cứng | Xoá `projects/<video-cũ>/work/` và `output/export/` (giữ `final.mp4`) |
| Cập nhật plugin xong bị lỗi | Nói "kiểm tra máy giúp mình" — agent tự cài lại phần thay đổi |

---

## 9. Bản quyền & chi phí

- Mọi công cụ miễn phí, chạy trên máy bạn — **video không bị gửi lên mạng** (trừ khi bạn đồng ý dùng OpenAI API).
- **Remotion** (bộ dựng hình): miễn phí cho **cá nhân / freelancer / công ty ≤ 3 người**. Công ty từ 4 người trở lên cần mua
  license tại remotion.pro trước khi dùng cho công việc.
- Nhạc, B-roll, font, logo bạn đưa vào: bạn chịu trách nhiệm bản quyền.
