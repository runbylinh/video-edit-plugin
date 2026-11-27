# Motion graphic bằng mô tả

Lệnh `va` = `${CLAUDE_PLUGIN_ROOT}/bin/va` (dùng đường dẫn đầy đủ nếu `va` không chạy). Chạy trong thư mục studio. Đồ hoạ lưu trong `projects/<ten>/work/timeline.json > graphics[]`
(định dạng đầy đủ ở đầu `${CLAUDE_PLUGIN_ROOT}/engine/scripts/graphics.py`). Danh mục component + tham số + mặc định:
`${CLAUDE_PLUGIN_ROOT}/engine/remotion/src/graphics/catalog.json`. Ảnh xem trước mọi mẫu: `brand-kit/<brand>/graphics-gallery.png`
(tạo lại bằng `va gfx-gallery --brand <brand>` sau khi đổi brand — gửi ảnh này khi người dùng hỏi "có những kiểu nào").

## Thư viện (28 component)

| Người dùng nói kiểu… | type |
|---|---|
| "câu hook chữ to bay lên, nền mờ", "tiêu đề giữa màn hình" | `TitlePop` (animation fly-up/pop/typewriter; background blur/dim/none) |
| "nhãn MẸO 1", "sticker HOT", "chữ MIỄN PHÍ nghiêng" | `KeywordBadge` |
| "số 300% nhảy lên", "doanh thu chạy từ 0 tới 2 tỷ" | `CounterNumber` |
| "liệt kê 3 ý", "checklist", "các bước" | `BulletList` (icon number/check/dot/cross) |
| "mũi tên chỉ vào…" | `Arrow` (toX/toY 0–1 theo khung hình; from left/right/top/bottom) |
| "zoom nhấn vào chữ…", "phóng to mặt khi nói câu này" | `ZoomPunch` (phóng chính video người nói) |
| "digital zoom chữ EDIT to màu vàng", "zoom giật từng nấc theo chữ" | `ZoomPunch` + `snap: true` + `text` (chữ khoá to màu nhấn; nối nhiều mục liền nhau, `amount` tăng dần = zoom từng nấc) |
| "hiện tên và chức danh" | `LowerThird` |
| "CTA cuối video", "kêu gọi theo dõi/mua hàng" | `CTA` (thường `"at": "end"`) |
| "thanh tiến trình" | `ProgressBar` (chạy cả video, không cần neo) |
| "trích dẫn câu nói / feedback khách" | `QuoteCard` |
| "so sánh trước/sau", "nên/không nên" | `Compare` |
| "chớp trắng chuyển ý", "chuyển cảnh" | `Flash` (white/swipe) |
| "whip pan", "lia máy chuyển cảnh" | `WhipPan` ★ (direction left/right/up/down) |
| "glitch", "nhiễu tín hiệu chuyển cảnh" | `GlitchCut` ★ |
| "light leak", "loé sáng ấm chuyển ý" | `LightLeak` ★ (colors warm/brand) |
| "vòng tròn mở ra từ mặt", "iris" | `IrisWipe` ★ (x, y = mặt; điểm cắt ở CUỐI) |
| "vỡ pixel chuyển cảnh" | `PixelDissolve` ★ |
| "film burn", "cháy phim / lửa chuyển cảnh" | `FilmBurn` ★ (file của brand — `asset` lấy từ `va fx-list`) |
| "bung đa giác", "mảnh giấy bung ra" | `PolyBurst` ★ (sides, spin, edge) |
| "chớp mắt", "nhắm mắt mở ra cảnh mới" | `EyeBlink` ★ (hợp cả khi 2 đoạn cùng khung) |
| "cuộn phim", "lấy nét cuộn phim", "kéo như phim 35mm" | `FilmRoll` ★ |
| "bàn tay kéo cảnh vào", "kéo trượt" | `HandSlide` ★ (from right/left, y = chỗ bàn tay) |
| "xoáy", "biến dạng xoáy" | `SwirlSpin` ★ (turns, direction) |
| "cắt chéo", "nhát chém" | `SlashWipe` ★ (angle) |
| "đèn rọi vào tôi", "tối xung quanh" | `Spotlight` ★ (x, y, radius) |
| "chia đôi màn hình trên rộng dưới cận", "chia 3 cột" | `SplitScreen` ★ (layout rows/cols/rows-cols; x, y = mặt) |
| "kẻ line chú thích", "đường kẻ chỉ vào … kèm chữ" | `LineCallout` (mẫu của brand — xem `brand-kit/<b>/do-hoa-dong/_preview-ke-line.jpg`, `asset` từ `va fx-list`) |
| "icon Claude / Facebook / TikTok / Google Drive…", "hiện logo công cụ" | `BrandIcon` (name: claude, facebook, meta, tiktok, googledrive, googlesheets, instagram, youtube; nảy vào, nhún và lắc nhẹ; `delay` để các icon vào lần lượt) |
| "khoanh vào chỗ này", "khung hồng chỉ vào danh sách lệnh" | `MarkBox` (x, y, w, h 0–1 theo khung hình; viền phát sáng nhấp nháy) |
| "tiêu đề bước 1", "tên cảnh phía trên màn hình" | `SectionTitle` (big + sub; chữ nghiêng đậm, hiện kiểu glitch) |
| "emoji ✅ khi chốt ý", "sao pixel", "sticker nhỏ ở góc" | `Sticker` (kind emoji/pixel) |
| "nhãn hiện theo từng từ rồi cộng dồn", "liệt kê mà vẫn thấy mặt", "pill cạnh người nói" | `PillStack` (items; `at` = giây lệch từng nhãn tính từ word_from — lấy từ thời điểm nói từ đó; colors xoay vòng; x/y/align) |
| "số 5 năm to bên trái kèm nhãn nhỏ", "+1000 học viên cạnh mặt" | `BigStat` (text + sub; viền trắng dày; phụ đề vẫn chạy; xen kẽ trái/phải) |
| "màn nền tím với ảnh hiện dần", "lưới thumbnail module", "3 ảnh vai trò trên nền brand" | `BrandBoard` (title + images[{file: 'input/…', label}]; nền phẳng màu brand, ảnh khung trắng hiện lần lượt) |

