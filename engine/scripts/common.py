"""Hàm dùng chung: vị trí các thư mục, đọc cấu hình/brand, gọi FFmpeg. Chạy được trên Mac và Windows.

Ba nơi tách biệt:
  ENGINE   = thư mục engine/ trong plugin (code — bị thay mới khi cập nhật plugin, KHÔNG ghi gì vào đây)
  RUNTIME  = ~/.video-agent (Python + FFmpeg + Remotion đã cài — cài 1 lần, dùng chung mọi studio)
  STUDIO   = thư mục làm việc của người dùng (brand-kit/ + projects/) — dữ liệu riêng, không đi theo plugin
"""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

IS_WIN = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"
ENGINE = Path(__file__).resolve().parent.parent
PLUGIN = ENGINE.parent
RUNTIME = Path(os.environ.get("VIDEO_AGENT_HOME", Path.home() / ".video-agent"))
ENV = RUNTIME / "env"
CONFIG_FILE = ENGINE / "config.json"
STUDIO_MARKER = ".video-studio"

if hasattr(sys.stdout, "reconfigure"):  # Windows console: in được tiếng Việt
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


def env_bin_dirs():
    return [ENV, ENV / "Library" / "bin", ENV / "Scripts"] if IS_WIN else [ENV / "bin"]


def tool(name):
    """FFmpeg/ffprobe/python trong runtime trước, rồi mới tới bản cài sẵn trên máy."""
    for d in env_bin_dirs():
        for cand in (d / f"{name}.exe", d / name) if IS_WIN else (d / name,):
            if cand.exists():
                return str(cand)
    found = shutil.which(name)
    if not found:
        die(f"Không tìm thấy {name}. Chạy lại cài đặt (nói với agent: \"cài đặt video agent\").")
    return found


def npx():
    found = shutil.which("npx.cmd" if IS_WIN else "npx") or shutil.which("npx")
    if not found:
        die("Chưa có Node.js. Cài bản LTS ở https://nodejs.org rồi chạy lại.")
    return found


def die(msg):
    print(f"❌ {msg}", file=sys.stderr)
    sys.exit(1)


def info(msg):
    print(f"▶ {msg}", flush=True)


def warn(msg):
    print(f"⚠️ {msg}", flush=True)


def now():
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def read_json(path, default=None):
    p = Path(path)
    if not p.exists():
        if default is not None:
            return default
        die(f"Không thấy file {p}")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        die(f"File {p.name} hỏng JSON: {e}")


