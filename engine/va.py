"""Lệnh chung của Video Edit Agent:  va <lệnh> [tham số]   (chạy `va` không tham số để xem danh sách)."""
import os
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE / "scripts"
sys.path.insert(0, str(SCRIPTS))

from common import env_bin_dirs  # noqa: E402

# FFmpeg của runtime phải nằm trong PATH (mlx-whisper, Playwright, Remotion gọi trực tiếp)
os.environ["PATH"] = os.pathsep.join(str(d) for d in env_bin_dirs()) + os.pathsep + os.environ.get("PATH", "")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

COMMANDS = {
    # lệnh: (script, tham số chèn thêm, mô tả)
    "doctor": ("status.py", ["--doctor"], "kiểm tra máy đã cài đủ chưa"),
    "studio-init": ("studio_init.py", [], "biến thư mục hiện tại thành studio (brand-kit/ + projects/)"),
    "brand-new": ("brand_kit.py", ["new"], "tạo brand kit mới từ mẫu: va brand-new <ten>"),
    "brand-colors": ("brand_kit.py", ["colors"], "lấy màu chủ đạo từ logo/ảnh: va brand-colors <ảnh>"),
    "status": ("status.py", [], "tiến độ dự án: va status [ten]"),
    "new": ("new_project.py", [], "tạo dự án: va new <ten> <video> --brand <b> [--script] [--broll] [--platform] [--length]"),
    "transcribe": ("transcribe.py", [], "chuyển giọng nói → chữ"),
    "cut-plan": ("cut_plan.py", [], "đề xuất cắt lời vấp/khoảng lặng"),
    "apply-cuts": ("apply_cuts.py", [], "áp dụng cắt → timeline.json"),
    "render-cut": ("render_cut.py", [], "xuất bản cắt thô (chưa phụ đề) [--preview]"),
    "captions": ("build_captions.py", [], "chia phụ đề"),
    "loc-source": ("sources.py", [], "lọc source: va loc-source quet|xem|nhom|luoi|ghi|xep|hoan-tac|broll|list"),
    "broll-scan": ("broll_scan.py", [], "quét B-roll (dự án + thư viện brand)"),
    "broll-match": ("broll.py", ["match"], "ghép B-roll nháp"),
    "broll-apply": ("broll.py", ["apply"], "ghi B-roll vào timeline"),
    "gfx-list": ("graphics.py", ["list"], "danh sách câu + số từ để neo đồ hoạ [--words]"),
    "gfx-check": ("graphics.py", ["check"], "kiểm tra đồ hoạ"),
    "gfx-still": ("graphics.py", ["still"], "chụp 1 khung hình: va gfx-still <ten> <giây>"),
    "gfx-gallery": ("graphics.py", ["gallery"], "ảnh mẫu mọi đồ hoạ: va gfx-gallery --brand <b>"),
    "fx-import": ("fx_assets.py", ["import"], "nhập hiệu ứng dạng file (kẻ line trong suốt, film burn) vào brand: va fx-import <zip|thư-mục> --brand <b>"),
    "fx-list": ("fx_assets.py", ["list"], "danh sách hiệu ứng dạng file của brand [--brand b]"),
    "sfx-split": ("fx_assets.py", ["split"], "cắt file tổng hợp tiếng hiệu ứng thành từng file: va sfx-split <file> --brand <b> [--names …] [--dry]"),
    "render": ("render.py", [], "dựng video [--preview] [--ti-le 4:5|1:1|16:9] [--layer video|broll|overlay|music|sfx]"),
    "studio": ("render.py", ["--studio"], "mở Remotion Studio"),
    "gfx-suggest": ("roles.py", [], "gợi ý đồ hoạ theo vai trò câu: va gfx-suggest <ten> [--muc-do it|vua|nhieu] [--apply]"),
    "style": ("styles.py", [], "phong cách cả video: va style list | va style <ten> chan-that [--nhac] | --bo"),
    "qa": ("qa.py", [], "chấm điểm kỹ thuật 0–100: va qa <ten> [--fix]"),
    "hoc": ("hoc.py", [], "hồ sơ kênh tự học: va hoc <ten> | --xem | --quen <khoa>"),
    "template": ("template.py", [], "template cả video: va template list|save|apply|delete"),
    "highlights": ("highlights.py", [], "video dài → clip ngắn: va highlights <ten> --de-xuat|--chon|--auto|--tao"),
    "autopilot": ("autopilot.py", [], "tự lái: va autopilot <video|ten> [--template id] [--muc-do vua]"),
    "watch": ("autopilot.py", ["--watch"], "thư mục thả video → tự lái: va watch [--brand rbl] [--thu-muc …]"),
    "faces": ("faces.py", [], "quét khuôn mặt (vùng mặt cho editor): va faces <ten>"),
    "editor": ("editor.py", [], "mở editor trên trình duyệt để tự chỉnh rồi render: va editor <ten>"),
    "approve": ("approve.py", [], "ghi nhận người dùng duyệt bản xem thử: va approve <ten> --nguoi <tên>"),
    "export": ("export.py", [], "xuất bộ file có lớp cho CapCut/Premiere/DaVinci"),
    "drive": ("drive.py", [], "Google Drive (02 Video): setup | status | footage | publish | link | library | compare | import"),
    "sheet": ("tracker.py", [], "Google Sheet Hệ thống Dựng video: connect | init-plan | pull-plan | pull | push | show | set | recap | status"),
    "carousel-text": ("carousel.py", ["text"], "in lời thoại để viết carousel"),
    "carousel": ("carousel.py", ["build"], "dựng carousel PNG"),
    "analyze-ref": ("analyze_reference.py", [], "phân tích video mẫu: va analyze-ref <video> --brand <b>"),
    "style-hoc": ("style_hoc.py", [], "học phong cách từ 3–5 video mẫu: va style-hoc phan-tich <id> <video…> --brand <b> | kiem <id> | list"),
    "hook": ("hook.py", [], "biến thể hook: va hook <ten> --de-xuat | --tao 1,3,4 [--giu-cho-cu] [--render]"),
    "so-sanh": ("so_sanh.py", [], "video trước/sau (gốc vs bản dựng) để khoe kết quả: va so-sanh <ten> [--kieu canh|noi]"),
    "bien-lai": ("bien_lai.py", [], "biên lai 1 video: thời gian máy từng bước + token Claude ước tính: va bien-lai <ten>"),
    "make-test": ("make_test_video.py", [], "tạo video test (chỉ Mac)"),
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help") or sys.argv[1] not in COMMANDS:
        if len(sys.argv) >= 2 and sys.argv[1] not in ("-h", "--help", "help"):
            print(f"❌ Không có lệnh '{sys.argv[1]}'.\n")
        print("Lệnh:")
        for k, (_, _, d) in COMMANDS.items():
            print(f"  va {k:<14} {d}")
        sys.exit(0 if len(sys.argv) < 2 else 1)
    cmd = sys.argv[1]
    script, extra, _ = COMMANDS[cmd]
    args = sys.argv[2:]
    sys.argv = [str(SCRIPTS / script), *extra, *args]
    if cmd in NO_TIME_LOG:
        runpy.run_path(str(SCRIPTS / script), run_name="__main__")
        return
    import time
    t0, ok = time.time(), False
    try:
        runpy.run_path(str(SCRIPTS / script), run_name="__main__")
        ok = True
    except SystemExit as e:
        ok = e.code in (0, None)
        raise
    finally:
        _log(cmd, args, t0, time.time() - t0, ok)


# lệnh mở giao diện / chạy mãi / không gắn dự án → không tính vào biên lai (autopilot tự ghi phần của nó)
NO_TIME_LOG = {"doctor", "studio-init", "brand-new", "brand-colors", "status", "studio", "editor", "watch", "autopilot",
               "bien-lai", "fx-list", "gfx-gallery", "template", "style-hoc", "make-test", "drive", "sheet", "loc-source"}


def _log(cmd, args, t0, secs, ok):
    """Lệnh có tên dự án (tham số đầu tiên không phải cờ) → ghi thời gian vào projects/<ten>/work/thoi-gian.jsonl."""
    try:
        from common import find_studio, log_time
        st = find_studio()
        name = next((a for a in args if not a.startswith("-")), None)
        if not st or not name or "/" in name or "\\" in name:
            return
        d = st / "projects" / name
        if d.is_dir():
            log_time(d, cmd, t0, secs, ok)
    except Exception:  # noqa: BLE001
        pass


if __name__ == "__main__":
    main()
