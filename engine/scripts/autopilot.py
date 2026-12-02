"""Tự lái: video thô → bản xem thử gần hoàn chỉnh, không dừng hỏi giữa chừng. Bản CUỐI vẫn chờ người duyệt.

  va autopilot <video|ten-du-an> [--brand rbl] [--ten "Tên"] [--template <id>] [--muc-do it|vua|nhieu] [--khong-render]
  va watch [--brand rbl] [--thu-muc "<thư mục thả video>"] [--template <id>] [--muc-do vua]

Các bước: tạo dự án → chép lời → cắt vấp/khoảng lặng → phụ đề → áp hồ sơ kênh (gu đã học) → đồ hoạ (template, hoặc gợi ý theo
vai trò câu) → quét mặt → QA tự sửa → lưu bản AI (để học khi người dùng sửa) → bản xem thử 540×960.
Không có: B-roll theo nghĩa, motion do Claude viết riêng — muốn thêm thì mở editor / chạy skill sau.

va watch: thả video vào thư mục (Finder, AirDrop) là tự lái lần lượt (hàng đợi). Mặc định ~/Movies/RBL Video/Thả video vào đây,
xong chuyển video gốc + bản xem thử + báo cáo QA vào …/Đã xong/<tên>/, có thông báo trên máy. Ctrl+C để dừng.
Trạng thái từng bước: projects/<ten>/work/autopilot.json · hàng đợi: <studio>/autopilot-queue.json.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from datetime import date
from pathlib import Path

from common import ENGINE, Project, die, info, log_time, projects_dir, studio

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv"}
DEFAULT_DIR = Path.home() / "Movies" / "RBL Video" / "Thả video vào đây"
VA = [sys.executable, str(ENGINE / "va.py")]


def slug(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()[:40] or "video"


def notify(title, msg):
    if sys.platform == "darwin":
        subprocess.run(["osascript", "-e", f'display notification "{msg}" with title "{title}"'], capture_output=True)


def run_va(args, log):
    r = subprocess.run(VA + args, capture_output=True, text=True)
    log.append((args[0], r.returncode, (r.stdout + r.stderr)[-600:]))
    if r.returncode != 0:
        raise RuntimeError(f"va {' '.join(args)} lỗi:\n{(r.stderr or r.stdout)[-800:]}")
    return r


def autopilot(src, brand=None, ten=None, template=None, muc_do="vua", render=True, status=None, style=None):
    log, st = [], {"buoc": [], "bat_dau": time.strftime("%Y-%m-%d %H:%M:%S")}
    t0 = time.time()

    def step(name):
        st["buoc"].append({"ten": name, "luc": time.strftime("%H:%M:%S")})
        st["dang"] = name
        info(f"▷ {name}")
        if status:
            status(name)

    src_path = Path(src).expanduser()
    if src_path.suffix.lower() in VIDEO_EXT and src_path.exists():
        name = f"{date.today():%y%m%d}-{slug(ten or src_path.stem)}"
        k = 2
        while (projects_dir() / name).exists():
            name = f"{date.today():%y%m%d}-{slug(ten or src_path.stem)}-{k}"
            k += 1
        step("Tạo dự án")
        run_va(["new", name, str(src_path)] + (["--brand", brand] if brand else []) + (["--ten", ten] if ten else ["--ten", src_path.stem])
               + (["--style", style] if style else []), log)
    else:
        name = src
    p = Project(name)
    if style and p.meta.get("style_preset") != style:
        run_va(["style", name, style], log)
    if p.meta.get("style_preset"):
        from styles import load_style
        muc_do = (load_style(p.meta["style_preset"]) or {}).get("muc_do") or "it"
    stf = p.work / "autopilot.json"

    def save_status():
        p.write_json("work/autopilot.json", st)

    try:
        if not p.read_json("work/transcript.json", default={}):
            step("Chép lời")
            save_status()
            run_va(["transcribe", name], log)
        if not p.read_json("work/cut-plan.json", default={}):
            step("Cắt vấp + khoảng lặng")
            run_va(["cut-plan", name], log)
        step("Áp cắt")
        from hoc import apply_profile, load_derived, snapshot_ai
        prof = load_derived(p.brand)
        if prof.get("speed"):
            plan = p.read_json("work/cut-plan.json")
            plan.setdefault("speed", prof["speed"])
            p.write_json("work/cut-plan.json", plan)
        run_va(["apply-cuts", name], log)
        step("Phụ đề")
        run_va(["captions", name], log)
        import timeline_v2 as T
        tl = p.read_json("work/timeline.json")
        T.upgrade(tl)
        step("Áp hồ sơ kênh")
        learned = apply_profile(tl, p.brand)
        if learned.get("captions"):
            from build_captions import build_pages
            build_pages(tl, p.brand)
        T.save(p.work, tl)
        if template:
            step(f"Áp template {template}")
            run_va(["template", "apply", name, template], log)
        else:
            step("Đồ hoạ theo vai trò câu")
            run_va(["gfx-suggest", name, "--muc-do", muc_do, "--apply"], log)
        step("Quét khuôn mặt")
        try:
            import faces
            if not (p.work / "faces.json").exists():
                faces.scan(p)
        except Exception as e:  # noqa: BLE001
            log.append(("faces", 1, str(e)))
        step("QA tự sửa")
        import qa
        score, issues, before, _ = qa.run(p, do_fix=True)
        st["qa"] = {"diem": score, "truoc": before, "con_lai": len(issues)}
        snapshot_ai(p, p.read_json("work/timeline.json"))
        if render:
            step("Bản xem thử")
            save_status()
            run_va(["render", name, "--preview"], log)
            st["xem_thu"] = "output/final-preview.mp4"
        st["xong"] = time.strftime("%Y-%m-%d %H:%M:%S")
        st["dang"] = None
        save_status()
        info(f"✅ Tự lái xong {name}: QA {score}/100 · mở editor để chỉnh: va editor {name}")
        log_time(p.dir, "autopilot", t0, time.time() - t0, True, bao_gom_con=True)
        return name, st
    except Exception as e:  # noqa: BLE001
        st["loi"] = str(e)[-1200:]
        st["log"] = log[-5:]
        save_status()
        log_time(p.dir, "autopilot", t0, time.time() - t0, False, bao_gom_con=True)
        raise


# ---------------- thư mục thả video ----------------
def queue_file():
    return studio() / "autopilot-queue.json"


def load_queue():
    f = queue_file()
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def save_queue(q):
    queue_file().write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")


def watch(folder, brand=None, template=None, muc_do="vua"):
    folder = Path(folder).expanduser()
    done_dir, work_dir = folder.parent / "Đã xong", folder.parent / "Đang làm"
    for d in (folder, done_dir, work_dir):
        d.mkdir(parents=True, exist_ok=True)
    info(f"Đang theo dõi: {folder}\n  Thả video vào đó — xong sẽ có ở {done_dir}. Ctrl+C để dừng.")
    sizes = {}
    while True:
        for f in sorted(folder.iterdir()):
            if f.suffix.lower() not in VIDEO_EXT or f.name.startswith("."):
                continue
            sz = f.stat().st_size
            if sizes.get(f) != sz:  # còn đang chép / AirDrop chưa xong
                sizes[f] = sz
                continue
            sizes.pop(f, None)
            moving = work_dir / f.name
            shutil.move(str(f), moving)
            q = load_queue()
            item = {"file": f.name, "vao": time.strftime("%Y-%m-%d %H:%M:%S"), "trang_thai": "dang", "buoc": ""}
            q.append(item)
            save_queue(q)

            def upd(b, item=item):
                q2 = load_queue()
                for x in q2:
                    if x["file"] == item["file"] and x["vao"] == item["vao"]:
                        x["buoc"] = b
                save_queue(q2)

            try:
                name, st = autopilot(str(moving), brand=brand, template=template, muc_do=muc_do, status=upd)
                out = done_dir / name
                out.mkdir(parents=True, exist_ok=True)
                shutil.move(str(moving), out / f.name)
                p = Project(name)
                for rel in ("output/final-preview.mp4", "work/qa.md"):
                    if (p.dir / rel).exists():
                        shutil.copy2(p.dir / rel, out / Path(rel).name)
                res = {"trang_thai": "xong", "du_an": name, "qa": st.get("qa")}
                notify("RBL tự lái xong", f"{f.name}: QA {st.get('qa', {}).get('diem', '?')}/100 — mở editor để chỉnh")
            except Exception as e:  # noqa: BLE001
                res = {"trang_thai": "loi", "loi": str(e)[-400:]}
                notify("RBL tự lái lỗi", f"{f.name}: {str(e)[:80]}")
            q = load_queue()
            for x in q:
                if x["file"] == item["file"] and x["vao"] == item["vao"]:
                    x.update(res, xong=time.strftime("%Y-%m-%d %H:%M:%S"))
            save_queue(q)
        time.sleep(4)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--watch":
        ap = argparse.ArgumentParser()
        ap.add_argument("--watch", action="store_true")
        ap.add_argument("--brand")
        ap.add_argument("--thu-muc", default=str(DEFAULT_DIR))
        ap.add_argument("--template")
        ap.add_argument("--muc-do", default="vua")
        a = ap.parse_args()
        try:
            watch(a.thu_muc, a.brand, a.template, a.muc_do)
        except KeyboardInterrupt:
            info("Đã dừng theo dõi.")
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("src", help="đường dẫn video thô, hoặc tên dự án đã có")
    ap.add_argument("--brand")
    ap.add_argument("--ten")
    ap.add_argument("--template")
    ap.add_argument("--muc-do", default="vua", choices=["it", "vua", "nhieu"])
    ap.add_argument("--khong-render", action="store_true")
    ap.add_argument("--style", help="phong cách cả video, ví dụ chan-that (va style list)")
    a = ap.parse_args()
    try:
        autopilot(a.src, a.brand, a.ten, a.template, a.muc_do, not a.khong_render, style=a.style)
    except RuntimeError as e:
        die(str(e))


if __name__ == "__main__":
    main()
