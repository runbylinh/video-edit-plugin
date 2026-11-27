"""Xem tiến độ 1 dự án (bước nào xong, bước nào cần chạy lại) hoặc kiểm tra máy.

  va status <ten>     bảng tiến độ + gợi ý bước tiếp theo
  va status           liệt kê mọi dự án
  va doctor           kiểm tra công cụ đã cài đủ chưa
"""
import json
import os
import shutil
import sys
from pathlib import Path

from common import IS_MAC, IS_WIN, RUNTIME, Project, find_studio, fmt_time, projects_dir, studio, tool

OK, TODO, OLD = "✅", "⬜", "🔄"


def mtime(path):
    return path.stat().st_mtime if path.exists() else 0


def status(name):
    p = Project(name)
    w, o, i = p.work, p.output, p.input
    raw = next((f for f in i.glob("raw.*")), None)
    brand = Path(p.brand["_dir"]) / "brand.json"
    tl = w / "timeline.json"
    tld = json.loads(tl.read_text(encoding="utf-8")) if tl.exists() else {}
    broll_files = [f for f in (i / "broll").glob("*") if not f.name.startswith(".")] if (i / "broll").exists() else []

    rows = []

    def row(step, done, stale, note, cmd):
        rows.append((OLD if done and stale else OK if done else TODO, step, note, cmd if (not done or stale) else ""))

    script = next((f.name for f in i.glob("script.*")), None)
    row("Đầu vào", bool(raw), False,
        f"{raw.name if raw else 'THIẾU raw.mp4'} · kịch bản: {script or 'không có'} · B-roll: {len(broll_files)} file",
        f"va new {name} <video> --script <file> --broll <thư-mục>")
    row("1a. Chuyển giọng nói → chữ", (w / "transcript.json").exists(),
        raw and mtime(w / "transcript.json") < mtime(raw), "", f"va transcribe {name}")
    cp = w / "cut-plan.json"
    cpd = json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else {}
    row("1b. Đề xuất cắt", cp.exists(), mtime(cp) < mtime(w / "transcript.json"),
        f"{len(cpd.get('cuts', []))} đoạn cắt, {fmt_time(cpd.get('duration', 0))} → {fmt_time(cpd.get('duration_after', 0))}" if cpd else "",
        f"va cut-plan {name}  (rồi cho người dùng duyệt)")
    row("1c. Áp dụng cắt → timeline", bool(tld.get("clips")), mtime(tl) < mtime(cp),
        f"{len(tld.get('clips', []))} đoạn, {fmt_time(tld.get('duration', 0))}" if tld else "", f"va apply-cuts {name}")
    pages = tld.get("captions", {}).get("pages", [])
    row("2. Phụ đề", bool(pages), False, f"{len(pages)} trang" + (" (khoá tay)" if tld.get("captions", {}).get("locked") else ""),
        f"va captions {name}")
    if broll_files:
        cat = w / "broll-catalog.json"
        catd = json.loads(cat.read_text(encoding="utf-8")) if cat.exists() else {"clips": []}
        missing = sum(1 for c in catd["clips"] if not c["description"])
        row("3a. Mô tả B-roll", cat.exists() and not missing, len(catd["clips"]) < len(broll_files),
            f"{len(catd['clips'])}/{len(broll_files)} đã quét, {missing} chưa mô tả" if cat.exists() else "",
            f"va broll-scan {name}  (rồi Claude xem ảnh + viết mô tả)")
        row("3b. Ghép B-roll", "broll" in tld and (w / "broll-map.json").exists(),
            mtime(tl) < mtime(w / "broll-map.json"), f"{len(tld.get('broll', []))} B-roll trong timeline",
            f"va broll-match {name} → rà lại → va broll-apply {name}")
    else:
        rows.append(("➖", "3. B-roll", "không có B-roll trong input/broll/", ""))
    row("4. Motion graphic", bool(tld.get("graphics")), False, f"{len(tld.get('graphics', []))} đồ hoạ",
        f"va gfx-list {name} --words → thêm vào timeline.graphics → va gfx-check {name}")
    newest_src = max(mtime(tl), mtime(brand))
    for label, f in (("5a. Bản xem thử", o / "final-preview.mp4"), ("5b. Bản cuối 1080×1920", o / "final.mp4")):
        row(label, f.exists(), mtime(f) < newest_src, "cũ hơn timeline/brand — cần dựng lại" if f.exists() and mtime(f) < newest_src else "",
            f"va render {name}" + (" --preview" if "thử" in label else "  (HỎI DUYỆT TRƯỚC)"))
    slides = sorted((o / "carousel").glob("slide-*.png")) if (o / "carousel").exists() else []
    row("6. Carousel", bool(slides), mtime(o / "carousel" / "slide-01.png") < max(mtime(w / "carousel.json"), mtime(brand)),
        f"{len(slides)} slide" if slides else "", f"va carousel {name}")

    dr = p.meta.get("drive", {})
    fin, foo = dr.get("final") or {}, dr.get("footage") or {}
    final_mp4 = o / "final.mp4"
    row("7. Bàn giao Drive", fin.get("trang_thai") == "Đã bàn giao",
        bool(fin.get("final_mtime")) and abs(mtime(final_mp4) - fin["final_mtime"]) > 1,
        (fin.get("url") if fin.get("trang_thai") == "Đã bàn giao" else fin.get("trang_thai", ""))
        + (f" · video thô: {foo.get('trang_thai')}" if foo else ""),
        f"va drive publish {name}  (sau khi có final.mp4)" if fin.get("trang_thai") != "Chờ upload"
        else f"va drive link {name} final --url … --kiem …  (sau khi người dùng kéo file lên)")

    brief = p.meta.get("brief", {})
    vid = p.meta.get("video_id")
    print(f"\n  Dự án: {name}" + (f"   ·   {vid}" if vid else "") + (f" · {p.meta['ct']}" if p.meta.get("ct") else "")
          + f"   ·   brand: {p.brand_name}   ·   brief: " + (", ".join(f"{k}={v}" for k, v in brief.items()) or "chưa có") + "\n")
    for icon, step, note, _ in rows:
        print(f"  {icon} {step:<28} {note}")
    nxt = next(((s, c) for icon, s, _, c in rows if icon in (TODO, OLD) and c), None)
    print(f"\n  Bước tiếp theo: {nxt[0]} →  {nxt[1]}" if nxt else "\n  Đã xong toàn bộ.")
    print(f"  {OK} xong   {OLD} cần chạy lại (đầu vào đã đổi)   {TODO} chưa làm\n")


