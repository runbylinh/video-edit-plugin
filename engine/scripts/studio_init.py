"""Biến 1 thư mục thành STUDIO (nơi chứa brand kit + dự án của người dùng). Không đụng file có sẵn.

  va studio-init [thư-mục]     (mặc định: thư mục hiện tại)
"""
import argparse
import shutil
from pathlib import Path

from common import PLUGIN, STUDIO_MARKER, info

TEMPLATES = PLUGIN / "templates"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default=".")
    a = ap.parse_args()
    root = Path(a.path).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    (root / STUDIO_MARKER).write_text("Thư mục studio của Video Edit Agent — đừng xoá file này.\n", encoding="utf-8")
    # brand-kit/ + projects/ (dữ liệu dựng) · references/ (kho video mẫu, công thức kịch bản, công thức dựng)
    # · assets/effects/ (kỹ thuật dựng tự phát triển, skill edit-technique)
    for d in ("brand-kit", "projects", "references/video-samples", "references/script-formulas",
              "references/formulas", "assets/effects"):
        (root / d).mkdir(parents=True, exist_ok=True)
    mau = root / "brand-kit" / "_mau"
    if not mau.exists():
        shutil.copytree(TEMPLATES / "brand-kit" / "_mau", mau)
    claude_md = root / "CLAUDE.md"
    if not claude_md.exists():
        shutil.copy2(TEMPLATES / "studio" / "CLAUDE.md", claude_md)
    gi = root / ".gitignore"
    if not gi.exists():
        gi.write_text("projects/*/work/.public/\nprojects/*/work/audio.*\n", encoding="utf-8")
    kits = [x.name for x in (root / "brand-kit").iterdir() if (x / "brand.json").exists() and not x.name.startswith("_")]
    info(f"Studio sẵn sàng: {root}")
    info(f"Brand hiện có: {', '.join(kits) if kits else 'chưa có — tạo bằng skill setup › thương hiệu'}")


if __name__ == "__main__":
    main()
