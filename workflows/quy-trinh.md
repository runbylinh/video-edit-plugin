# Quy trình Agent Edit Video — 10 nhóm skill

Agent là **một** plugin (`video-edit`), các skill phối hợp qua dữ liệu lưu trong studio. Không chạy cả quy trình mỗi lần:
Claude chọn đúng skill theo yêu cầu, dùng lại dữ liệu đã có và dừng ở điểm cần duyệt.

## 1. Bản đồ skill

| Nhóm | Skill (cấu trúc chuẩn) | Skill trong plugin | Đầu ra |
|---|---|---|---|
| Nghiên cứu | Nghiên cứu video cùng ngành | `nghien-cuu` | `references/video-samples/<brand>/` (danh sách RV-NN, transcript, khung hình, ghi chú) |
| | Phân tích kịch bản | `phan-tich-kich-ban` | `references/script-formulas/<brand>/KB-NN-*.md` |
| | Phân tích cách dựng | `hoc-style` | `brand-kit/<brand>/styles/<id>.json` (thông số máy áp) + `references/formulas/<brand>/CD-NN-*.md` (công thức dựng) |
| | Phát triển kỹ thuật dựng | `ky-thuat-moi` | `assets/effects/<id>/` + `assets/catalog.csv`; hiệu ứng dạng file vào brand (`va fx-import`) |
| Tiền kỳ | Viết kịch bản | `kich-ban` | `projects/<ten>/brief/script.md` (dự án chờ footage) |
| Hậu kỳ | Phân tích và chọn lọc source | `loc-source` (+ `cut-stumbles` cho lời vấp) | thư mục đã xếp, `_mo-ta.json`, `projects/<ten>/brief/analysis/` |
| | Lập Storyboard | `storyboard` | `projects/<ten>/work/storyboard/` (HTML, ảnh lưới, JSON) — ⛔ duyệt trước mọi lần render |
| | Edit Video (một skill chính) | `edit-video` — điều phối các phần chức năng `cut-stumbles` · `captions` · `broll` · `motion` · `export`; chỉnh tay bằng `editor`; nhanh không hỏi bằng `tu-lai` | `output/final-preview.mp4`, `output/final.mp4`, bộ file CapCut |
| | Tái sử dụng đa nền tảng | `video-dai` (tách clip + đổi tỉ lệ) · `bien-the` (biến thể hook, trước/sau) · `carousel` | dự án con `<ten>-cNN`, `output/final-4x5.mp4`… |
| Đánh giá | Đánh giá hiệu quả video | `danh-gia` | `projects/<ten>/performance/bao-cao-*.md`, công thức phiên bản thử |

Hỗ trợ (không thuộc 10 nhóm): `setup` (cài máy), `brand-setup` (nhận diện thương hiệu), `drive` (Google Drive), `sheet` (Google Sheet theo dõi), `promo` (video giới thiệu sản phẩm số không cần footage).
Kiểm tra kỹ thuật tự động: `va qa` + subagent `video-qa` trong bước dựng — người duyệt cuối vẫn là Marketer.

## 2. Bàn giao dữ liệu giữa các skill

```
nghien-cuu ──► references/video-samples ──┬─► phan-tich-kich-ban ──► script-formulas ──► kich-ban ──► brief/script.md
                                          ├─► hoc-style ──► styles/<id>.json + formulas/CD-NN ─┐
                                          └─► ky-thuat-moi ──► assets/effects + catalog ───────┤
                                                                                                ▼
quay xong ──► loc-source / cut-stumbles ──► transcript, bảng cắt, danh mục cảnh ──► storyboard ⛔ ──► edit-video ──► export ⛔
                                                                                                    │
                                              video-dai / bien-the / carousel ◄─────────────────────┤
                                              danh-gia (sau khi đăng) ──► phan-tich-kich-ban / hoc-style / ky-thuat-moi (phiên bản thử)
```

- Kịch bản đã duyệt dùng khi quay; có source mới phân tích và lập storyboard; storyboard đã duyệt mới render.
- Transcript, bảng cắt, tag, khung hình được lưu trong dự án — skill sau dùng lại, không phân tích lại khi source không đổi.

## 3. Điểm dừng chờ duyệt
| Điểm | Skill |
|---|---|
| Brief nghiên cứu, danh sách video chọn | nghien-cuu |
| Công thức kịch bản / công thức dựng trước khi lưu | phan-tich-kich-ban, hoc-style |
| Phương án và bản thử 5–15 giây của kỹ thuật mới | ky-thuat-moi |
| Kịch bản | kich-ban |
| Bảng cắt, bản cắt thô, bảng B-roll/đồ hoạ (chế độ duyệt từng bước) | edit-video |
| ⛔ Storyboard — luôn dừng, kể cả "cứ làm luôn" / tự lái | storyboard |
| ⛔ Xuất bản cuối | edit-video → export |
| Danh sách clip / tỉ lệ | video-dai |
| Thay đổi công thức sau đánh giá | danh-gia |

## 4. Thư mục

**Plugin** (repo GitHub, phát cho người dùng — không chứa dữ liệu thương hiệu):
```
video-edit-plugin/
├── .claude-plugin/        plugin.json, marketplace.json
├── skills/                các SKILL.md (tương ứng .claude/skills/ khi tự xây)
├── agents/video-qa.md     subagent kiểm tra kỹ thuật bản xem thử
├── workflows/             quy trình phối hợp skill (file này)
├── engine/ + bin/va       công cụ thực thi (Python, FFmpeg, Remotion) — tương ứng tools/
├── templates/             mẫu brand kit, CLAUDE.md của studio, style video
├── docs/                  tài liệu tham khảo
└── README.md, HUONG-DAN.md, PHAT-HANH.md
```

**Studio** (trên máy từng người, tạo bằng `va studio-init`; nên để ngoài thư mục đồng bộ Drive):
```
<studio>/
├── CLAUDE.md              hướng dẫn chung: vai trò, chọn skill, điểm duyệt, nơi lưu
├── brand-kit/<brand>/     brand.json, brand.md (Company Context + quy chuẩn), logo/, fonts/, music/, broll/, styles/, ho-so-kenh.md
├── references/
│   ├── video-samples/<brand>/    kho video tham khảo (nghien-cuu)
│   ├── script-formulas/<brand>/  công thức kịch bản KB-NN
│   └── formulas/<brand>/         công thức dựng CD-NN
├── assets/
│   ├── effects/<id>/      kỹ thuật/hiệu ứng tự phát triển
│   └── catalog.csv        danh mục tài nguyên + quyền sử dụng
└── projects/<ten>/        mã việc VD-YYMMDD-NN
    ├── brief/             script.md, analysis/ (danh mục cảnh)
    ├── input/             bản sao source — CHỈ ĐỌC (raw, script, broll/)
    ├── work/              transcript, cut-plan, timeline, storyboard/, file tạm
    ├── output/            final-preview.mp4 (bản nháp), final.mp4, final-4x5.mp4, carousel/
    ├── performance/       số liệu + báo cáo đánh giá
    └── project.json       brand, brief, trạng thái duyệt, link Drive
```
Google Drive (`va drive`) giữ source gốc, thư viện dùng chung và thành phẩm đã duyệt; máy là nơi agent làm việc.
