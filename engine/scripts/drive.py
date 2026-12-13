"""Làm việc với Google Drive — nhánh `Media Assets/02 Video` (Source thô + Final).

  va drive setup --url <link 02 Video> --ids '{"source": …, "final": …, …}' [--che-do thu-cong|dong-bo] [--sync-root <02 Video trên máy>]
                 [--anh-source-url <link 01 Ảnh/01 Source thô>]     nối Drive (Claude tìm ID thư mục con bằng connector)
  va drive status                                                    xem cấu hình Drive của studio
  va drive footage <ten>                                             chuẩn bị đưa video thô + kịch bản lên 01 Footage theo việc/<VD · tên>
  va drive publish <ten>                                             gom bộ bàn giao (MP4, .srt, CapCut, carousel, file nguồn .zip, _nguon/manifest.json)
                                                                     cho 02 Final/<tháng>/<VD · tên>
  va drive link <ten> footage|final --url <link thư mục> [--folder-id <id>] [--kiem '{"tên": dung_lượng, …}']
                                                                     ghi link sau khi đã THẤY file trên Drive; --kiem đối chiếu tên + dung lượng
  va drive library [--brand b]                                       liệt kê thư viện brand trên máy (B-roll, nhạc, video mẫu) để so với Drive
  va drive compare <nhom> --file <danh-sách.json> [--brand b]        so 1 nhóm trên Drive với máy: thiếu ở đâu
  va drive import <nhom> <file|thư-mục|.zip> [--brand b]             chép file tải từ Drive vào brand kit (không ghi đè)

  <nhom>: broll | nhac | sfx | tham-khao | do-hoa

Hai chế độ (đã đo 2026-10-23: connector Google Drive chỉ chở an toàn file nhị phân ~20KB — video KHÔNG đi qua connector):
  thu-cong (mặc định)  Claude tạo thư mục + ghi _nguon/manifest.json (file chữ nhỏ) qua connector; người dùng kéo video/ảnh vào thư mục;
                       Claude tìm lại file để lấy link và đối chiếu dung lượng.
  dong-bo              máy có Google Drive for Desktop: chép thẳng vào thư mục 02 Video đã đồng bộ, Claude chỉ lấy link.
Chưa có link đã đối chiếu → trạng thái "Chờ upload", KHÔNG báo đã bàn giao. Không đổi quyền chia sẻ của file/thư mục.
"""
import json
import shutil
import sys
import zipfile
from datetime import datetime
from pathlib import Path

from common import Project, brand_dir, die, info, save_studio_config, studio, studio_config

# Tên thư mục chuẩn trong `02 Video` (khoá trong --ids  →  đường dẫn tương đối)
FOLDERS = {
    "source": "01 Source thô",
    "footage": "01 Source thô/01 Footage theo việc",
    "broll": "01 Source thô/02 B-roll dùng chung",
    "am_thanh": "01 Source thô/03 Âm thanh",
    "nhac": "01 Source thô/03 Âm thanh/Nhạc nền",
    "sfx": "01 Source thô/03 Âm thanh/Hiệu ứng âm thanh",
    "do_hoa": "01 Source thô/04 Đồ hoạ động & Intro-Outro",
    "tham_khao": "01 Source thô/05 Video tham khảo",
    "final": "02 Final",
    "mau": "02 Final/00 Mẫu đã duyệt",
}
# Nhóm thư viện  →  (khoá thư mục Drive, thư mục trong brand kit)
LIBRARY = {
    "broll": ("broll", "broll"),
    "nhac": ("nhac", "music"),
    "sfx": ("sfx", "music/sfx"),
    "tham-khao": ("tham_khao", "style-refs"),
    "do-hoa": ("do_hoa", "do-hoa-dong"),  # intro/outro, overlay — engine chưa tự dùng, để người dựng tay lấy
}
NGUON = ("project.json", "work/timeline.json", "work/cut-plan.json", "work/broll-map.json", "work/carousel.json")


def opt(args, name, default=None):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def load_cfg():
    return studio_config()


def save_cfg(c):
    save_studio_config(c)


def drive_cfg(required=True):
    d = load_cfg().get("drive") or {}
    if required and not d.get("root_id") and not d.get("sync_root"):
        die("Studio chưa nối Drive. Làm theo skill setup › Drive (va drive setup).")
    return d


