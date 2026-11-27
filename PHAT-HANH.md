# Phát hành & cập nhật plugin (nội bộ RBL)

## Cấu trúc

```
video-edit-plugin/                ← repo GitHub — phát cho mọi người
├── .claude-plugin/
│   ├── plugin.json               tên "video-edit", version
│   └── marketplace.json          marketplace "rbl-tools" (chứa chính plugin này, source "./")
├── skills/                       nghien-cuu · phan-tich-kich-ban · hoc-style · ky-thuat-moi · kich-ban · loc-source · storyboard · edit-video (+ cut-stumbles · captions · broll · motion · export · editor · tu-lai) · video-dai · bien-the · carousel · danh-gia · promo · setup · brand-setup · drive · sheet
├── workflows/quy-trinh.md        bản đồ 10 nhóm skill, bàn giao dữ liệu, điểm duyệt, thư mục
├── agents/video-qa.md            subagent duyệt bản xem thử (chỉ đọc, chạy model sonnet)
├── bin/va, bin/va.cmd            lệnh `va` (Mac/Linux/Git Bash · Windows CMD)
├── engine/                       code: scripts/ (Python), remotion/ (React), editor/ (giao diện Editor, đóng gói khi chạy), carousel/, setup.sh, setup.ps1, config.json
├── templates/                    brand kit mẫu (_mau) + CLAUDE.md cho studio
└── HUONG-DAN.md                  hướng dẫn cho người dùng

~/.video-agent/                   ← runtime trên MỖI MÁY (Python, FFmpeg, Remotion node_modules) — giữ khi cập nhật plugin
<studio>/                         ← dữ liệu RIÊNG từng người: brand-kit/<brand>/, projects/ — KHÔNG nằm trong plugin
```

Brand kit khách hàng (RBL, Gamo, Ka Coffee…) chỉ nằm trong studio của đội RBL — **không bao giờ commit vào repo plugin**
(repo được phát cho học viên).

## Repo

**https://github.com/linhtranworkcontact-alt/video-edit-plugin** (private). Marketplace: `linhtranworkcontact-alt/video-edit-plugin`
→ plugin `video-edit@rbl-tools`.
Cho học viên dùng: mời tài khoản GitHub của họ vào repo (Settings → Collaborators, quyền Read) — hoặc chuyển repo sang
public nếu muốn ai cũng cài được (khi đó không cần mời).

## Phát hành lần đầu

1. Tạo repo GitHub (private nếu chỉ phát cho học viên có quyền đọc; học viên cần đăng nhập GitHub trên máy).
2. Đẩy toàn bộ thư mục `video-edit-plugin/` lên repo.
3. Gửi học viên: địa chỉ repo + `HUONG-DAN.md`. Họ thêm marketplace bằng địa chỉ repo, cài plugin **video-edit**.

## Cập nhật

1. Sửa code/skill → thử trên studio nội bộ (cài plugin từ thư mục local hoặc `claude --plugin-dir <thư-mục>`).
2. Tăng `version` ở **cả** `plugin.json` và `marketplace.json` (ví dụ 1.0.0 → 1.1.0).
3. Đẩy lên GitHub. Người dùng: Plugins → Marketplaces → cập nhật (hoặc bật tự cập nhật cho marketplace `rbl-tools`).
4. Đổi thư viện Remotion (`engine/remotion/package.json`) → máy người dùng tự cài lại ở lần dựng tiếp theo.
   Đổi `engine/requirements.txt` → nhắc người dùng chạy lại "cài đặt video agent".

## Đã kiểm / chưa kiểm

| | Trạng thái |
|---|---|
| Mac chip Apple (M4) | ✅ chạy trọn quy trình |
| Mac Intel | ⚠️ chưa thử (setup.sh có hỗ trợ osx-64) |
| Windows 10/11 | ⚠️ **chưa thử trên máy thật** — setup.ps1 + đường dẫn đã viết cho Windows; cần 1 máy học viên thử trước khi phát rộng |
| Cowork | ⚠️ chưa thử — tài liệu chưa nói rõ Cowork có chạy được Python/FFmpeg/Node trên máy không |
| CapCut nhập lớp trong suốt (.mov ProRes 4444) | ⚠️ chưa thử trong CapCut thật |
| Drive `02 Video` (1.1.0) — setup, footage, publish, link --kiem, compare, import | ✅ lệnh chạy trên studio RBL với ID thật; bước kéo file + `link` trên Drive thật chưa chạy trọn |
| Drive chế độ `dong-bo` (Drive for Desktop) — Linh chốt dùng cách này | ⚠️ chưa thử — máy RBL chưa cài Drive for Desktop |
| Sheet Hệ thống Dựng video (1.2.0) — `va sheet`, ghi theo từng bước, `va approve` | ✅ `bash tests/run.sh` 25/25; nối Sheet RBL thật, ghi dòng VD-261023-01 qua connector |
| Tiếng hiệu ứng SFX (1.3.0) — `brand.json > sfx`, ghi đè từng đồ hoạ, lớp `5-hieu-ung-am-thanh.m4a` | ✅ `bash tests/run.sh` 33/33; dựng thử `--preview` bản sao dự án b5ft-founder với SFX tự tạo bằng ffmpeg. ⚠️ chưa thử với file SFX thật trên Drive, chưa thử lớp SFX trong CapCut |
| Hiệu ứng đợt 1 (1.4.0) — 8 hiệu ứng lớp video (WhipPan, GlitchCut, LightLeak, IrisWipe, PixelDissolve, FilmBurn, Spotlight, SplitScreen), LineCallout, ZoomPunch digital zoom; `va fx-import`, `va fx-list`, `va sfx-split` | ✅ `bash tests/run.sh` 42/42; `va gfx-gallery --brand rbl`; dựng thử `--preview` bản sao b5ft-founder (12 hiệu ứng + tiếng thật cắt từ file tổng hợp). ⚠️ chưa thử bản 1080p đầy đủ, chưa thử lớp video có hiệu ứng trong CapCut; `--layer overlay` không mang theo hoà trộn screen (FilmBurn nằm ở lớp video) |
| Video promo sản phẩm (1.8.0–1.9.0) — skill `promo`; từ 1.9.0 bộ shotcraft bản RBL (tiếng Việt, bỏ thương hiệu tác giả, Apache-2.0 + NOTICE) nằm trong `shotcraft/`, chép ra `~/.video-agent/shotcraft` khi dùng | ✅ build/test/render mẫu Ink Press và demo trên máy RBL. ⚠️ chưa làm trọn một video promo 9:16 thật. Cập nhật bản shotcraft: sửa ở repo local `video-shotcraft` nhánh `rbl`, rồi `git archive rbl` đè vào `shotcraft/` và đổi `.rbl-version` |

## License
Remotion: miễn phí cho cá nhân và công ty ≤ 3 người. RBL ≥ 4 người dùng cho công việc → mua Company License.
Học viên freelancer cá nhân: miễn phí. Ghi rõ điều này khi phát plugin.
