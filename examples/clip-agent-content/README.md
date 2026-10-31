# clip-agent-content (dự án mẫu của video-edit)

Trước đây là repo riêng `clip-agent-content`, nay gộp vào plugin `video-edit`. Mã dựng và tài liệu của clip "Claude Agent Research Content cực tiện lợi cho Marketers" (Run by Linh, TikTok và Reels).

## Có gì ở đây
- `docs/phong-cach-edit-tong-hop.md`: tổng hợp phong cách edit từ ba clip mẫu (bố cục, chữ, hiệu ứng, icon, âm thanh) và cách áp dụng cho Run by Linh.
- `docs/noi-dung-dang.md`: caption và hashtag cho TikTok, Reels.
- `remotion/`: hai composition Remotion. `Main` là bản đầu (khung đen, đồ hoạ hồng tím), `Style2` là bản bám style Ads 9 (nền lưới/tím hồng, thẻ màn hình, icon thương hiệu, phụ đề một dòng nghiêng).
- `scripts/`: cắt/ghép đoạn nói (`build_base.py`), chèn đoạn kết quả research (`ins_build.py`), khớp mốc màn hình quay với video DJI bằng tương quan âm thanh (`prep.py`), tạo phụ đề một dòng (`caps2.py`), chép lời có mốc từng từ (`w3.py`).
- `data/`: props, danh sách cảnh, bản đồ cắt (`keep.json`, `ins.json`) dùng để dựng lại.

## Không đẩy lên repo
Video nguồn (DJI, quay màn hình), `base.mp4`, các dải màn hình và mọi file mp4 (xem `.gitignore`). Logo và font của brand lấy từ `video-studio/brand-kit/rbl`.

## Dựng lại (trên máy của Linh)
Cần runtime của plugin `video-edit` (`~/.video-agent`: ffmpeg, mlx-whisper, Remotion).
1. `scripts/build_base.py` tạo `base.mp4` từ bản ghép thô, rồi `ins_build.py` chèn đoạn research.
2. `scripts/w3.py` chép lời, `scripts/caps2.py` tạo trang phụ đề, `scripts/prep.py` tạo các dải màn hình.
3. Trong `remotion/`: `npx remotion render src/index.ts Style2 out.mp4 --props ../data/props2.json --public-dir public`.

Đường dẫn đặt qua biến môi trường: `CLIP_WORK` (thư mục làm việc, mặc định `work/`), `CLIP_GHEP_THO` (bản ghép thô), `CLIP_MAN_HINH` (video quay màn hình). `caps2.py` dùng `engine/scripts` của chính plugin này.

## Quy tắc âm thanh
Chỉ dùng `pop.mp3`. Không dùng `ting.mp3` và `woosh.mp3` (file woosh có giọng nói).