def folder_id(url):
    if not url:
        return None
    if "/folders/" in url:
        return url.split("/folders/")[1].split("?")[0].split("/")[0]
    if "id=" in url:
        return url.split("id=")[1].split("&")[0]
    return url if "/" not in url else None


def job_folder(p):
    vid = p.meta.get("video_id") or die(f"Dự án {p.name} chưa có mã VD (dự án cũ) — cấp mã: va new {p.name} --ten \"<tên có dấu>\"")
    ten = (p.meta.get("ten") or p.name).replace("/", "-")
    return f"{vid} · {ten}"[:90]


def save_meta(p, meta):
    p.write_json("project.json", meta)


def sizes_of(files):
    return {f.name: f.stat().st_size for f in files}


# ───────────────────────── setup / status ─────────────────────────

def setup(args):
    c = load_cfg()
    d = c.setdefault("drive", {})
    mode = opt(args, "--che-do", d.get("che_do", "thu-cong"))
    if mode not in ("thu-cong", "dong-bo"):
        die("--che-do thu-cong | dong-bo")
    d["che_do"] = mode
    if opt(args, "--url"):
        d["root_url"] = opt(args, "--url")
        d["root_id"] = folder_id(d["root_url"]) or die("Link 02 Video không hợp lệ.")
    if opt(args, "--ids"):
        try:
            ids = json.loads(opt(args, "--ids"))
        except json.JSONDecodeError:
            die("--ids phải là JSON, ví dụ '{\"final\": \"1abc…\", \"footage\": \"1def…\"}'")
        unknown = set(ids) - set(FOLDERS)
        if unknown:
            die(f"Khoá lạ trong --ids: {', '.join(unknown)}. Khoá hợp lệ: {', '.join(FOLDERS)}")
        d.setdefault("ids", {}).update({k: v for k, v in ids.items() if v})
    if opt(args, "--anh-source-url"):
        d["anh_source_url"] = opt(args, "--anh-source-url")
        d["anh_source_id"] = folder_id(d["anh_source_url"])
    if opt(args, "--sync-root"):
        sr = Path(opt(args, "--sync-root")).expanduser()
        if not (sr / "02 Final").exists():
            die(f"Không thấy '02 Final' trong {sr}. Chọn đúng thư mục 02 Video đã đồng bộ bằng Google Drive for Desktop.")
        d["sync_root"] = str(sr)
    if mode == "dong-bo" and not d.get("sync_root"):
        die("Chế độ dong-bo cần --sync-root <thư mục 02 Video trên máy>.")
    save_cfg(c)
    status([])
    return 0


def status(args):
    d = drive_cfg(required=False)
    if not d:
        info("Studio chưa nối Drive. Làm theo skill setup › Drive (va drive setup).")
        return 0
    info(f"Drive · chế độ {d.get('che_do', 'thu-cong')}" + (f" · đồng bộ tại {d['sync_root']}" if d.get("sync_root") else ""))
    info(f"02 Video: {d.get('root_url') or '—'}")
    ids = d.get("ids", {})
    for k, rel in FOLDERS.items():
        print(f"  {'✅' if ids.get(k) else '⬜'} {rel:<48} {ids.get(k, 'chưa có ID')}")
    if d.get("anh_source_id"):
        print(f"  ✅ (dùng chung) 01 Ảnh/01 Source thô — logo, người, bối cảnh: {d['anh_source_id']}")
    miss = [FOLDERS[k] for k in FOLDERS if not ids.get(k)]
    if miss and d.get("che_do") != "dong-bo":
        info("Thiếu ID → Claude search_files trong 02 Video tìm đúng tên, thiếu thư mục thì create_file (mimeType folder), "
             "rồi chạy lại: va drive setup --ids '{…}'")
    return 0


# ───────────────────────── bàn giao ─────────────────────────