★ = **lớp video**: biến đổi chính video người nói (không phải lớp phủ), nên bị B-roll toàn màn hình che và nằm trong
`video.mp4` khi xuất CapCut. Với 1 video talking-head, chuyển cảnh nên đặt **ngay chỗ nối 2 đoạn** (chỗ đã cắt) hoặc lúc
đổi ý: điểm cắt là GIỮA hiệu ứng → neo `word_from` = từ đầu câu mới + `"offset": -0.25` (nửa duration). Sau điểm cắt video tự
"cắt sang cận" (`punch` 0.3, giữ `punchHold` 3 giây) như đổi góc máy; `punch: 0` để giữ khung. `x`/`y` (0–1) của Spotlight,
IrisWipe, SplitScreen là vị trí MẶT trong video — chụp `va gfx-still` để ước lượng, đừng đoán.
Dùng có chừng: 1–3 chuyển cảnh cho video 60 giây là đủ.

**Hiệu ứng dạng file của brand** (`FilmBurn`, `LineCallout`): file nằm ở `brand-kit/<brand>/do-hoa-dong/` (bản nhẹ, đã đổi),
nhập từ zip/thư mục tải trên Drive `02 Video/01 Source thô/04 Đồ hoạ động & Intro-Outro` bằng `va fx-import <zip|thư-mục> --brand <b>`
(tự nhận: video nền trong suốt → kẻ line; video ≤ 3s nền đen → film burn). `va fx-list --brand <b>` = danh sách id; ảnh
`do-hoa-dong/_preview-<nhóm>.jpg` để người dùng chọn mẫu (gửi ảnh khi hỏi "có những kiểu kẻ line nào"). `asset` bỏ trống = tự chọn.

