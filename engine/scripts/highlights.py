"""Video dài (livestream, podcast, buổi học 30–90 phút) → nhiều clip ngắn tự đứng được.

  va highlights <ten> --de-xuat [--n 6] [--min 30] [--max 90]   chấm các đoạn → work/highlights-de-xuat.md (+ .json)
  va highlights <ten> --chon 1,4,5                               chọn theo số thứ tự trong bản đề xuất → work/highlights.json
  va highlights <ten> --auto [--n 6]                             tự chọn n đoạn điểm cao nhất, không chồng nhau
  va highlights <ten> --tao                                      tạo dự án con <ten>-c01… từ work/highlights.json

<ten> là dự án chứa video dài (va new <ten> <video> --brand …). Chưa có transcript thì tự chép lời.
Claude có thể tự viết work/highlights.json: [{"start": giây, "end": giây, "ten": "tiêu đề", "hook": "câu mở đầu"}].

Điểm mỗi đoạn (0–100): hook 3 giây đầu (câu hỏi, con số, từ mạnh, câu ngắn gọn) · trọn ý (không mở đầu bằng
"như tôi vừa nói / cái đó / còn nữa…", kết thúc bằng dấu câu, không cụt) · nhịp nói (2–4 chữ/giây) · có số liệu / ví dụ.
Dự án con: video đã cắt đúng đoạn (dựng lại khung hình chuẩn), transcript dời mốc về 0 (không chép lời lại),
đã đề xuất cắt vấp + chia phụ đề; video ngang → tự đặt khung bám mặt (giữa mặt người nói) khi ra khổ dọc.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from common import ENGINE, Project, die, fmt_time, info, probe, projects_dir, tool

BACKREF = re.compile(r"^(như (tôi|mình|em|anh|chị) (vừa|đã) (nói|nhắc)|như đã nói|như vừa nói|ở trên|lúc nãy|vừa rồi|cái đó|điều đó|cái này thì|còn nữa|tiếp theo là|thứ (hai|ba|tư)|và|nhưng|thì|vậy thì|nên là)\b", re.I)
HOOKY = re.compile(r"(\?|\b(bạn có biết|tại sao|vì sao|làm sao|bí mật|sai lầm|đừng|quan trọng nhất|duy nhất|thật ra|sự thật|không ai|hầu hết|chỉ cần|cách)\b|\d)", re.I)
END_OK = re.compile(r"[.!?…]$")


def load_words(p):
    tr = p.read_json("work/transcript.json")
    if not tr:
        info("Chưa có transcript → chép lời cả video (lâu: ~1,8× thời lượng)…")
        subprocess.run([sys.executable, str(ENGINE / "va.py"), "transcribe", p.name], check=True)
        tr = p.read_json("work/transcript.json")
    return tr, [w for s in tr["segments"] for w in s["words"]]


def sentence_list(words, dur):
    from timeline_v2 import make_scenes
    pseudo = {"words": words, "duration": dur}
    out = []
    by = {w["i"]: w for w in words}
    for s in make_scenes(pseudo, max_len=12.0, min_len=1.0):
        a, z = by[s["word_from"]], by[s["word_to"]]
        ws = [w for w in words if a["i"] <= w["i"] <= z["i"]]
        out.append({"start": a["start"], "end": z["end"], "text": " ".join(w["w"] for w in ws), "n": len(ws)})
    return out


def score(win):
    first = win[0]["text"].strip()
    head = " ".join(s["text"] for s in win if s["start"] - win[0]["start"] < 3.5)
    dur = win[-1]["end"] - win[0]["start"]
    words = sum(s["n"] for s in win)
    pts, why = 50, []
    if HOOKY.search(head):
        pts += 15
        why.append("mở đầu có móc")
    if 4 <= len(first.split()) <= 18:
        pts += 5
    if BACKREF.search(first):
        pts -= 25
        why.append("mở đầu nhắc câu trước")
    if END_OK.search(win[-1]["text"].strip()):
        pts += 10
        why.append("kết trọn câu")
    else:
        pts -= 8
    rate = words / max(1, dur)
    if 2.0 <= rate <= 4.2:
        pts += 8
    elif rate < 1.4:
        pts -= 12
        why.append("nói chậm / nhiều khoảng lặng")
    nums = len(re.findall(r"\d", " ".join(s["text"] for s in win)))
    if nums:
        pts += min(10, 3 + nums)
        why.append("có số liệu")
    gaps = [b["start"] - a["end"] for a, b in zip(win, win[1:])]
    if gaps and max(gaps) > 4:
        pts -= 10
        why.append("có đoạn ngắt dài")
    return max(0, min(100, pts)), why


def propose(p, n=6, lo=30, hi=90):
    tr, words = load_words(p)
    sents = sentence_list(words, tr["duration"])
    cands = []
    for i in range(len(sents)):
        for j in range(i, len(sents)):
            d = sents[j]["end"] - sents[i]["start"]
            if d > hi:
                break
            if d >= lo:
                sc, why = score(sents[i:j + 1])
                cands.append({"start": round(sents[i]["start"], 2), "end": round(sents[j]["end"], 2), "dur": round(d, 1), "diem": sc, "ly_do": why,
                              "hook": sents[i]["text"][:160], "ket": sents[j]["text"][-120:], "noi_dung": " ".join(s["text"] for s in sents[i:j + 1])[:600]})
    cands.sort(key=lambda c: -c["diem"])
    picked = []
    for c in cands:  # không chồng nhau, giữ tối đa 3n để Claude chọn
        if all(c["end"] <= q["start"] or c["start"] >= q["end"] for q in picked):
            picked.append(c)
        if len(picked) >= n * 3:
            break
    picked.sort(key=lambda c: c["start"])
    for k, c in enumerate(picked, 1):
        c["so"] = k
    p.write_json("work/highlights-de-xuat.json", picked)
    lines = [f"# Đề xuất clip ngắn — {p.name} ({fmt_time(tr['duration'])})", "",
             f"{len(picked)} đoạn {lo}–{hi}s, không chồng nhau, xếp theo thời gian. Claude: đọc nội dung, chọn {n} đoạn đứng được một mình",
             "(hook mạnh 3 giây đầu, trọn ý), chỉnh mốc nếu cần, đặt tiêu đề → ghi work/highlights.json; hoặc `va highlights <ten> --chon 1,3,…`.", ""]
    for c in picked:
        lines += [f"## {c['so']}. [{fmt_time(c['start'])} → {fmt_time(c['end'])}] {c['dur']:.0f}s · điểm {c['diem']}" + (f" · {', '.join(c['ly_do'])}" if c["ly_do"] else ""),
                  f"- Mở: “{c['hook']}”", f"- Kết: “…{c['ket']}”", f"- Nội dung: {c['noi_dung']}", ""]
    (p.work / "highlights-de-xuat.md").write_text("\n".join(lines), encoding="utf-8")
    return picked


def choose(p, nums=None, n=6):
    cands = p.read_json("work/highlights-de-xuat.json") or die("Chạy --de-xuat trước.")
    if nums:
        pick = [c for c in cands if c["so"] in nums]
    else:
        pick = sorted(sorted(cands, key=lambda c: -c["diem"])[:n], key=lambda c: c["start"])
    out = [{"start": c["start"], "end": c["end"], "ten": c["hook"][:60], "hook": c["hook"], "diem": c["diem"]} for c in pick]
    p.write_json("work/highlights.json", out)
    return out


def face_center(child):
    try:
        import faces
        f = faces.scan(child, step=1.0)
        xs = [i["x"] + i["w"] / 2 for i in f["items"]]
        ys = [i["y"] + i["h"] / 2 for i in f["items"]]
        if xs:
            xs.sort()
            ys.sort()
            return round(xs[len(xs) // 2], 3), round(ys[len(ys) // 2], 3)
    except Exception:  # noqa: BLE001
        pass
    return None


def make(p):
    from new_project import next_video_id
    hl = p.read_json("work/highlights.json") or die("Chưa có work/highlights.json (--chon / --auto, hoặc Claude tự ghi).")
    tr, words = load_words(p)
    src = p.raw
    meta = probe(src)
    horiz = meta["width"] > meta["height"]
    va = [sys.executable, str(ENGINE / "va.py")]
    made = []
    for k, h in enumerate(hl, 1):
        name = f"{p.name}-c{k:02d}"
        d = projects_dir() / name
        if d.exists():
            info(f"⏭ {name} đã có — bỏ qua.")
            made.append(name)
            continue
        for sub in ("input/broll", "work", "output"):
            (d / sub).mkdir(parents=True, exist_ok=True)
        s, e = float(h["start"]), float(h["end"])
        info(f"✂ {name}: {fmt_time(s)} → {fmt_time(e)} “{h.get('ten', '')[:50]}”")
        subprocess.run([tool("ffmpeg"), "-v", "error", "-y", "-ss", str(s), "-to", str(e), "-i", str(src),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", str(d / "input" / "raw.mp4")], check=True)
        segs, i = [], 0
        for sg in tr["segments"]:
            ws = [w for w in sg["words"] if w["start"] >= s - 0.05 and w["end"] <= e + 0.05]
            if not ws:
                continue
            nw = []
            for w in ws:
                nw.append({**w, "i": i, "start": round(max(0, w["start"] - s), 3), "end": round(max(0, w["end"] - s), 3)})
                i += 1
            segs.append({"start": nw[0]["start"], "end": nw[-1]["end"], "text": " ".join(w["w"] for w in nw), "words": nw})
        (d / "work" / "transcript.json").write_text(json.dumps({**{k2: v for k2, v in tr.items() if k2 != "segments"}, "duration": round(e - s, 3),
                                                                 "segments": segs, "tu_video_dai": p.name, "lech": s}, ensure_ascii=False, indent=1), encoding="utf-8")
        pm = {"created": p.meta.get("created"), "brand": p.brand_name, "video_id": next_video_id(), "ten": h.get("ten") or name,
              "brief": {**(p.meta.get("brief") or {}), "length": round(e - s)}, "tu_video_dai": {"du_an": p.name, "start": s, "end": e, "hook": h.get("hook", "")}}
        (d / "project.json").write_text(json.dumps(pm, ensure_ascii=False, indent=2), encoding="utf-8")
        subprocess.run(va + ["cut-plan", name], check=True, capture_output=True)
        subprocess.run(va + ["apply-cuts", name], check=True, capture_output=True)
        subprocess.run(va + ["captions", name], check=True, capture_output=True)
        if horiz:  # video ngang ra khổ dọc: đặt khung theo mặt người nói
            child = Project(name)
            fc = face_center(child)
            if fc:
                plan = child.read_json("work/cut-plan.json")
                plan["zooms"] = [{"start": 0, "end": e - s + 1, "scale": 1.0, "x": fc[0], "y": fc[1], "mode": "still"}]
                child.write_json("work/cut-plan.json", plan)
                subprocess.run(va + ["apply-cuts", name], check=True, capture_output=True)
                subprocess.run(va + ["captions", name], check=True, capture_output=True)
        made.append(name)
    info(f"Đã tạo {len(made)} dự án con: {', '.join(made)}. Dựng tiếp: va autopilot <ten-con> hoặc /video-edit:video-edit.")
    return made


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--de-xuat", action="store_true")
    ap.add_argument("--chon")
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--tao", action="store_true")
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--min", type=float, default=30)
    ap.add_argument("--max", type=float, default=90)
    a = ap.parse_args()
    p = Project(a.project)
    if a.de_xuat or a.auto:
        c = propose(p, a.n, a.min, a.max)
        info(f"{len(c)} đoạn đề xuất → work/highlights-de-xuat.md")
    if a.chon or a.auto:
        nums = [int(x) for x in a.chon.split(",")] if a.chon else None
        out = choose(p, nums, a.n)
        for h in out:
            print(f"  {fmt_time(h['start'])} → {fmt_time(h['end'])}  điểm {h['diem']}  “{h['ten']}”")
    if a.tao:
        make(p)
    if not (a.de_xuat or a.chon or a.auto or a.tao):
        die(__doc__)


if __name__ == "__main__":
    main()