def steps_thu_cong(parent_key, parent_label, rel_parts, folder, text_files, bin_files, out, sizes, ten, kind):
    d = drive_cfg()
    pid = d.get("ids", {}).get(parent_key)
    steps = []
    if pid:
        steps.append(f"Trong '{parent_label}' (id {pid}): " + " → ".join(
            f"search_files tìm thư mục '{x}', chưa có thì create_file (mimeType folder)" for x in rel_parts))
    else:
        steps.append(f"Tìm/tạo '{parent_label}/{'/'.join(rel_parts)}' trong 02 Video ({d.get('root_url')}) — từng cấp.")
    if text_files:
        steps.append(f"Trong '{folder}' tạo thư mục con '_nguon', ghi từng file chữ bằng textContent, disableConversionToGoogleType=true:\n"
                     + "\n".join(f"       {n}  ({sizes[n] // 1024 or 1}KB)  ← {out / '_nguon' / n}" for n in text_files))
    steps.append(f"Gửi người dùng link thư mục '{folder}', nhờ họ kéo {len(bin_files)} file từ {out} vào:\n"
                 + "\n".join(f"       {n}  ({sizes[n] / 1e6:.1f}MB)" for n in bin_files))
    steps.append("Khi họ báo xong: search_files parentId = <id thư mục việc>" + (" và <id _nguon>" if text_files else "")
                 + " → lấy title + fileSize, rồi:\n"
                 + f"     va drive link {ten} {kind} --url <link thư mục việc> --folder-id <id> --kiem '{{\"tên\": fileSize, …}}'")
    info("Việc của Claude với connector Google Drive (chế độ thủ công):")
    for k, x in enumerate(steps, 1):
        info(f"  {k}. {x}")


def copy_sync(rel, out, files):
    dest = Path(drive_cfg()["sync_root"]) / rel
    dest.mkdir(parents=True, exist_ok=True)
    for f in files:
        target = dest / f.relative_to(out)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, target)
    info(f"Đã chép {len(files)} file vào thư mục đồng bộ: {dest}")
    info("Việc của Claude: chờ Drive đồng bộ xong → search_files tìm thư mục theo tên → "
         "va drive link … --url <link> --kiem '<tên: dung lượng>'")


def footage(args):
    p = Project(args[0] if args else die(__doc__))
    meta = p.meta
    files = [f for f in sorted(p.input.iterdir()) if f.is_file() and not f.name.startswith(".")]
    if not files:
        die("input/ chưa có file nào.")
    out = p.work / "footage-ban-giao"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    vid = meta.get("video_id")
    named = []
    for f in files:  # đổi tên theo mã việc để trên Drive nhìn là biết của video nào
        n = f"{vid}-{f.name}" if vid else f.name
        try:
            (out / n).hardlink_to(f)
        except (OSError, AttributeError):
            shutil.copy2(f, out / n)
        named.append(out / n)
    folder = job_folder(p)
    sizes = sizes_of(named)
    meta.setdefault("drive", {})["footage"] = {"thu_muc": f"{FOLDERS['footage']}/{folder}", "files": sizes,
                                               "trang_thai": "Chờ upload", "luc": now()}
    save_meta(p, meta)
    if drive_cfg().get("che_do") == "dong-bo":
        copy_sync(f"{FOLDERS['footage']}/{folder}", out, named)
    else:
        steps_thu_cong("footage", FOLDERS["footage"], [folder], folder, [], [f.name for f in named], out, sizes, p.name, "footage")
    info("B-roll riêng của video (input/broll/) không tự đưa lên — chỉ đưa khi người dùng muốn lưu lại.")
    return 0


def latest_final(p):
    f = p.output / "final.mp4"
    if not f.exists():
        die("Chưa có output/final.mp4 — xuất bản cuối trước (skill video-edit › xuất file, luôn hỏi duyệt).")
    tl = p.work / "timeline.json"
    if tl.exists() and f.stat().st_mtime < tl.stat().st_mtime:
        die("final.mp4 cũ hơn timeline.json — đã sửa sau khi xuất. Xuất lại bản cuối (hỏi duyệt) rồi mới bàn giao.")
    return f