> **Phong cách chân thật** (`project.json > style_preset: chan-that`): làm theo [quy tắc chân thật](chan-that.md), mục **Đồ hoạ**.

## Quy trình

1. **Tìm chỗ neo**: `va gfx-list <ten> --words` → danh sách câu và số `i` của từng từ.
   "Lúc nói chữ X" → `word_from` = số i của chữ X. "Cả câu" → `word_from` = từ đầu, `word_to` = từ cuối câu.
   Đầu/cuối video → `"at": "start"` / `"at": "end"`.

2. **Dịch mô tả → mục trong `graphics[]`**: chọn `type` theo bảng trên, điền `props` (chỉ dùng tham số có trong
   catalog.json), ghi lại lời người dùng vào `mo_ta`, `id` không trùng. Nội dung chữ: ngắn, đúng chính tả
   có dấu; chữ lấy đúng ý người nói, đúng giọng văn và quy tắc chữ trong `brand.md` (không bịa số liệu — số phải có trong lời nói/kịch bản hoặc người dùng đưa).
   Người dùng mô tả mơ hồ ("làm cho sinh động") → tự đề xuất 3–6 đồ hoạ ở các ý chính, liệt kê để duyệt.

3. **Kiểm tra**: `va gfx-check <ten>` → bảng `work/graphics.md` + cảnh báo:
   - lỗi loại/tham số → sửa ngay;
   - "đè lên B-roll" → đồ hoạ nền mờ đè B-roll thường vẫn ổn, nhưng hỏi người dùng nếu B-roll quan trọng;
   - "(lớp video) bị B-roll … che" (ZoomPunch, chuyển cảnh, Spotlight, SplitScreen) → dời hiệu ứng hoặc rút ngắn B-roll;
   - "không có mẫu …/brand chưa có mẫu" (FilmBurn, LineCallout) → `va fx-list`, hoặc nhập mẫu bằng `va fx-import`.
   Tự soát thêm: 2 đồ hoạ lớn không chồng nhau; đồ hoạ không kéo sang câu sau (dùng `word_to`);
   câu hook đầu và CTA cuối là chỗ đáng đầu tư nhất.

4. **Tự xem trước khi gửi**: `va gfx-still <ten> <giây>` chụp đúng khung hình → Read ảnh để kiểm tra chữ tràn,
   bị che, sai dấu. Sau đó `va render <ten> --preview`, gửi file + bảng graphics.md cho người dùng.

5. **Sửa theo lời người dùng** ("chữ hook to hơn" → `props.size`; "đổi màu nhãn" → `props.color`;
   "CTA lâu hơn" → `duration`; "bỏ mũi tên" → xoá mục) rồi lặp lại bước 3–4.
   Bản cuối: skill **video-edit › xuất file** (luôn hỏi duyệt trước).