def list_projects():
    pd = projects_dir()
    kits = sorted(x.name for x in (studio() / "brand-kit").glob("*") if (x / "brand.json").exists() and not x.name.startswith("_"))
    print(f"Studio: {studio()}\nBrand: {', '.join(kits) or '(chưa có — tạo bằng skill setup › thương hiệu)'}")
    names = sorted(d.name for d in pd.iterdir() if d.is_dir()) if pd.exists() else []
    print("Các dự án:" if names else "Chưa có dự án nào.")
    for n in names:
        done = (pd / n / "output" / "final.mp4").exists()
        print(f"  {'✅' if done else '…'} {n}")


def doctor():
    import importlib.util
    checks = []
    for name in ("ffmpeg", "ffprobe"):
        try:
            ok = str(RUNTIME) in tool(name)
        except SystemExit:
            ok = False
        checks.append((name, ok, "chạy cài đặt"))
    mods = ["faster_whisper", "rapidfuzz", "docx", "pyvi", "playwright"] + (["mlx_whisper"] if IS_MAC else [])
    for mod in mods:
        checks.append((f"Python: {mod}", importlib.util.find_spec(mod) is not None, "chạy cài đặt"))
    checks.append(("Node.js", shutil.which("node") is not None, "cài Node.js LTS từ nodejs.org"))
    checks.append(("Remotion", (RUNTIME / "remotion" / "node_modules" / "remotion").exists(), "tự cài ở lần dựng đầu tiên"))
    mdir = RUNTIME / "models" / "faster-whisper-large-v3"
    checks.append((f"Model chuyển giọng nói ({mdir})",
                   (mdir / "model.bin").exists() and (mdir / "vocabulary.json").exists(),
                   "tự tải ~3GB ở lần đầu chuyển giọng nói"))
    pw = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright" if IS_WIN else \
        Path.home() / ("Library/Caches/ms-playwright" if IS_MAC else ".cache/ms-playwright")
    checks.append(("Chromium cho carousel", pw.exists() and any(pw.glob("chromium*")), "chạy cài đặt"))
    s = find_studio()
    checks.append((f"Studio: {s or 'chưa mở thư mục studio'}", s is not None, "mở đúng thư mục studio, hoặc tạo: va studio-init"))
    free = shutil.disk_usage(Path.home()).free / 1e9
    checks.append((f"Ổ trống {free:.0f}GB", free > 10, "nên còn > 10GB"))
    for name, ok, fix in checks:
        print(f"  {'✅' if ok else '❌'} {name}" + ("" if ok else f"  → {fix}"))
    sys.exit(0 if all(ok for _, ok, _ in checks) else 1)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    doctor() if arg == "--doctor" else status(arg) if arg else list_projects()