def publish(args):
    p = Project(args[0] if args else die(__doc__))
    meta = p.meta
    vid = meta.get("video_id") or job_folder(p)
    final = latest_final(p)
    out = p.output / "ban-giao"
    if out.exists():
        shutil.rmtree(out)
    (out / "_nguon").mkdir(parents=True)
    bins = []

    def put(src, name):
        dst = out / name
        try:
            dst.hardlink_to(src)
        except (OSError, AttributeError):
            shutil.copy2(src, dst)
        bins.append(dst)

    put(final, f"{vid}-9x16.mp4")
    import export
    srt = export.write_srt(p, out / f"{vid}.srt")
    if srt:
        bins.append(srt)
    exp = p.output / "export"
    layers = [f for f in sorted(exp.glob("*")) if f.suffix in (".mp4", ".mov", ".m4a", ".txt", ".srt")] if exp.exists() else []
    if any(f.suffix == ".mov" for f in layers):
        z = out / f"{vid}-capcut.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:  # video đã nén sẵn — không nén thêm
            for f in layers:
                zf.write(f, f.name)
        bins.append(z)
    for k, s in enumerate(sorted((p.output / "carousel").glob("slide-*.png")) if (p.output / "carousel").exists() else [], 1):
        put(s, f"{vid}-carousel-{k:02d}.png")

    tl = p.read_json("work/timeline.json", default={})
    nguon = [p.dir / r for r in NGUON if (p.dir / r).exists()]
    z = out / f"{vid}-nguon.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:  # file nguồn để mở lại sửa — kéo lên cùng video
        for f in nguon:
            zf.write(f, f.name)
    bins.append(z)
    manifest = {
        "video_id": vid, "ten": meta.get("ten") or p.name, "du_an": p.name, "ct": meta.get("ct"), "brand": meta.get("brand"),
        "brief": meta.get("brief", {}), "thoi_luong": round(tl.get("duration", 0), 2), "kich_thuoc": "1080x1920",
        "so_broll": len(tl.get("broll", [])), "so_do_hoa": len(tl.get("graphics", [])),
        "tao": meta.get("created"), "ban_giao": now(), "files": sizes_of(bins),
        "footage": (meta.get("drive", {}).get("footage") or {}).get("url"),
        "mo_lai": f"Tải {z.name} + video thô (01 Footage theo việc) → va new <ten> <raw> → giải nén: project.json vào "
                  "projects/<ten>/, các file còn lại vào work/ → va status <ten> → va render <ten> --preview.",
    }
    mf = out / "_nguon" / "manifest.json"
    mf.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    texts = [mf]
    sizes = {**sizes_of(bins), **sizes_of(texts)}
    thang = datetime.now().strftime("%Y-%m")
    folder = job_folder(p)
    rel = f"{FOLDERS['final']}/{thang}/{folder}"
    meta.setdefault("drive", {})["final"] = {"thu_muc": rel, "files": sizes, "trang_thai": "Chờ upload", "luc": now(),
                                             "final_mtime": final.stat().st_mtime}
    save_meta(p, meta)
    info(f"Bộ bàn giao: {out}  ({len(bins)} file + _nguon/manifest.json)")
    if drive_cfg().get("che_do") == "dong-bo":
        copy_sync(rel, out, bins + texts)
    else:
        steps_thu_cong("final", FOLDERS["final"], [thang, folder], folder,
                       [f.name for f in texts], [f.name for f in bins], out, sizes, p.name, "final")
    import tracker
    tracker.step(p, "Bàn giao", f"Gom {len(bins)} file → {rel} — chờ file lên Drive", trang_thai="Chờ upload", dang_lam="Xuất")
    if meta.get("ct"):
        info(f"Có mã {meta['ct']}: sau khi link xong, báo link thư mục Final cho Agent Content (phiếu 04 Production).")
    return 0


