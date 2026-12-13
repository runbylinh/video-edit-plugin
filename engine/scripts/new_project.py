"""Tạo dự án video mới: projects/<ten>/{input,work,output,brief,performance} + project.json (brief). Chỉ SAO CHÉP file gốc.

  va new <ten> <video> --brand rbl [--script file] [--broll thư-mục]
         [--platform tiktok] [--length 60] [--style "năng động, nhiều chữ"] [--goal "theo dõi kênh"]
         [--ten "Đặt KPI bottom up"] [--ct CT-…]

Mỗi dự án có mã việc VD-YYMMDD-NN (tự cấp, không đổi) — dùng làm tên thư mục/file trên Google Drive
(02 Video/01 Source thô/01 Footage theo việc/<VD · tên> và 02 Final/<tháng>/<VD · tên>). --ct gắn mã Content của Agent Content.
"""
import argparse
import json
import re
import shutil
from datetime import date
from pathlib import Path

from common import brand_dir, die, info, projects_dir, studio


def next_video_id():
    """VD-YYMMDD-NN: NN tăng dần trong ngày, tính trên mọi dự án của studio."""
    prefix = f"VD-{date.today():%y%m%d}-"
    used = set()
    for f in projects_dir().glob("*/project.json"):
        try:
            v = json.loads(f.read_text(encoding="utf-8")).get("video_id", "")
        except (json.JSONDecodeError, OSError):
            continue
        m = re.match(r"\d+", v[len(prefix):]) if v.startswith(prefix) else None
        if m:  # bỏ hậu tố của biến thể (VD-…-04-H1 → 04)
            used.add(int(m.group()))
    return f"{prefix}{(max(used) + 1 if used else 1):02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("video", nargs="?")
    ap.add_argument("--brand")
    ap.add_argument("--script")
    ap.add_argument("--broll", help="thư mục B-roll riêng cho video này")
    ap.add_argument("--platform", help="kênh đăng: tiktok / reels / shorts / facebook …")
    ap.add_argument("--length", type=int, help="độ dài mong muốn (giây)")
    ap.add_argument("--style", help="phong cách mong muốn, mô tả tự do")
    ap.add_argument("--goal", help="mục tiêu / CTA")
    ap.add_argument("--ten", help="tên hiển thị (có dấu) — dùng trong tên thư mục Drive")
    ap.add_argument("--ct", help="mã Content của Agent Content, ví dụ CT-0012")
    ap.add_argument("--task", help="mã phiếu sản xuất (TASK-…) bên Agent Content")
    a = ap.parse_args()
    d = projects_dir() / a.name
    for sub in ("input/broll", "work", "output/carousel", "brief", "performance"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    meta_file = d / "project.json"
    meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {"created": str(date.today())}
    if a.brand:
        brand_dir(a.brand)  # báo lỗi nếu brand không tồn tại
        meta["brand"] = a.brand
    meta.setdefault("video_id", next_video_id())
    for k in ("ten", "ct", "task"):
        if getattr(a, k):
            meta[k] = getattr(a, k)
    brief = meta.setdefault("brief", {})
    for k in ("platform", "length", "style", "goal"):
        if getattr(a, k):
            brief[k] = getattr(a, k)
    from styles import load_style
    if a.style and load_style(a.style.strip()):
        meta["style_preset"] = a.style.strip()  # phong cách có sẵn (va style list), ví dụ chan-that
    meta_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    if a.video:
        src = Path(a.video).expanduser()
        if not src.exists():
            die(f"Không thấy video: {src}")
        dst = d / "input" / f"raw{src.suffix.lower()}"
        if dst.exists():
            die(f"{dst.name} đã có trong dự án — không ghi đè. Muốn thay thì tạo dự án mới.")
        shutil.copy2(src, dst)
        info(f"Đã sao chép video → projects/{a.name}/input/{dst.name}")
    if a.script:
        src = Path(a.script).expanduser()
        shutil.copy2(src, d / "input" / f"script{src.suffix.lower()}")
        info("Đã sao chép kịch bản.")
    if a.broll:
        n = 0
        for f in Path(a.broll).expanduser().iterdir():
            if f.is_file() and not f.name.startswith("."):
                shutil.copy2(f, d / "input" / "broll" / f.name)
                n += 1
        info(f"Đã sao chép {n} B-roll.")
    import tracker
    from common import Project
    p = Project(a.name)
    has_raw = any(p.input.glob("raw.*"))
    if tracker.connected():
        f = tracker.viec_fields(p, p.read_script() if (a.script or not tracker.find_row("Viec", meta["video_id"])) else None)
        row = tracker.find_row("Viec", meta["video_id"])
        if not row or row.get("Trạng thái") in ("", "Mới", "Chờ footage"):
            f["Trạng thái"] = "Mới" if has_raw else "Chờ footage"
        tracker.upsert("Viec", meta["video_id"], f)
        tracker.hint_push()
    info(f"Dự án sẵn sàng: projects/{a.name}/  · mã {meta['video_id']}" + (f" · {meta['ct']}" if meta.get("ct") else "")
         + f"  (brand: {meta.get('brand', 'CHƯA CHỌN')})")


if __name__ == "__main__":
    main()
