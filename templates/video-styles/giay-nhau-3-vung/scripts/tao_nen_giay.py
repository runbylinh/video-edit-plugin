"""Tạo nền giấy trắng nhàu 1080x1920 (tự vẽ, không dùng ảnh có bản quyền).
Dùng: python tao_nen_giay.py <ra.png> [--seed 23]"""
import argparse, struct, zlib
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--seed", type=int, default=23)
a = ap.parse_args()
W, H = 1080, 1920; rng = np.random.default_rng(a.seed)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
img = np.zeros((H, W), np.float32)
for _ in range(26):  # gợn lớn, mềm
    cx, cy = rng.uniform(0, W), rng.uniform(0, H); r = rng.uniform(180, 520)
    img += rng.uniform(-1, 1) * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r))
img = img / np.abs(img).max() * 0.012
for _ in range(34):  # vết gấp ngắn: một bên tối dần, nét gấp mảnh ở giữa, mờ về hai đầu
    cx, cy = rng.uniform(-50, W + 50), rng.uniform(-50, H + 50)
    ang = rng.uniform(0, np.pi); L = rng.uniform(160, 620); wdt = rng.uniform(18, 60); k = rng.uniform(0.010, 0.03)
    ux, uy = np.cos(ang), np.sin(ang)
    t = (x - cx) * ux + (y - cy) * uy; d = -(x - cx) * uy + (y - cy) * ux
    along = np.clip(1 - (np.abs(t) / (L / 2)) ** 2, 0, 1)
    img += k * along * (np.where(d > 0, -1.0, 0.6) * np.exp(-np.abs(d) / wdt) - 0.6 * np.exp(-np.abs(d) / 1.2))
img = np.clip(0.982 + img + rng.normal(0, 0.0035, (H, W)), 0, 1)
rgb = (np.stack([img * 0.996, img * 0.996, img], -1) * 255).astype(np.uint8)
raw = b"".join(b"\x00" + rgb[i].tobytes() for i in range(H))
ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
open(a.out, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 6)) + ch(b"IEND", b""))
print("đã tạo", a.out)
