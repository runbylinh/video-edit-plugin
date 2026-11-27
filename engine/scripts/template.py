"""Template CẢ VIDEO (bộ khung dựng sẵn) — lưu một dự án thành template, áp lên video mới và tự bám lời thoại.

  va template list [--brand rbl]
  va template save <ten-du-an> --id <id> --ten "Tên mẫu" [--nhom "Chia sẻ"] [--mo-ta "…"]
  va template apply <ten-du-an> <id> [--giu-cu]
  va template delete <id> [--brand rbl]

Template lưu ở brand-kit/<brand>/templates/<id>.json, gồm: đồ hoạ (loại, thông số, thời điểm tương đối), kiểu phụ đề,
màu (theme + chỉnh màu), nhạc, âm lượng, tỉ lệ khung, tốc độ. KHÔNG lưu B-roll / tiếng riêng của dự án.

Áp lên video khác độ dài — co giãn thời gian: 3 giây đầu giữ nguyên, 4 giây cuối neo vào cuối video, phần giữa giãn theo tỉ lệ;
rồi mỗi đồ hoạ bám vào đầu câu gần nhất (neo theo từ → cắt lại vẫn đúng). Đồ hoạ cũ do template trước thêm thì thay hết,
phần người dùng tự thêm giữ nguyên (--giu-cu giữ cả đồ hoạ AI cũ).
Chữ giữ chỗ: ghi work/template-fit.md — từng ô chữ + câu đang nói lúc đó — để Claude viết lại đúng theo lời (skill video-edit).
Đồ hoạ số liệu tự lấy số trong câu nếu có.
"""
import argparse
import json
import re
import time
from pathlib import Path

from common import Project, die, fmt_time, info, load_brand

HEAD, TAIL = 3.0, 4.0
TEXT_PROPS = ["text", "title", "headline", "quote", "sub", "subline", "label", "name", "big", "items", "left", "right", "leftTitle", "rightTitle", "button"]


def tdir(brand):
    d = Path(brand["_dir"]) / "templates"
    d.mkdir(exist_ok=True)
    return d


def stretch(t, base, dur):
    if base <= HEAD + TAIL or dur <= HEAD + TAIL:
        return t * dur / base
    if t <= HEAD:
        return t
    if t >= base - TAIL:
        return dur - (base - t)
    return HEAD + (t - HEAD) * (dur - HEAD - TAIL) / (base - HEAD - TAIL)


def save(p, tid, ten, nhom="", mo_ta=""):
    import render as R
    tl = p.read_json("work/timeline.json")
    rtl, _, _ = R.resolve(p, tl)
    raw = {g["id"]: g for g in tl.get("graphics", [])}
    gfx = []
    for g in rtl.get("graphics", []):
        r = raw.get(g["id"], {})
        props = json.loads(json.dumps(r.get("props", g["props"])))
        slots = [k for k in TEXT_PROPS if k in props]
        gfx.append({"type": g["type"], "t": round(g["start"], 3), "d": round(g["end"] - g["start"], 3), "props": props, "slots": slots,
                    "track": r.get("track"), "hideCaptions": r.get("hideCaptions"), "sfx": r.get("sfx", "__brand__"), "role": r.get("auto_role")})
    ed = tl.get("editor") or {}
    caps = {"override": (tl.get("captions") or {}).get("override")} if (tl.get("captions") or {}).get("override") else {}
    tpl = {"id": tid, "ten": ten, "nhom": nhom, "mo_ta": mo_ta, "tu_du_an": p.name, "base_dur": rtl["duration"], "tao": time.strftime("%Y-%m-%d"),
           "aspect": ed.get("aspect", "9:16"), "speed": ed.get("speed", 1), "theme": tl.get("theme"), "color": tl.get("color"),
           "audio": tl.get("audio"), "music": tl.get("music", "__brand__"), "captions": caps, "graphics": gfx}
    f = tdir(p.brand) / f"{tid}.json"
    f.write_text(json.dumps(tpl, ensure_ascii=False, indent=1), encoding="utf-8")
    try:  # ảnh bìa để xem trong thư viện: khung giữa video
        import subprocess
        from common import tool
        subprocess.run([tool("ffmpeg"), "-v", "error", "-y", "-ss", str(rtl["duration"] / 2), "-i", str(next(p.output.glob("edit-*.mp4"), p.output / "final.mp4")),
                        "-frames:v", "1", "-vf", "scale=360:-2", str(f.with_suffix(".jpg"))], timeout=60, capture_output=True)
    except Exception:  # noqa: BLE001
        pass
    return tpl