## Tiếng hiệu ứng (SFX)
Đồ hoạ tự kêu đúng lúc xuất hiện theo `brand-kit/<brand>/brand.json > sfx` (`enabled`, `volume`, `duck`, `map`: loại đồ hoạ →
file trong `music/sfx/`, vd `Flash` → whoosh, `TitlePop`/`KeywordBadge` → pop, `CounterNumber` → tick, `CTA` → ding). Nhạc nền
tự giảm (`duck`) trong lúc tiếng kêu. Cột "Tiếng" trong `work/graphics.md` cho biết mục nào kêu tiếng gì.
Plugin KHÔNG kèm file âm thanh: lấy từ Drive `02 Video/01 Source thô/03 Âm thanh/Hiệu ứng âm thanh` bằng skill **setup › Drive**
(`va drive import sfx …`). File tổng hợp nhiều tiếng (1 video/1 file chứa cả chục tiếng) → `va sfx-split <file> --brand <b> --dry`
xem các đoạn, rồi chạy lại với `--names a,b,…` (tách theo khoảng lặng) hoặc `--cuts "<giây bắt đầu từng tiếng>"` khi các tiếng nối
sát nhau (lấy mốc từ lúc nhãn chữ trên màn hình đổi — chụp khung để đọc tên). Đoạn có giọng người nói đè lên thì bỏ, đừng cắt.
Gợi ý gán cho loại mới: chuyển cảnh → whoosh (bộ kiểu CapCut nên khớp tiếng với chuyển động: `PolyBurst` → tiếng giấy, `EyeBlink`/`HandSlide` → click máy ảnh, `GlitchCut` → glitch, `FilmRoll` → máy chiếu phim, `SwirlSpin` → tiếng vặn, `SlashWipe` → tiếng chém — chỉ gán khi brand đã có file và người dùng duyệt), IrisWipe/SplitScreen → pop, LineCallout/LightLeak → ting/ding, Spotlight → suspense, `SectionTitle`/`Sticker`/`BrandIcon` → pop.
**Nên để tiếng hiệu ứng thưa** (vài điểm mỗi video, lúc thẻ/bước mới hiện ra và một tiếng kết) và **kiểm tra file sạch** trước khi dùng: chép lời file ngắn bằng whisper để chắc không có giọng nói (đã gặp một file "woosh" chứa lời nói). Không gán tiếng nào mà brand đã bỏ: đặt loại đồ hoạ đó thành `null` trong `sfx.map`.
`va gfx-check` cảnh báo "thiếu file tiếng" → tiếng đó bị bỏ, video vẫn dựng được.

| Người dùng nói | Sửa |
|---|---|
| "thêm tiếng whoosh chỗ chớp/chỗ này" (1 đồ hoạ) | mục đó trong `graphics[]`: `"sfx": "whoosh.mp3"` (kêu cả khi brand tắt SFX) |
| "bỏ tiếng ở chỗ này" | mục đó: `"sfx": null` |
| "tiếng chỗ này nhỏ lại / to lên" | mục đó: `"sfx_volume": 0.3` (0–1, thay cho âm lượng brand) |
| "tiếng hiệu ứng nhỏ lại" (mọi video) | `brand.json > sfx.volume` (vd 0.5 → 0.3) |
| "nhạc đừng nhỏ đi khi có tiếng" | `brand.json > sfx.duck` (1 = không giảm) |
| "thêm whoosh cho mọi chỗ chớp" / "bỏ tiếng pop" (mọi video) | `brand.json > sfx.map` thêm/xoá loại đồ hoạ |
| "bỏ hết tiếng hiệu ứng" (mọi video) | `brand.json > sfx.enabled: false` |
| "video này không cần tiếng hiệu ứng" (chỉ 1 video) | `timeline.json > "sfx": null` (đồ hoạ ghi `sfx` riêng vẫn kêu → xoá luôn nếu cần) |

Sửa xong: `va gfx-check <ten>` rồi `va render <ten> --preview`. Đổi `brand.json` là đổi cho MỌI video của brand — hỏi lại nếu
người dùng chỉ muốn đổi cho video này.

## Khi thư viện không có kiểu người dùng cần
Component mới cho riêng 1 người dùng KHÔNG viết vào plugin (bị xoá khi cập nhật). Báo người dùng/đội RBL để bổ sung
vào plugin. Khi đang phát triển plugin: viết trong `engine/remotion/src/graphics/` (theo mẫu trong `Text.tsx`/`Data.tsx`/`Misc.tsx`: nhận
`{props, brand, frames}`, dùng `useEnterExit`, màu từ `colorOf(brand, …)`, font từ `fontOf(brand)`; hiệu ứng lớp video theo mẫu
`Transitions.tsx`/`Stage.tsx`: nhận thêm `{frame, video, uid}`, ghi `"layer": "video"` trong catalog, đăng ký ở `VIDEO_FX`), khai báo trong
`catalog.json` (mo_ta, vi_du_mo_ta, duration, hideCaptions, props, vi_du_props), đăng ký trong `graphics/index.tsx`,
kiểm tra kiểu trong `~/.video-agent/remotion` (`npx tsc --noEmit`), rồi `va gfx-gallery --brand <brand>` để kiểm tra bằng mắt.
