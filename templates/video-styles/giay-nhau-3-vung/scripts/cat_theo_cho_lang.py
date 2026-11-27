"""Cắt theo từng chữ, đặt điểm cắt vào chỗ lặng thật (đo âm lượng), rồi quy đổi mốc chữ sang timeline mới.
Dùng: python cat_theo_cho_lang.py words-goc.json keep.json tieng-goc.wav ra-dir [--tu GIAY_BAT_DAU] [--dai GIAY]
- words-goc.json: [{"w","s","e"}, …] chép lời có mốc từng chữ của file gốc (mốc tính theo file gốc).
- keep.json: [[i_dau, i_cuoi, br], …] các khoảng chữ giữ theo thứ tự xuất hiện trong video mới (có thể đảo thứ tự);
  br=1 nếu chữ đầu khoảng này mở câu mới (phụ đề sẽ ngắt trang tại đó).
Ra: ra-dir/clips.json [[giây_vào, giây_ra], …] theo file gốc · ra-dir/words.json (mốc trên timeline mới, dùng cho chia_phu_de.py).
Mỗi điểm vào tìm đáy âm lượng trong [đầu chữ −0,14s, +0,04s]; điểm ra trong [cuối chữ −0,04s, +0,16s]. Đáy > −26 dB = nói liền,
nên che chỗ nối đó bằng màn hình/sơ đồ thay vì để lộ trên mặt người nói."""
import argparse, json, subprocess
from pathlib import Path
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("words"); ap.add_argument("keep"); ap.add_argument("wav"); ap.add_argument("out")
ap.add_argument("--tu", type=float, default=0.0); ap.add_argument("--dai", type=float, default=None); ap.add_argument("--ffmpeg", default="ffmpeg")
A = ap.parse_args()
W = json.load(open(A.words)); K = json.load(open(A.keep))
cmd = [A.ffmpeg, "-v", "error", "-ss", str(A.tu)] + (["-t", str(A.dai)] if A.dai else []) + ["-i", A.wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"]
x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.int16).astype(np.float32) / 32768
db = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, "same"))[::80] + 1e-6)  # bước 5 ms
at = lambda t: max(0, min(len(db) - 1, int(round((t - A.tu) * 200))))
def day(lo, hi):
    seg = db[at(lo):at(hi) + 1]; i = int(np.argmin(seg)); return lo + i * 0.005, float(seg[i])
clips, words, t, dinh = [], [], 0.0, 0
for k in K:
    a, b = k[0], k[1]; br = k[2] if len(k) > 2 else 0
    st, d1 = day(W[a]["s"] - 0.14, W[a]["s"] + 0.04); en, d2 = day(W[b]["e"] - 0.04, W[b]["e"] + 0.16)
    dinh += max(d1, d2) > -26
    clips.append([round(st, 3), round(en, 3)])
    for j in range(a, b + 1):
        w = W[j]; words.append({"w": w["w"], "s": round(t + max(w["s"], st) - st, 2), "e": round(t + min(w["e"], en) - st, 2), **({"br": 1} if j == a and br else {})})
    t += en - st
o = Path(A.out); o.mkdir(parents=True, exist_ok=True)
json.dump(clips, open(o / "clips.json", "w")); json.dump(words, open(o / "words.json", "w"), ensure_ascii=False)
print(f"{len(clips)} đoạn · tổng {t:.2f}s · {dinh} chỗ nối dính âm (nên che bằng hình)")
