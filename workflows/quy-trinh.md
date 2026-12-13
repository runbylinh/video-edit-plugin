# Quy trình Agent Edit Video — 10 nhóm skill

Agent là **một** plugin (`video-edit`), các skill phối hợp qua dữ liệu lưu trong studio. Không chạy cả quy trình mỗi lần:
Claude chọn đúng skill theo yêu cầu, dùng lại dữ liệu đã có và dừng ở điểm cần duyệt.

## 1. Bản đồ skill (10 skill + setup, tên theo tài liệu hướng dẫn)

| Nhóm | Skill | Lệnh | Chức năng bên trong | Đầu ra |
|---|---|---|---|---|
| Thiết lập | Hoạch định và thiết lập | `/video-edit:setup` | cài đặt · thương hiệu · Drive · Sheet | studio, `brand-kit/<brand>/` |
| Nghiên cứu | Nghiên cứu video cùng ngành | `/video-edit:video-research` | | `references/video-samples/<brand>/` (RV-NN, transcript, khung hình, ghi chú) |
| | Phân tích kịch bản | `/video-edit:script-analysis` | | `references/script-formulas/<brand>/KB-NN-*.md` |
| | Phân tích cách dựng | `/video-edit:edit-analysis` | đo phong cách + công thức dựng | `brand-kit/<brand>/styles/<id>.json` + `references/formulas/<brand>/CD-NN-*.md` |
| | Phát triển kỹ thuật dựng | `/video-edit:edit-technique` | | `assets/effects/<id>/` + `assets/catalog.csv` |
| Tiền kỳ | Viết kịch bản | `/video-edit:video-script` | | `projects/<ten>/brief/script.md` |
| Hậu kỳ | Phân tích và chọn lọc source | `/video-edit:source-analysis` | lọc thư mục source · danh mục cảnh dự án | thư mục đã xếp, `projects/<ten>/brief/analysis/` |
| | Lập Storyboard | `/video-edit:video-storyboard` | | `projects/<ten>/work/storyboard/` — ⛔ duyệt trước mọi lần render |
| | Edit Video | `/video-edit:video-edit` | cắt ghép · phụ đề · B-roll · hiệu ứng & đồ hoạ · âm thanh · xuất file · editor · tự lái · promo | `output/final-preview.mp4`, `output/final.mp4`, bộ file CapCut |
| | Tái sử dụng đa nền tảng | `/video-edit:video-repurpose` | tách clip · đổi tỉ lệ · biến thể · carousel | dự án con `<ten>-cNN`, `final-4x5.mp4`, carousel |
| Đánh giá | Đánh giá hiệu quả video | `/video-edit:video-performance` | | `projects/<ten>/performance/bao-cao-*.md` |

Mỗi skill có `SKILL.md` (khi nào dùng, quy trình, điểm duyệt) và các file chức năng bên trong — Claude chỉ đọc file của việc đang làm.
Kiểm tra kỹ thuật tự động: `va qa` + subagent `video-qa` trong bước dựng — người duyệt cuối vẫn là Marketer.

## 2. Bàn giao dữ liệu giữa các skill

```
video-research ──► references/video-samples ──┬─► script-analysis ──► script-formulas ──► video-script ──► brief/script.md
                                              ├─► edit-analysis ──► styles/<id>.json + formulas/CD-NN ─┐
                                              └─► edit-technique ──► assets/effects + catalog ─────────┤
                                                                                                        ▼
quay xong ──► source-analysis ──► transcript, bảng cắt, danh mục cảnh ──► video-storyboard ⛔ ──► video-edit ──► xuất ⛔
                                                                                                        │
                                                video-repurpose (tách clip, tỉ lệ, biến thể, carousel) ◄┤
                                                video-performance (sau khi đăng) ──► script-analysis / edit-analysis / edit-technique (phiên bản thử)
```

- Kịch bản đã duyệt dùng khi quay; có source mới phân tích và lập storyboard; storyboard đã duyệt mới render.
- Transcript, bảng cắt, tag, khung hình được lưu trong dự án — skill sau dùng lại, không phân tích lại khi source không đổi.

## 3. Điểm dừng chờ duyệt
| Điểm | Skill |
|---|---|
| Brief nghiên cứu, danh sách video chọn | video-research |
| Công thức kịch bản / công thức dựng trước khi lưu | script-analysis, edit-analysis |
| Phương án và bản thử 5–15 giây của kỹ thuật mới | edit-technique |
| Kịch bản | video-script |
| Bảng cắt, bản cắt thô, bảng B-roll/đồ hoạ (chế độ duyệt từng bước) | video-edit |
| ⛔ Storyboard — luôn dừng, kể cả "cứ làm luôn" / tự lái | video-storyboard |
| ⛔ Xuất bản cuối | video-edit (xuất file) |
| Danh sách clip / tỉ lệ / câu hook | video-repurpose |
| Thay đổi công thức sau đánh giá | video-performance |

## 4. Thư mục

**Plugin** (repo GitHub, phát cho người dùng — không chứa dữ liệu thương hiệu):
```
video-edit-plugin/
├── .claude-plugin/        plugin.json, marketplace.json
├── skills/                11 skill: setup + 10 skill theo bản đồ trên (tương ứng .claude/skills/ khi tự xây)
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
│   ├── video-samples/<brand>/    kho video tham khảo (video-research)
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