def apply(p, tid, keep_old=False):
    import timeline_v2 as T
    from roles import NUM_RE, sentences
    tpl = json.loads((tdir(p.brand) / f"{tid}.json").read_text(encoding="utf-8"))
    tl = p.read_json("work/timeline.json")
    T.upgrade(tl)
    dur = tl["duration"]
    sents = sentences(tl)
    starts = [(s["start"], s) for s in sents]
    keep = [g for g in tl.get("graphics", []) if g.get("by") == "tay" or g.get("edited") or g.get("locked") or (keep_old and not g.get("tpl"))]
    nid = max([g.get("id", 0) for g in keep] or [0]) + 1
    fits = []
    new = []
    for k, g in enumerate(tpl["graphics"]):
        t = stretch(g["t"], tpl["base_dur"], dur)
        s = min(starts, key=lambda x: abs(x[0] - t))[1] if starts else None
        if s and abs(s["start"] - t) <= 1.5:
            t = s["start"]
        word = next((w for w in tl["words"] if w["start"] >= t - 0.05), tl["words"][-1])
        d = g["d"] * (1 if g["t"] < HEAD or g["t"] >= tpl["base_dur"] - TAIL else max(0.6, min(1.6, (dur - HEAD - TAIL) / max(1, tpl["base_dur"] - HEAD - TAIL))))
        props = json.loads(json.dumps(g["props"]))
        near = " ".join(x["text"] for x in sents if x["end"] > t - 1 and x["start"] < t + d + 1)[:240]
        if g["type"] in ("BigStat", "CounterNumber"):  # số liệu: lấy số trong câu đang nói
            m = next((m for m in NUM_RE.finditer(near) if re.search(r"\d", m.group(1))), None)
            if m and g["type"] == "BigStat":
                props["text"] = f"{m.group(1)} {(m.group(2) or '').strip()}".strip()
            elif m and g["type"] == "CounterNumber":
                try:
                    props["to"] = float(m.group(1).replace(".", "").replace(",", "."))
                except ValueError:
                    pass
        it = {"id": nid + k, "type": g["type"], "word_from": word["i"], "offset": round(t - word["start"], 3), "duration": round(d, 3),
              "props": props, "track": g.get("track") or ("chu" if g["slots"] else "graphic"), "by": "ai", "edited": False, "locked": False,
              "tpl": tid, "mo_ta": f"template {tpl['ten']}"}
        if g.get("hideCaptions") is not None:
            it["hideCaptions"] = g["hideCaptions"]
        if g.get("sfx") != "__brand__":
            it["sfx"] = g.get("sfx")
        new.append(it)
        if g["slots"]:
            fits.append({"id": it["id"], "type": g["type"], "t": round(t, 2), "slots": {k2: props.get(k2) for k2 in g["slots"]}, "cau": near})
    tl["graphics"] = keep + new
    if tpl.get("captions", {}).get("override"):
        tl.setdefault("captions", {})["override"] = tpl["captions"]["override"]
    for k in ("theme", "color", "audio"):
        if tpl.get(k):
            tl[k] = tpl[k]
    if tpl.get("music") != "__brand__":
        tl["music"] = tpl["music"]
    tl.setdefault("editor", {})["aspect"] = tpl.get("aspect", "9:16")
    tl["editor"]["template"] = tid
    rev = T.save(p.work, tl)
    from hoc import snapshot_ai
    snapshot_ai(p, tl)
    lines = [f"# Bám lời template “{tpl['ten']}” — {p.name}", "",
             "Claude: viết lại từng ô chữ cho ĐÚNG lời đang nói ở câu bên cạnh (giữ độ dài, xuống dòng, viết thường như câu).",
             "Sửa trong work/timeline.json > graphics[id].props (đặt by: \"ai\", không đụng phần edited/locked), lưu bằng timeline_v2.save.",
             "Chỗ lời nói không nhắc tới (giá, SĐT…) → ghi vào editor.banner để người dùng tự điền.", ""]
    for f in fits:
        lines.append(f"## #{f['id']} {f['type']} · {fmt_time(f['t'])}")
        lines.append(f"- Câu đang nói: “{f['cau']}”")
        for k2, v in f["slots"].items():
            lines.append(f"- `{k2}` hiện tại: {json.dumps(v, ensure_ascii=False)}")
        lines.append("")
    (p.work / "template-fit.md").write_text("\n".join(lines), encoding="utf-8")
    p.write_json("work/template-fit.json", fits)
    return tpl, len(new), len(fits), rev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "save", "apply", "delete"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--id")
    ap.add_argument("--ten")
    ap.add_argument("--nhom", default="")
    ap.add_argument("--mo-ta", default="")
    ap.add_argument("--brand")
    ap.add_argument("--giu-cu", action="store_true")
    a = ap.parse_args()
    if a.cmd in ("list", "delete"):
        brand = load_brand(a.brand or "rbl")
        if a.cmd == "delete":
            for ext in (".json", ".jpg"):
                f = tdir(brand) / f"{a.args[0]}{ext}"
                if f.exists():
                    f.unlink()
            info(f"Đã xoá template {a.args[0]}")
            return
        for f in sorted(tdir(brand).glob("*.json")):
            t = json.loads(f.read_text(encoding="utf-8"))
            print(f"  {t['id']:<24} {t['ten']:<32} {t.get('nhom', ''):<12} {t.get('aspect')} · {len(t['graphics'])} đồ hoạ · gốc {t['base_dur']:.0f}s")
        return
    if not a.args:
        die(__doc__)
    p = Project(a.args[0])
    if a.cmd == "save":
        if not a.id or not a.ten:
            die("Cần --id và --ten")
        t = save(p, a.id, a.ten, a.nhom, a.mo_ta)
        info(f"Đã lưu template {t['id']} ({len(t['graphics'])} đồ hoạ) → brand-kit/{p.brand_name}/templates/")
    else:
        if len(a.args) < 2:
            die("va template apply <ten-du-an> <id>")
        tpl, n, nf, rev = apply(p, a.args[1], a.giu_cu)
        info(f"Đã áp template “{tpl['ten']}”: {n} đồ hoạ (rev {rev}). {nf} ô chữ cần viết lại theo lời → work/template-fit.md")


if __name__ == "__main__":
    main()
