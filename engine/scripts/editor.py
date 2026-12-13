"""Editor trên máy: mở bản dựng của một dự án để tự chỉnh (chữ, đồ hoạ, màu, thời điểm) rồi render — không tốn token.

  va editor <ten>                 mở http://localhost:5188 trên trình duyệt
  va editor <ten> --port 5190     đổi cổng
  va editor <ten> --no-open       không tự mở trình duyệt (khi Claude mở bằng ô trình duyệt của app)

Editor đọc/ghi đúng work/timeline.json (tự nâng lên bản 2, bản cũ lưu ở work/timeline.v1.json).
Mỗi lần Lưu: bản cũ vào work/history/. Render: output/edit-<n>.mp4 (không ghi đè bản trước).
Ctrl+C để tắt.
"""
import argparse
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from common import ENGINE, Project, die, info, node_env, npx, remotion_dir, tool
import render as R
from graphics import catalog
import timeline_v2 as T

EDITOR_SRC = ENGINE / "editor"


def build_frontend():
    """Đóng gói giao diện (engine/editor/src + remotion/src) bằng esbuild có sẵn trong Remotion runtime."""
    rdir = remotion_dir()  # chép remotion/src mới nhất sang runtime, cài thư viện nếu thiếu
    dst = rdir / "editor"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(EDITOR_SRC / "src", dst)
    dist = rdir / "editor-dist"
    if dist.exists():
        shutil.rmtree(dist)
    esbuild = rdir / "node_modules" / ".bin" / ("esbuild.cmd" if sys.platform == "win32" else "esbuild")
    if not esbuild.exists():
        die("Thiếu esbuild trong Remotion runtime — chạy lại bước setup của plugin.")
    r = subprocess.run([str(esbuild), "editor/main.tsx", "--bundle", f"--outdir={dist}", "--entry-names=app",
                        "--jsx=automatic", "--format=esm", "--minify", "--public-path=/_app/",
                        "--loader:.woff2=file", "--loader:.woff=file", "--loader:.ttf=file",
                        '--define:process.env.NODE_ENV="production"', "--log-level=error"],
                       cwd=rdir, env=node_env())
    if r.returncode != 0:
        die("Đóng gói giao diện editor lỗi (xem thông báo ở trên).")
    shutil.copy2(EDITOR_SRC / "index.html", dist / "index.html")
    return dist