def link(args):
    if len(args) < 2 or args[1] not in ("footage", "final"):
        die("va drive link <ten> footage|final --url <link thư mục> [--folder-id …] [--kiem '{…}']")
    p = Project(args[0])
    kind = args[1]
    url = opt(args, "--url") or die("Thiếu --url <link thư mục Drive>")
    if "drive.google.com" not in url:
        die("Link không phải Google Drive.")
    meta = p.meta
    rec = meta.get("drive", {}).get(kind) or die(f"Chưa chuẩn bị ({'va drive footage' if kind == 'footage' else 'va drive publish'}).")
    problems = []
    if opt(args, "--kiem"):
        try:
            seen = json.loads(opt(args, "--kiem"))
        except json.JSONDecodeError:
            die("--kiem phải là JSON {\"tên file\": dung_lượng_byte}")
        for name, size in rec["files"].items():
            if name not in seen:
                problems.append(f"chưa thấy {name} trên Drive")
            elif seen[name] not in (None, "") and int(seen[name]) != int(size):
                problems.append(f"{name}: Drive {seen[name]} byte ≠ máy {size} byte (đang tải dở / khác bản)")
    else:
        info("⚠️ Không có --kiem → chưa đối chiếu được từng file. Nên kiểm tên + dung lượng trên Drive.")
    rec.update({"url": url, "id": opt(args, "--folder-id") or folder_id(url)})
    if problems:
        for x in problems:
            info(f"  ❌ {x}")
        rec["trang_thai"] = "Chờ upload"
        save_meta(p, meta)
        info("Vẫn ở trạng thái Chờ upload — nhờ người dùng kéo nốt / chờ tải xong rồi kiểm lại.")
        return 1
    rec["trang_thai"] = "Đã bàn giao" if kind == "final" else "Đã lưu"
    rec["luc_xong"] = now()
    save_meta(p, meta)
    import tracker
    n = len(rec["files"])
    if kind == "final":
        tracker.step(p, "Bàn giao", f"Đã đối chiếu {n} file trên Drive: {rec['thu_muc']}", trang_thai="Đã bàn giao",
                     viec={"Link final": url})
    else:
        tracker.step(p, None, viec={"Link footage thô": url})
        tracker.source("footage", rec["thu_muc"].split("/")[-1], {"Link Drive": url, "Dùng trong VD": p.meta.get("video_id"),
                                                                   "Trạng thái": "Đã duyệt"})
        tracker.hint_push()
    info(f"✅ {'Bàn giao' if kind == 'final' else 'Lưu video thô'} xong: {url}")
    return 0


# ───────────────────────── thư viện brand ─────────────────────────

def brand_name(args, p=None):
    b = opt(args, "--brand")
    if b:
        return b
    kits = [x.name for x in (studio() / "brand-kit").glob("*") if (x / "brand.json").exists() and not x.name.startswith("_")]
    if len(kits) == 1:
        return kits[0]
    die(f"Chọn brand: --brand ({', '.join(kits)})")


def local_files(folder):
    if not folder.exists():
        return {}
    return {f.name: f.stat().st_size for f in sorted(folder.iterdir()) if f.is_file() and not f.name.startswith((".", "_"))}


def library(args):
    b = brand_name(args)
    bd = brand_dir(b)
    d = drive_cfg(required=False)
    for nhom, (key, sub) in LIBRARY.items():
        files = local_files(bd / sub)
        did = d.get("ids", {}).get(key, "chưa nối")
        print(f"\n  {nhom:<10} máy: brand-kit/{b}/{sub}/ ({len(files)} file)   Drive: {FOLDERS[key]} ({did})")
        for n, s in list(files.items())[:15]:
            print(f"      {n}  {s / 1e6:.1f}MB")
    info("So với Drive: search_files parentId = <id nhóm> → lưu kết quả ra file .json → va drive compare <nhom> --file <file>")
    return 0


