"""Dựng video bằng Remotion từ timeline.json + brand của dự án.

  va render <ten> --preview          → output/final-preview.mp4 (540×960, nhanh để xem thử)
  va render <ten>                    → output/final.mp4         (1080×1920, 30fps — HỎI DUYỆT TRƯỚC)
  va render <ten> --ti-le 4:5        → output/final-4x5.mp4 (bản phụ cho Feed; 1:1, 16:9 tương tự — nền nhoè, không kéo giãn)
  va render <ten> --layer overlay    → 1 lớp riêng (dùng cho bước export): video | broll | overlay | music | sfx
  va studio <ten>                    → mở Remotion Studio trên trình duyệt để xem/tua từng khung
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from common import Project, die, fmt_time, info, link_or_copy, node_env, npx, remotion_dir

LAYERS = {
    # tên: (đuôi file, tham số Remotion)
    "full": (".mp4", ["--codec", "h264", "--audio-codec", "aac"]),
    "video": (".mp4", ["--codec", "h264", "--audio-codec", "aac"]),
    "broll": (".mov", ["--codec", "prores", "--prores-profile", "4444", "--pixel-format", "yuva444p10le",
                       "--image-format", "png", "--muted"]),
    "overlay": (".mov", ["--codec", "prores", "--prores-profile", "4444", "--pixel-format", "yuva444p10le",
                         "--image-format", "png", "--muted"]),
    "music": (".m4a", ["--codec", "aac"]),
    "sfx": (".m4a", ["--codec", "aac"]),
}


def resolve_broll(tl):
    """Tính lại thời điểm B-roll từ mốc TỪ (word_from/word_to) — đúng cả khi video vừa được cắt lại."""
    words = {w["i"]: w for w in tl["words"]}
    out = []
    for b in tl.get("broll", []):
        a, z = words.get(b["word_from"]), words.get(b["word_to"])
        if not a or not z:
            info(f"⚠️ B-roll câu {b['sentence']} bị bỏ: câu đó đã bị cắt khỏi video.")
            continue
        start = a["start"] + b.get("offset", 0.2)
        end = min(z["end"], start + b.get("max_duration", 3.0), start + (b["end"] - b["start"]))
        if end - start >= 0.5:
            out.append({**b, "start": round(start, 3), "end": round(end, 3)})
    return out


def brand_for_render(brand):
    """Đổi đường dẫn file của brand (tương đối thư mục brand) thành đường dẫn trong public dir: brand/…"""
    b = {k: v for k, v in brand.items() if not k.startswith("_")}
    bdir = Path(brand["_dir"])
    files = []
    for key in ("logo", "music"):
        f = (b.get(key) or {}).get("file")
        if f:
            if (bdir / f).exists():
                b[key] = {**b[key], "file": f"brand/{f}"}
                files.append(f)
            else:
                info(f"⚠️ Brand thiếu file {key}: {f} → tạm tắt {key}.")
                b[key] = None
    f = (b.get("font") or {}).get("file")
    if f:
        if (bdir / f).exists():
            b["font"] = {**b["font"], "file": f"brand/{f}"}
            files.append(f)
        else:
            info(f"⚠️ Brand thiếu file font: {f} → dùng Be Vietnam Pro.")
            b["font"] = {**b["font"], "file": None}
    return b, files


def resolve(p, tl):
    """Timeline (bản 1 hoặc 2) → props để dựng: đổi neo theo từ thành giây, áp theme màu, bỏ phần tử đang ẩn.
    Trả về (timeline đã tính, brand để dựng, danh sách file cần có trong public dir). Không ghi file nào."""
    from timeline_v2 import apply_theme, visible
    tl = dict(tl)
    tl["broll"] = visible(resolve_broll(tl), tl, "broll")
    from graphics import resolve_graphics, resolve_sfx
    tl["graphics"] = resolve_graphics({**tl, "graphics": visible(tl.get("graphics", []), tl, "graphics")})
    brand = apply_theme(p.brand, tl)
    ov = (tl.get("captions") or {}).get("override") or {}
    if ov:  # chỉnh phụ đề riêng video này (editor): kiểu, vị trí, cỡ, viết hoa, màu nhấn, tắt/bật
        cap = {**brand.get("captions", {}), **ov}
        for k in ("highlightColor", "textColor", "highlightTextColor"):
            if cap.get(k) in brand.get("colors", {}):
                cap[k] = brand["colors"][cap[k]]
        brand = {**brand, "captions": cap}
    if isinstance(tl.get("zoom"), dict):  # zoom riêng video (phong cách chan-that tắt zoom theo nhịp)
        brand = {**brand, "zoom": {**(brand.get("zoom") or {}), **tl["zoom"]}}
    from fx_assets import resolve_assets
    tl["graphics"], fx_files, fx_err = resolve_assets(tl["graphics"], brand)
    for g, msg in fx_err:
        info(f"⚠️ Đồ hoạ #{g['id']} {g['type']} bị bỏ: {msg}")
    rbrand, brand_files = brand_for_render(brand)
    tl["sfx_events"], missing = resolve_sfx(tl["graphics"], tl, brand)
    for g, rel in missing:
        info(f"⚠️ Đồ hoạ #{g['id']} {g['type']}: thiếu file tiếng {rel} → bỏ tiếng này (va gfx-check để xem).")
    tl["sfx_events"] += resolve_sounds(p, tl, brand)
    color = {**(brand.get("color_grade") or {}), **(tl.get("color") or {})}
    if color.get("smooth_face") and color.get("smooth") and (p.work / "faces.json").exists():
        tl["faces"] = json.loads((p.work / "faces.json").read_text(encoding="utf-8"))
    aspect = ASPECT_OVERRIDE or (tl.get("editor") or {}).get("aspect")
    if aspect in ASPECTS and aspect != "9:16":
        # xuất tỉ lệ khác: khung mới + video giữ trọn trong khung, nền nhoè (đồ hoạ/phụ đề đặt theo tỉ lệ nên tự co giãn)
        tl["width"], tl["height"] = ASPECTS[aspect]
        tl["fit"] = "blur"
    sources = [s["file"] for s in (tl.get("sources") or {}).values()] or [tl["source"]["file"]]
    if isinstance(tl.get("music"), dict) and tl["music"].get("file"):
        # nhạc nền chọn riêng cho video (editor): đường dẫn kiểu public dir — "brand/music/x.mp3" | "input/music/x.mp3"
        m = tl["music"]
        tl["music"] = {"volume": 0.12, "duck": 0.35, "fadeOut": 1.5, **m}
        sources = sources + [m["file"]]
    need = sources + [b["file"] for b in tl["broll"]] + [f"brand/{f}" for f in brand_files + fx_files] + \
        [e["file"] for e in tl["sfx_events"]] + \
        [im["file"] for g in tl["graphics"] for im in (g.get("props") or {}).get("images", [])]
    return tl, rbrand, list(dict.fromkeys(need))


_DUR = {}
ASPECT_OVERRIDE = None  # va render --ti-le 4:5 → xuất bản phụ, không đụng tỉ lệ trong timeline
ASPECTS = {"9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080), "16:9": (1920, 1080)}


def resolve_sounds(p, tl, brand):
    """Tiếng hiệu ứng đặt riêng (timeline bản 2 > sounds[]), không gắn với đồ hoạ:
    {"id", "file": "brand/music/sfx/pop.mp3" | "input/sfx/x.mp3", "word_from", "offset", "volume", "max": giây tối đa}.
    Neo theo từ như đồ hoạ → cắt lại video vẫn đúng chỗ. Từ neo bị cắt → bỏ tiếng đó."""
    from common import probe
    from timeline_v2 import visible
    words = {w["i"]: w for w in tl.get("words", [])}
    cfg = (tl["sfx"] if "sfx" in tl else brand.get("sfx")) or {}
    bdir = Path(brand["_dir"])
    out = []
    for s in visible(tl.get("sounds") or [], tl, "sounds"):
        w = words.get(s.get("word_from"))
        if w is None and s.get("at") != "start":
            info(f"⚠️ Tiếng #{s.get('id')}: từ neo đã bị cắt — bỏ qua.")
            continue
        start = max(0.0, (w["start"] if w else 0) + s.get("offset", 0))
        top, rest = s["file"].split("/", 1)
        src = (p.input if top == "input" else bdir) / rest
        if not src.exists():
            info(f"⚠️ Tiếng #{s.get('id')}: thiếu file {s['file']} — bỏ qua.")
            continue
        if str(src) not in _DUR:
            try:
                _DUR[str(src)] = probe(src)["duration"]
            except Exception:
                _DUR[str(src)] = 1.0
        dur = min(_DUR[str(src)], float(s.get("max", 6.0)))
        if start >= tl["duration"]:
            continue
        out.append({"id": 100000 + int(s["id"]), "type": "Tiếng", "file": s["file"], "start": round(start, 3),
                    "dur": round(max(dur, 0.1), 3), "volume": s.get("volume", cfg.get("volume", 0.5)),
                    "duck": cfg.get("duck", 0.6)})
    return out


def link_public(p, need, pub, fresh=False):
    """Tạo public dir chỉ chứa các file cần dựng (hard link — không tốn dung lượng, không đụng file gốc)."""
    if fresh and pub.exists():
        shutil.rmtree(pub)
    bdir = Path(p.brand["_dir"])
    for rel in need:
        top, rest = rel.split("/", 1)
        src = (p.input if top == "input" else bdir) / rest
        if not src.exists():
            die(f"Thiếu file {rel}")
        if not (pub / rel).exists():
            link_or_copy(src, pub / rel)


def prepare(p):
    """Tạo work/.public + work/render-props.json để Remotion dựng."""
    tl = p.read_json("work/timeline.json")
    if not tl.get("clips"):
        die("timeline.json chưa có đoạn video nào — chạy bước cắt (va apply-cuts) trước.")
    if not tl.get("captions", {}).get("pages"):
        info("Chưa có phụ đề trong timeline → tự chia phụ đề…")
        subprocess.run([sys.executable, str(Path(__file__).parent / "build_captions.py"), p.name], check=True)
        tl = p.read_json("work/timeline.json")
    rtl, rbrand, need = resolve(p, tl)
    pub = p.work / ".public"
    link_public(p, need, pub, fresh=True)
    props = p.write_json("work/render-props.json", {"timeline": rtl, "brand": rbrand, "layer": "full"})
    return pub, props


def render(p, out, layer="full", preview=False):
    pub, props_file = prepare(p)
    if layer != "full":
        props = p.read_json("work/render-props.json")
        props["layer"] = layer
        props_file = p.write_json(f"work/render-props-{layer}.json", props)
    ext, codec = LAYERS[layer]
    q = ["--scale", "0.5"] if preview else []
    if layer in ("full", "video"):
        q += ["--crf", "28" if preview else "18"]
    t0 = time.time()
    r = subprocess.run([npx(), "remotion", "render", "src/index.ts", "Main", str(out), "--props", str(props_file),
                        "--public-dir", str(pub), *q, *codec, "--log", "error"], cwd=remotion_dir(), env=node_env())
    if r.returncode != 0:
        die("Remotion dựng lỗi (xem thông báo ở trên).")
    return time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--studio", action="store_true")
    ap.add_argument("--layer", choices=list(LAYERS), default="full")
    ap.add_argument("--ti-le", dest="ti_le", choices=list(ASPECTS),
                    help="xuất thêm bản tỉ lệ khác (4:5, 1:1, 16:9) → output/final-4x5.mp4, giữ nguyên bản gốc")
    a = ap.parse_args()
    global ASPECT_OVERRIDE
    ASPECT_OVERRIDE = a.ti_le
    p = Project(a.project)
    if a.studio:
        pub, props = prepare(p)
        info("Mở Remotion Studio (Ctrl+C để tắt)…")
        subprocess.run([npx(), "remotion", "studio", "src/index.ts", "--props", str(props), "--public-dir", str(pub)],
                       cwd=remotion_dir(), env=node_env())
        return
    name = "final-preview" if a.preview else "final"
    if a.layer != "full":
        name = f"layer-{a.layer}"
    if a.ti_le and a.ti_le != "9:16":
        name += "-" + a.ti_le.replace(":", "x")
    out = p.output / f"{name}{LAYERS[a.layer][0]}"
    info(f"Dựng {out.name} bằng Remotion…")
    sec = render(p, out, a.layer, a.preview)
    info(f"Xong trong {sec:.0f}s → {out.relative_to(p.dir)}")
    if a.layer == "full" and not (a.ti_le and a.ti_le != "9:16"):
        import tracker
        meta = p.meta
        tl = p.read_json("work/timeline.json")
        if a.preview:
            meta["ban_xem_thu"] = meta.get("ban_xem_thu", 0) + 1
            p.write_json("project.json", meta)
            tracker.step(p, "Xem thử", f"Bản xem thử {fmt_time(tl['duration'])}: {len(tl.get('broll', []))} B-roll, "
                         f"{len(tl.get('graphics', []))} đồ hoạ — chờ QA + duyệt", phien_ban=f"v{meta['ban_xem_thu']}",
                         trang_thai="Chờ duyệt", dang_lam="QA")
        else:
            v = (meta.get("duyet") or {}).get("ban") or (f"v{meta['ban_xem_thu']}" if meta.get("ban_xem_thu") else "")
            tracker.step(p, "Xuất", f"final.mp4 1080×1920 · {fmt_time(tl['duration'])}", phien_ban=v, dang_lam="Xuất")


if __name__ == "__main__":
    main()