class Editor:
    def __init__(self, name):
        self.p = Project(name)
        self.lock = threading.Lock()
        self.pub = self.p.work / ".public-editor"
        self.render_job = None
        tl = self.p.read_json("work/timeline.json")
        if not tl or not tl.get("clips"):
            die("Dự án chưa có bản dựng (work/timeline.json) — dựng bằng /video-edit:video-edit trước.")
        if tl.get("version", 1) < 2:
            shutil.copy2(self.p.work / "timeline.json", self.p.work / "timeline.v1.json")
        self.faces = {"status": "chua"}
        self.proxy = {"status": "chua"}
        if T.upgrade(tl):
            T.save(self.p.work, tl)
            info("Đã nâng timeline lên bản 2 (bản cũ: work/timeline.v1.json).")

    # ---- dữ liệu ----
    def timeline(self):
        return self.p.read_json("work/timeline.json")

    def resolved(self, tl):
        rtl, rbrand, need = R.resolve(self.p, tl)
        R.link_public(self.p, need, self.pub)
        self.use_proxy(self.pub)
        return {"timeline": rtl, "brand": rbrand}

    def brand_info(self):
        b = self.p.brand
        return {"name": b.get("name"), "colors": b.get("colors", {}),
                "palettes": {k: {"ten": v.get("ten", k), "colors": v.get("colors", {})} for k, v in (b.get("palettes") or {}).items()}}

    def renders(self):
        out = []
        for f in sorted([*self.p.output.glob("edit-*.mp4"), *self.p.output.glob("bia-*.png")], key=lambda x: x.stat().st_mtime, reverse=True):
            out.append({"file": f"output/{f.name}", "at": time.strftime("%H:%M %d/%m", time.localtime(f.stat().st_mtime)),
                        "mb": round(f.stat().st_size / 1e6, 1)})
        return out

    # ---- cắt bằng chữ ----
    def plan(self, tl=None):
        """cut-plan.json; dự án không có (dựng cũ) → suy ra từ các đoạn giữ trong timeline."""
        f = self.p.work / "cut-plan.json"
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8"))
        tl = tl or self.timeline()
        dur = tl["source"]["duration"]
        cuts, t = [], 0.0
        for k, c in enumerate(sorted(tl["clips"], key=lambda c: c["in"])):
            if c["in"] - t > 0.04:
                cuts.append({"id": len(cuts) + 1, "start": round(t, 3), "end": c["in"], "reason": "(từ bản dựng)", "text": "", "apply": True})
            t = c["out"]
        if dur - t > 0.04:
            cuts.append({"id": len(cuts) + 1, "start": round(t, 3), "end": round(dur, 3), "reason": "(từ bản dựng)", "text": "", "apply": True})
        return {"duration": dur, "cuts": cuts}

    def transcript(self):
        f = self.p.work / "transcript.json"
        if not f.exists():
            return []
        tr = json.loads(f.read_text(encoding="utf-8"))
        return [{"i": w["i"], "w": w["w"], "start": w["start"], "end": w["end"]} for s in tr["segments"] for w in s["words"]]

    def recut(self, tl, cuts):
        import apply_cuts
        from build_captions import build_pages
        ed = tl.get("editor") or {}
        plan = {**self.plan(tl), "cuts": cuts, "speed": ed.get("speed", 1), "speeds": ed.get("speeds", []), "zooms": ed.get("zooms", [])}
        tl = apply_cuts.recompute(self.p, tl, plan)
        build_pages(tl, self.p.brand)
        return tl

    def state(self):
        tl = self.timeline()
        return {"project": self.p.name, "ten": self.p.meta.get("ten") or self.p.name, "timeline": tl,
                "resolved": self.resolved(tl), "catalog": catalog(),
                "brand": self.brand_info(), "history": T.history(self.p.work), "renders": self.renders(),
                "cuts": self.plan(tl)["cuts"], "mau": self.mau(),
                "plan_extra": {k: self.plan(tl).get(k) for k in ("speed", "speeds", "zooms")}, "transcript": self.transcript(),
                "captions_brand": {k: v for k, v in (self.p.brand.get("captions") or {}).items() if k != "keywordStyles"}}

    # ---- kho B-roll / tiếng hiệu ứng ----
    VIDEO = {".mp4", ".mov", ".m4v", ".webm"}
    IMAGE = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
    AUDIO = {".mp3", ".wav", ".m4a", ".aac", ".ogg"}
    DEST = {  # nơi lưu khi tải lên: (gốc, thư mục con, tiền tố trong timeline, loại cho phép)
        "broll-du-an": ("input", "broll", "input/broll", VIDEO | IMAGE),
        "broll-brand": ("brand", "broll", "brand/broll", VIDEO | IMAGE),
        "sfx-brand": ("brand", "music/sfx", "brand/music/sfx", AUDIO),
        "sfx-du-an": ("input", "sfx", "input/sfx", AUDIO),
        "nhac-brand": ("brand", "music", "brand/music", AUDIO),
        "nhac-du-an": ("input", "music", "input/music", AUDIO),
    }
    MUSIC_MIN = 20  # tiếng tải lên dài hơn 20 giây → coi là nhạc nền

    def lib_root(self, top):
        return self.p.input if top == "input" else Path(self.p.brand["_dir"])

    def lib_file(self, rel):
        top, rest = rel.split("/", 1)
        return self.lib_root(top) / rest

    def duration(self, f):
        cache_f = self.p.work / ".kho-cache.json"
        cache = json.loads(cache_f.read_text(encoding="utf-8")) if cache_f.exists() else {}
        key = f"{f}|{f.stat().st_mtime_ns}"
        if key not in cache:
            from common import probe
            try:
                cache[key] = round(probe(f)["duration"], 2)
            except Exception:
                cache[key] = 0
            cache_f.write_text(json.dumps(cache), encoding="utf-8")
        return cache[key]

    def library(self):
        banned = set(((self.p.brand.get("sfx") or {}).get("cam")) or [])
        out = {}
        for key, (top, sub, prefix, exts) in self.DEST.items():
            d = self.lib_root(top) / sub
            items = []
            for f in sorted(d.glob("*")) if d.is_dir() else []:
                ext = f.suffix.lower()
                if not f.is_file() or ext not in exts or f.name.startswith("."):
                    continue
                kind = "video" if ext in self.VIDEO else "image" if ext in self.IMAGE else "audio"
                items.append({"file": f"{prefix}/{f.name}", "name": f.stem, "kind": kind,
                              "dur": self.duration(f) if kind != "image" else 0, "cam": f.name in banned})
            out[key] = items
        return out

    def upload(self, dest, name, data):
        if dest.startswith("am-thanh-"):  # tự xếp: ngắn → tiếng hiệu ứng, dài → nhạc nền
            scope = dest.split("-", 2)[2]
            item = self.upload(f"sfx-{scope}", name, data)
            if item["dur"] > self.MUSIC_MIN:
                src = self.lib_file(item["file"])
                top, sub, prefix, _ = self.DEST[f"nhac-{scope}"]
                d = self.lib_root(top) / sub
                d.mkdir(parents=True, exist_ok=True)
                dst = d / src.name
                src.rename(dst)
                item["file"] = f"{prefix}/{dst.name}"
            return item
        if dest not in self.DEST:
            raise ValueError("Nơi lưu không hợp lệ")
        top, sub, prefix, exts = self.DEST[dest]
        stem, ext = Path(name).stem, Path(name).suffix.lower()
        if ext not in exts:
            raise ValueError(f"Không nhận đuôi {ext or '(trống)'} ở mục này")
        import unicodedata
        slug = unicodedata.normalize("NFD", stem.replace("đ", "d").replace("Đ", "D"))
        slug = re.sub(r"[^a-zA-Z0-9]+", "-", "".join(c for c in slug if unicodedata.category(c) != "Mn")).strip("-").lower() or "file"
        d = self.lib_root(top) / sub
        d.mkdir(parents=True, exist_ok=True)
        f, k = d / f"{slug}{ext}", 2
        while f.exists():
            f, k = d / f"{slug}-{k}{ext}", k + 1
        f.write_bytes(data)
        kind = "video" if ext in self.VIDEO else "image" if ext in self.IMAGE else "audio"
        return {"file": f"{prefix}/{f.name}", "name": f.stem, "kind": kind, "dur": self.duration(f) if kind != "image" else 0, "cam": False}

    # ---- bản xem nhẹ (proxy) cho video nặng: 4K / HEVC / 10-bit / HDR → H.264 1280px, chỉ dùng để XEM trong editor ----
    def need_proxy(self, force=None):
        if force is not None:
            return force
        out = subprocess.run([tool("ffprobe"), "-v", "error", "-select_streams", "v:0",
                              "-show_entries", "stream=codec_name,width,height,pix_fmt,color_transfer", "-of", "json", str(self.p.raw)],
                             capture_output=True, text=True).stdout
        try:
            st = json.loads(out)["streams"][0]
        except Exception:
            return False
        big = max(int(st.get("width", 0)), int(st.get("height", 0))) > 1920
        return big or st.get("codec_name") in ("hevc", "h265", "prores") or "10" in str(st.get("pix_fmt", "")) \
            or st.get("color_transfer") in ("arib-std-b67", "smpte2084")

    def proxy_file(self):
        return self.p.work / "proxy" / (self.p.raw.stem + "-xem.mp4")

    def proxy_start(self, force=None):
        f = self.proxy_file()
        if f.exists():
            self.proxy = {"status": "xong"}
            return
        if not self.need_proxy(force):
            self.proxy = {"status": "khong-can"}
            return
        self.proxy = {"status": "dang", "pct": 0}

        def run():
            from common import tool
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp = f.with_suffix(".tmp.mp4")
            dur = self.timeline()["source"]["duration"] or 1
            pr = subprocess.Popen([tool("ffmpeg"), "-y", "-v", "error", "-progress", "pipe:1", "-i", str(self.p.raw),
                                   "-vf", "scale='if(gt(iw,ih),1280,-2)':'if(gt(iw,ih),-2,1280)',format=yuv420p",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-g", "15",
                                   "-c:a", "aac", "-b:a", "128k", str(tmp)], stdout=subprocess.PIPE, text=True)
            for line in pr.stdout:
                if line.startswith("out_time_ms="):
                    try:
                        self.proxy["pct"] = min(99, int(int(line.split("=")[1]) / 1e6 / dur * 100))
                    except ValueError:
                        pass
            if pr.wait() == 0:
                tmp.rename(f)
                self.proxy = {"status": "xong", "moi": True}
            else:
                self.proxy = {"status": "loi"}

        threading.Thread(target=run, daemon=True).start()

    def use_proxy(self, pub):
        """Trong thư mục xem của editor, thay video gốc bằng bản xem nhẹ (render vẫn dùng bản gốc)."""
        f = self.proxy_file()
        if self.proxy.get("status") != "xong" or not f.exists():
            return
        dst = pub / "input" / self.p.raw.name
        if dst.exists() and dst.stat().st_size == f.stat().st_size:
            return
        if dst.exists():
            dst.unlink()
        dst.parent.mkdir(parents=True, exist_ok=True)
        os.link(f, dst)

    # ---- bàn giao: duyệt → xuất bản cuối 1080×1920 → gom bộ bàn giao (nếu đã nối Drive) ----
    def handover(self, nguoi, gop_y=""):
        if self.render_job and self.render_job.get("status") == "dang":
            return {"error": "Đang xuất một bản khác, đợi xong đã."}
        job = {"status": "dang", "kind": "ban-giao", "file": "output/final.mp4", "log": "", "buoc": "Ghi nhận duyệt", "started": time.time()}
        self.render_job = job
        va = [sys.executable, str(ENGINE / "va.py")]
        from common import studio_config

        def step(name, cmd):
            job["buoc"] = name
            r = subprocess.run(va + cmd, capture_output=True, text=True, env=node_env())
            job["log"] = (job["log"] + f"\n▶ {name}\n" + (r.stdout or "")[-1500:] + (r.stderr or "")[-800:])[-5000:]
            if r.returncode != 0:
                raise RuntimeError(f"{name} lỗi")

        def run():
            try:
                renders = [x for x in self.renders() if x["file"].endswith(".mp4") and "xem-thu" not in x["file"]]
                ban = renders[0]["file"].split("/")[-1].removesuffix(".mp4") if renders else ""
                step("Ghi nhận duyệt", ["approve", self.p.name, "--nguoi", nguoi] + (["--ban", ban] if ban else []) + (["--gop-y", gop_y] if gop_y else []))
                step("Xuất bản cuối 1080×1920", ["render", self.p.name])
                try:  # học gu từ phần người dùng đã sửa (hồ sơ kênh)
                    step("Học gu từ chỉnh tay", ["hoc", self.p.name])
                except RuntimeError:
                    job["log"] += "\n(bỏ qua bước học: chưa có bản AI để so)"
                cfg = studio_config() or {}
                if cfg.get("drive"):
                    step("Gom bộ bàn giao cho Drive", ["drive", "publish", self.p.name])
                    job["drive"] = True
                job["status"] = "xong"
            except Exception as e:  # noqa: BLE001
                job["status"] = "loi"
                job["log"] += f"\n{e}"
            job["sec"] = round(time.time() - job["started"])

        threading.Thread(target=run, daemon=True).start()
        return job

    # ---- vùng mặt: quét nền khi mở editor (một lần, lưu work/faces.json) ----
    def faces_start(self):
        f = self.p.work / "faces.json"
        if f.exists():
            self.faces = {"status": "xong", **json.loads(f.read_text(encoding="utf-8"))}
            return

        def run():
            self.faces = {"status": "dang"}
            try:
                import faces
                self.faces = {"status": "xong", **faces.scan(self.p)}
            except Exception as e:  # noqa: BLE001
                self.faces = {"status": "loi", "error": str(e)}

        threading.Thread(target=run, daemon=True).start()

    # ---- mẫu dùng lại (lưu trong brand → mọi video của brand dùng được) ----
    def mau_file(self):
        return Path(self.p.brand["_dir"]) / "editor-mau.json"

    def mau(self):
        f = self.mau_file()
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []

    def mau_save(self, item):
        lst = self.mau()
        item = {**item, "id": max([m["id"] for m in lst] or [0]) + 1, "at": time.strftime("%Y-%m-%d")}
        lst.append(item)
        self.mau_file().write_text(json.dumps(lst, ensure_ascii=False, indent=1), encoding="utf-8")
        return lst

    def mau_delete(self, mid):
        lst = [m for m in self.mau() if m["id"] != mid]
        self.mau_file().write_text(json.dumps(lst, ensure_ascii=False, indent=1), encoding="utf-8")
        return lst

    # ---- ảnh bìa: chụp 1 khung đúng như bản xuất (đủ chữ, đồ hoạ) ----
    def cover(self, tl, frame):
        rtl, rbrand, need = R.resolve(self.p, tl)
        pub = self.p.work / ".public-still"
        R.link_public(self.p, need, pub)
        props = self.p.write_json("work/render-props-still.json", {"timeline": rtl, "brand": rbrand, "layer": "full"})
        n = 1 + max([int(m.group(1)) for f in self.p.output.glob("bia-*.png") if (m := re.match(r"bia-(\d+)", f.stem))] or [0])
        out = self.p.output / f"bia-{n}.png"
        r = subprocess.run([npx(), "remotion", "still", "src/index.ts", "Main", str(out), "--props", str(props),
                            "--public-dir", str(pub), f"--frame={int(frame)}", "--log=error"],
                           cwd=remotion_dir(), env=node_env(), capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError((r.stderr or r.stdout)[-600:])
        return f"output/{out.name}"

    # ---- render ----
    def start_render(self, tl, preview):
        if self.render_job and self.render_job["status"] == "dang":
            return {"error": "Đang render một bản khác, đợi xong đã."}
        n = 1 + max([int(m.group(1)) for f in self.p.output.glob("edit-*.mp4") if (m := re.match(r"edit-(\d+)", f.stem))] or [0])
        asp = (tl.get("editor") or {}).get("aspect") or "9:16"
        out = self.p.output / f"edit-{n}{'' if asp == '9:16' else '-' + asp.replace(':', 'x')}{'-xem-thu' if preview else ''}.mp4"
        job = {"status": "dang", "file": f"output/{out.name}", "log": "", "started": time.time(), "rev": tl.get("rev")}
        self.render_job = job

        def run():
            try:
                rtl, rbrand, need = R.resolve(self.p, tl)
                pub = self.p.work / ".public-render"
                R.link_public(self.p, need, pub, fresh=True)
                props = self.p.write_json("work/render-props-editor.json", {"timeline": rtl, "brand": rbrand, "layer": "full"})
                q = ["--scale", "0.5", "--crf", "28"] if preview else ["--crf", "18"]
                pr = subprocess.Popen([npx(), "remotion", "render", "src/index.ts", "Main", str(out), "--props", str(props),
                                       "--public-dir", str(pub), *q, *R.LAYERS["full"][1]],
                                      cwd=remotion_dir(), env=node_env(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                for line in pr.stdout:
                    job["log"] = (job["log"] + line)[-4000:]
                job["status"] = "xong" if pr.wait() == 0 else "loi"
                if job["status"] == "xong":
                    t = self.timeline()
                    t.setdefault("editor", {}).setdefault("renders", []).append(
                        {"file": job["file"], "rev": tl.get("rev"), "at": time.strftime("%Y-%m-%dT%H:%M")})
                    self.p.write_json("work/timeline.json", t)
            except SystemExit as e:
                job.update(status="loi", log=job["log"] + f"\n{e}")
            except Exception as e:  # noqa: BLE001
                job.update(status="loi", log=job["log"] + f"\n{e}")
            job["sec"] = round(time.time() - job["started"])

        threading.Thread(target=run, daemon=True).start()
        return job


def make_handler(ed, dist):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send_json(self, obj, code=200):
            b = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def body(self):
            n = int(self.headers.get("Content-Length") or 0)
            return json.loads(self.rfile.read(n) or b"{}")

        def send_file(self, f):
            if not f.is_file():
                self.send_error(404)
                return
            size = f.stat().st_size
            ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
            rng = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
            start, end = 0, size - 1
            if rng:
                if rng.group(1):
                    start = int(rng.group(1))
                    end = int(rng.group(2)) if rng.group(2) else size - 1
                else:
                    start = max(0, size - int(rng.group(2)))
                end = min(end, size - 1)
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            else:
                self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(end - start + 1))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            with open(f, "rb") as fh:
                fh.seek(start)
                left = end - start + 1
                try:
                    while left > 0:
                        chunk = fh.read(min(1 << 20, left))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        left -= len(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    pass

        def safe(self, root, rel):
            f = (root / rel).resolve()
            return f if str(f).startswith(str(root.resolve())) else root / "__khong_co__"

        def do_GET(self):
            path = unquote(urlparse(self.path).path)
            try:
                if path in ("/", "/index.html"):
                    return self.send_file(dist / "index.html")
                if path.startswith("/_app/"):
                    return self.send_file(self.safe(dist, path[6:]))
                if path == "/api/state":
                    with ed.lock:
                        return self.send_json(ed.state())
                if path == "/api/render":
                    return self.send_json({"job": ed.render_job, "renders": ed.renders()})
                if path == "/api/proxy":
                    return self.send_json(ed.proxy)
                if path == "/api/faces":
                    return self.send_json(ed.faces)
                if path == "/api/kho":
                    return self.send_json(ed.library())
                if path.startswith("/kho/"):
                    rel = path[5:]
                    top = rel.split("/", 1)[0]
                    return self.send_file(self.safe(ed.lib_root(top), rel.split("/", 1)[1]) if top in ("input", "brand") else Path("/__khong_co__"))
                if path.startswith("/api/history/"):
                    return self.send_json(json.loads(self.safe(ed.p.work / "history", path[13:]).read_text(encoding="utf-8")))
                if path.startswith("/output/"):
                    return self.send_file(self.safe(ed.p.output, path[8:]))
                return self.send_file(self.safe(ed.pub, path.lstrip("/")))
            except SystemExit as e:
                self.send_json({"error": str(e)}, 500)

        def do_POST(self):
            u = urlparse(self.path)
            path = u.path
            if path == "/api/upload":
                from urllib.parse import parse_qs
                qs = parse_qs(u.query)
                n = int(self.headers.get("Content-Length") or 0)
                if n > 2_000_000_000:
                    return self.send_json({"error": "File quá lớn (tối đa 2 GB)"}, 413)
                try:
                    item = ed.upload(qs.get("dich", [""])[0], qs.get("ten", ["file"])[0], self.rfile.read(n))
                    return self.send_json(item)
                except Exception as e:  # noqa: BLE001
                    return self.send_json({"error": str(e)}, 400)
            try:
                data = self.body()
                if path == "/api/resolve":
                    with ed.lock:
                        return self.send_json(ed.resolved(data["timeline"]))
                if path == "/api/recut":
                    with ed.lock:
                        tl = ed.recut(data["timeline"], data["cuts"])
                        return self.send_json({"timeline": tl, "resolved": ed.resolved(tl)})
                if path == "/api/goi-y":  # đồ hoạ theo vai trò câu, trả timeline mới (chưa lưu, hoàn tác được)
                    import roles
                    tl = data["timeline"]
                    from styles import load_style
                    style = load_style(tl.get("style_preset") or ed.p.meta.get("style_preset"))
                    picked = roles.apply(ed.p, tl, data.get("muc_do") or ("it" if style else "vua"), style)
                    return self.send_json({"timeline": tl, "n": len(picked)})
                if path == "/api/qa":
                    import qa
                    tl = data["timeline"]
                    score, issues, rtl = qa.check(ed.p, tl)
                    out = {"score": score, "issues": issues}
                    if data.get("fix") and any(i.get("fix") for i in issues):
                        out["done"] = qa.fix(ed.p, tl, issues, rtl)
                        out["before"] = score
                        out["score"], out["issues"], _ = qa.check(ed.p, tl)
                        out["timeline"] = tl
                    return self.send_json(out)
                if path == "/api/template":
                    import template as TP
                    act = data.get("act")
                    if act == "list":
                        res = []
                        for f in sorted(TP.tdir(ed.p.brand).glob("*.json")):
                            t = json.loads(f.read_text(encoding="utf-8"))
                            res.append({"id": t["id"], "ten": t["ten"], "nhom": t.get("nhom", ""), "aspect": t.get("aspect"), "n": len(t["graphics"]), "base": round(t["base_dur"])})
                        return self.send_json(res)
                    if act == "save":
                        t = TP.save(ed.p, data["id"], data["ten"], data.get("nhom", ""), data.get("mo_ta", ""))
                        return self.send_json({"ok": True, "n": len(t["graphics"])})
                    if act == "apply":
                        with ed.lock:
                            tpl, n, nf, rev = TP.apply(ed.p, data["id"])
                            tl = ed.timeline()
                            return self.send_json({"timeline": tl, "n": n, "slots": nf, "rev": rev})
                if path == "/api/ban-giao":
                    if not str(data.get("nguoi", "")).strip():
                        return self.send_json({"error": "Cần tên người duyệt"}, 400)
                    return self.send_json(ed.handover(data["nguoi"].strip(), data.get("gop_y", "")))
                if path == "/api/mau":
                    if data.get("xoa"):
                        return self.send_json(ed.mau_delete(int(data["xoa"])))
                    return self.send_json(ed.mau_save(data["item"]))
                if path == "/api/cover":
                    return self.send_json({"file": ed.cover(data["timeline"], data["frame"]), "renders": ed.renders()})
                if path == "/api/captions":
                    from build_captions import build_pages
                    tl = data["timeline"]
                    tl.setdefault("captions", {})["locked"] = False
                    build_pages(tl, ed.p.brand)
                    return self.send_json({"timeline": tl})
                if path == "/api/save":
                    with ed.lock:
                        if data.get("cuts") is not None:
                            plan_f = ed.p.work / "cut-plan.json"
                            if plan_f.exists():
                                (ed.p.work / "history").mkdir(exist_ok=True)
                                shutil.copy2(plan_f, ed.p.work / "history" / f"cut-plan-{data.get('base_rev', 0):05d}.json")
                            e2 = data["timeline"].get("editor") or {}
                            ed.p.write_json("work/cut-plan.json", {**ed.plan(data["timeline"]), "cuts": data["cuts"], "speed": e2.get("speed", 1),
                                                                   "speeds": e2.get("speeds", []), "zooms": e2.get("zooms", [])})
                        try:
                            rev = T.save(ed.p.work, data["timeline"], data.get("base_rev"))
                        except T.RevConflict as e:
                            return self.send_json({"error": str(e), "conflict": True}, 409)
                        return self.send_json({"rev": rev, "history": T.history(ed.p.work)})
                if path == "/api/render":
                    return self.send_json(ed.start_render(ed.timeline(), bool(data.get("preview"))))
                self.send_error(404)
            except SystemExit as e:
                self.send_json({"error": str(e)}, 500)
            except Exception as e:  # noqa: BLE001
                self.send_json({"error": f"{type(e).__name__}: {e}"}, 500)

    return H


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--port", type=int, default=5188)
    ap.add_argument("--no-open", action="store_true")
    ap.add_argument("--proxy", action="store_true", help="luôn tạo bản xem nhẹ (mặc định tự quyết theo video)")
    a = ap.parse_args()
    ed = Editor(a.project)
    info("Đóng gói giao diện editor…")
    dist = build_frontend()
    ed.resolved(ed.timeline())
    ed.faces_start()
    ed.proxy_start(True if a.proxy else None)
    srv = None
    for port in range(a.port, a.port + 10):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(ed, dist))
            break
        except OSError:
            continue
    if not srv:
        die(f"Không mở được cổng {a.port}–{a.port + 9}.")
    url = f"http://localhost:{srv.server_address[1]}"
    info(f"Editor: {url}   (dự án {ed.p.name} — Ctrl+C để tắt)")
    if not a.no_open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        info("Đã tắt editor.")


if __name__ == "__main__":
    main()