def read_listing(path):
    """Kết quả search_files của connector (hoặc {tên: dung lượng}) → ({tên: dung lượng}, {tên: Drive file id})."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict) and "files" in data:
        data = data["files"]
    if isinstance(data, list):
        files = [x for x in data if x.get("mimeType") != "application/vnd.google-apps.folder"]
        return {x["title"]: int(x.get("fileSize") or 0) for x in files}, {x["title"]: x.get("id") for x in files if x.get("id")}
    return {k: int(v or 0) for k, v in data.items()}, {}


def compare(args):
    if not args or args[0] not in LIBRARY:
        die(f"va drive compare <{'|'.join(LIBRARY)}> --file <danh-sách.json>")
    nhom = args[0]
    key, sub = LIBRARY[nhom]
    b = brand_name(args)
    local = local_files(brand_dir(b) / sub)
    if opt(args, "--file"):
        remote, ids = read_listing(opt(args, "--file"))
    elif drive_cfg(required=False).get("sync_root"):  # Drive for Desktop: đọc thẳng thư mục đồng bộ
        remote, ids = local_files(Path(drive_cfg()["sync_root"]) / FOLDERS[key]), {}
    else:
        die("Thiếu --file <kết quả search_files.json> (chưa có thư mục đồng bộ Drive for Desktop).")
    import tracker
    for n, i in ids.items():  # ghi nhận vào 02 Source
        tracker.source(nhom, n, drive_id=i)
    tracker.hint_push()
    only_drive = [n for n in remote if n not in local]
    only_local = [n for n in local if n not in remote]
    diff = [n for n in remote if n in local and remote[n] and remote[n] != local[n]]
    info(f"{nhom}: Drive {len(remote)} · máy {len(local)}")
    for n in only_drive:
        print(f"  ⬇️  chỉ có trên Drive: {n} ({remote[n] / 1e6:.1f}MB)")
    for n in only_local:
        print(f"  ⬆️  chỉ có trên máy:   {n} ({local[n] / 1e6:.1f}MB)")
    for n in diff:
        print(f"  ⚠️  khác dung lượng:  {n} (Drive {remote[n]} · máy {local[n]})")
    if only_drive and drive_cfg(required=False).get("sync_root") and not opt(args, "--file"):
        info(f"Lấy về: va drive import {nhom} \"{Path(drive_cfg()['sync_root']) / FOLDERS[key]}\" --brand {b}  (chép thẳng từ thư mục đồng bộ)")
    elif only_drive:
        info("Lấy về: nhờ người dùng tải các file ⬇️ từ Drive (chọn file → Tải xuống; nhiều file Drive gom thành .zip) → "
             f"va drive import {nhom} <file|thư mục|.zip> --brand {b}")
    if only_local:
        info(f"Đưa lên: nhờ người dùng kéo các file ⬆️ từ brand-kit/{b}/{sub}/ vào thư mục '{FOLDERS[key]}' trên Drive.")
    if not (only_drive or only_local or diff):
        info("✅ Khớp.")
    return 0


def import_(args):
    if len(args) < 2 or args[0] not in LIBRARY:
        die(f"va drive import <{'|'.join(LIBRARY)}> <file|thư-mục|.zip> [--brand b]")
    nhom, src = args[0], Path(args[1]).expanduser()
    if not src.exists():
        die(f"Không thấy {src}")
    dest = brand_dir(brand_name(args)) / LIBRARY[nhom][1]
    dest.mkdir(parents=True, exist_ok=True)
    added, skipped = [], []

    def take(name, read):
        name = Path(name).name
        if not name or name.startswith((".", "_")) or name.startswith("__MACOSX"):
            return
        t = dest / name
        if t.exists():
            skipped.append(name)
            return
        t.write_bytes(read())
        added.append(name)

    if src.suffix.lower() == ".zip":
        with zipfile.ZipFile(src) as zf:
            for zi in zf.infolist():
                if not zi.is_dir() and "__MACOSX" not in zi.filename:
                    take(zi.filename, lambda zi=zi: zf.read(zi))
    elif src.is_dir():
        for f in sorted(src.rglob("*")):
            if f.is_file():
                take(f.name, f.read_bytes)
    else:
        take(src.name, src.read_bytes)
    info(f"Đã thêm {len(added)} file vào {dest}" + (f" · bỏ qua {len(skipped)} file đã có (không ghi đè)" if skipped else ""))
    import tracker
    if tracker.connected():
        from common import probe
        for n in added:
            f = dest / n
            meta = {}
            if f.suffix.lower() in (".mp4", ".mov", ".m4v", ".mp3", ".wav", ".m4a", ".aac"):
                try:
                    pr = probe(f)
                    meta["Thời lượng"] = f"{pr['duration']:.1f}s"
                    if pr["width"]:
                        meta["Độ phân giải"] = f"{pr['width']}×{pr['height']}"
                except SystemExit:
                    pass
            elif f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                meta["Thời lượng"] = "ảnh"
            tracker.source(nhom, n, meta)
        tracker.hint_push()
    if nhom == "broll" and added:
        info("B-roll mới cần mô tả: chạy va broll-scan <dự án> rồi xem ảnh + viết mô tả (lưu vào broll/_mo-ta.json của brand).")
    if nhom == "nhac" and added:
        info("Muốn dùng làm nhạc mặc định: đặt brand.json > music.file = \"music/<tên>\" (hỏi người dùng; kiểm tra bản quyền).")
    return 0


CMDS = {"setup": setup, "status": status, "footage": footage, "publish": publish, "link": link,
        "library": library, "compare": compare, "import": import_}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS:
        print(__doc__)
        sys.exit(0 if len(sys.argv) < 2 else 1)
    sys.exit(CMDS[sys.argv[1]](sys.argv[2:]) or 0)