def write_json(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_config():
    with open(CONFIG_FILE, encoding="utf-8") as f:
        cfg = json.load(f)
    tr = cfg["transcribe"]
    if tr["backend"] == "auto":  # mọi máy (kể cả Mac chip Apple) dùng faster-whisper + model cục bộ
        tr["backend"] = "faster"
    return cfg


def find_studio():
    """Studio = thư mục có file .video-studio, tìm từ thư mục hiện tại đi lên. Có thể ép bằng VIDEO_STUDIO."""
    if os.environ.get("VIDEO_STUDIO"):
        return Path(os.environ["VIDEO_STUDIO"]).expanduser().resolve()
    cur = Path.cwd().resolve()
    for d in (cur, *cur.parents):
        if (d / STUDIO_MARKER).exists():
            return d
    return None


def studio():
    s = find_studio()
    if not s:
        die("Thư mục đang mở chưa phải studio. Tạo bằng: va studio-init (agent sẽ làm giúp).")
    return s


STUDIO_FILE = "studio.json"  # cấu hình riêng của studio: Drive (02 Video), Sheet Hệ thống Dựng video


def studio_config():
    st = studio()
    cfg = read_json(st / STUDIO_FILE, {})
    cfg["_dir"] = str(st)
    return cfg


def save_studio_config(cfg):
    write_json(Path(cfg["_dir"]) / STUDIO_FILE, {k: v for k, v in cfg.items() if not k.startswith("_")})


def projects_dir():
    return studio() / "projects"


def brand_dir(name):
    d = studio() / "brand-kit" / name
    if not (d / "brand.json").exists():
        have = ", ".join(sorted(x.name for x in (studio() / "brand-kit").glob("*") if (x / "brand.json").exists()))
        die(f"Không có brand '{name}'. Hiện có: {have or '(chưa có brand nào — tạo bằng skill setup › thương hiệu)'}")
    return d


def load_brand(name):
    """Đọc brand.json; mọi đường dẫn file trong đó là tương đối với thư mục brand."""
    d = brand_dir(name)
    b = json.loads((d / "brand.json").read_text(encoding="utf-8"))
    b["_dir"] = str(d)
    b["_id"] = name
    return b


class Project:
    def __init__(self, name):
        self.name = name
        self.dir = projects_dir() / name
        if not self.dir.exists():
            die(f"Chưa có dự án '{name}'. Tạo bằng: va new {name} <đường-dẫn-video> --brand <brand>")
        self.input = self.dir / "input"
        self.work = self.dir / "work"
        self.output = self.dir / "output"
        for d in (self.work, self.output):
            d.mkdir(parents=True, exist_ok=True)

    @property
    def meta(self):
        return self.read_json("project.json", default={})

    @property
    def brand_name(self):
        b = self.meta.get("brand")
        if b:
            return b
        kits = [x.name for x in (studio() / "brand-kit").glob("*") if (x / "brand.json").exists() and not x.name.startswith("_")]
        if len(kits) == 1:
            return kits[0]
        die(f"Dự án '{self.name}' chưa chọn brand (project.json > brand). Có: {', '.join(kits)}")

    @property
    def brand(self):
        return load_brand(self.brand_name)

    @property
    def raw(self):
        for ext in ("mp4", "mov", "MOV", "MP4", "m4v", "mkv"):
            p = self.input / f"raw.{ext}"
            if p.exists():
                return p
        die(f"Không thấy input/raw.mp4 trong {self.dir}")

    def read_json(self, rel, default=None):
        p = self.dir / rel
        if not p.exists():
            if default is not None:
                return default
            die(f"Chưa có {rel} — cần chạy bước trước đó.")
        with open(p, encoding="utf-8") as f:
            return json.load(f)

    def write_json(self, rel, data):
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return p

    def read_script(self):
        """Đọc kịch bản từ script.txt / script.md / script.docx. Trả về None nếu không có."""
        for name in ("script.txt", "script.md"):
            p = self.input / name
            if p.exists():
                return p.read_text(encoding="utf-8")
        p = self.input / "script.docx"
        if p.exists():
            import docx
            return "\n".join(par.text for par in docx.Document(p).paragraphs)
        return None


def run(cmd, quiet=True):
    res = subprocess.run([str(c) for c in cmd], capture_output=quiet, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        if quiet:
            print(res.stderr[-3000:], file=sys.stderr)
        die(f"Lệnh lỗi: {' '.join(map(str, cmd[:3]))} …")
    return res


def link_or_copy(src, dst):
    """Tạo bản 'ảo' của file (hard link — không tốn dung lượng); khác ổ đĩa thì sao chép."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        if dst.stat().st_size == src.stat().st_size and dst.stat().st_mtime >= src.stat().st_mtime:
            return
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def probe(path):
    out = run([tool("ffprobe"), "-v", "error", "-print_format", "json",
               "-show_streams", "-show_format", str(path)]).stdout
    data = json.loads(out)
    v = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    w, h = (int(v["width"]), int(v["height"])) if v else (0, 0)
    rot = 0
    if v:
        for sd in v.get("side_data_list", []):
            if "rotation" in sd:
                rot = int(sd["rotation"])
        rot = int(v.get("tags", {}).get("rotate", rot))
    if abs(rot) in (90, 270):
        w, h = h, w
    return {"duration": float(data["format"].get("duration", 0)), "width": w, "height": h,
            "has_audio": any(s["codec_type"] == "audio" for s in data["streams"])}


def norm(text):
    """Chuẩn hoá tiếng Việt để so khớp: thường hoá, bỏ dấu câu, giữ dấu thanh."""
    text = unicodedata.normalize("NFC", text).lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def fmt_time(t):
    m, s = divmod(max(t, 0), 60)
    return f"{int(m):02d}:{s:05.2f}"


TIME_LOG = "work/thoi-gian.jsonl"  # mỗi dòng = 1 lệnh va đã chạy trên dự án (cho va bien-lai)


def log_time(project_dir, lenh, bat_dau, giay, ok=True, **extra):
    """Ghi thời gian máy chạy 1 lệnh vào dự án. Không bao giờ làm hỏng lệnh chính."""
    try:
        f = Path(project_dir) / TIME_LOG
        f.parent.mkdir(parents=True, exist_ok=True)
        from datetime import datetime
        row = {"lenh": lenh, "bat_dau": datetime.fromtimestamp(bat_dau).isoformat(timespec="seconds"),
               "giay": round(giay, 2), "ok": bool(ok), **extra}
        with open(f, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:  # noqa: BLE001
        pass


def remotion_dir():
    """Remotion chạy trong RUNTIME (có node_modules). Mỗi lần dùng: chép code mới nhất từ plugin sang;
    package.json đổi (plugin cập nhật thư viện) thì tự cài lại."""
    src, dst = ENGINE / "remotion", RUNTIME / "remotion"
    dst.mkdir(parents=True, exist_ok=True)
    if (dst / "src").exists():
        shutil.rmtree(dst / "src")
    shutil.copytree(src / "src", dst / "src")
    for f in ("tsconfig.json", "remotion.config.ts", "package-lock.json"):
        shutil.copy2(src / f, dst / f)
    new_pkg = (src / "package.json").read_text(encoding="utf-8")
    pkg = dst / "package.json"
    if not (dst / "node_modules" / "remotion").exists() or not pkg.exists() or pkg.read_text(encoding="utf-8") != new_pkg:
        pkg.write_text(new_pkg, encoding="utf-8")
        info("Cài/cập nhật thư viện Remotion (1–3 phút)…")
        npm = shutil.which("npm.cmd" if IS_WIN else "npm") or shutil.which("npm")
        if not npm:
            die("Chưa có Node.js. Cài bản LTS ở https://nodejs.org rồi chạy lại.")
        r = subprocess.run([npm, "install", "--no-audit", "--no-fund", "--loglevel=error"], cwd=dst)
        if r.returncode != 0:
            die("Cài Remotion lỗi — kiểm tra mạng rồi chạy lại.")
    return dst


def node_env():
    """Biến môi trường cho Node/Remotion: thêm FFmpeg của runtime vào PATH."""
    extra = os.pathsep.join(str(d) for d in env_bin_dirs())
    return {**os.environ, "PATH": extra + os.pathsep + os.environ.get("PATH", "")}
