#!/usr/bin/env bash
# Kiểm thử phần Sheet "Hệ thống Dựng video" + Drive + tiếng hiệu ứng của video-edit (không dựng video thật — nhanh, không cần Remotion).
# Chạy: bash tests/run.sh
set -u
PLUGIN="$(cd "$(dirname "$0")/.." && pwd)"
VA="$PLUGIN/bin/va"
PY="${VIDEO_AGENT_HOME:-$HOME/.video-agent}/env/bin/python"
T="$PLUGIN/tests/.tmp"
rm -rf "$T"; mkdir -p "$T"
PASS=0; FAIL=0
ok()   { PASS=$((PASS+1)); echo "  ✅ $1"; }
bad()  { FAIL=$((FAIL+1)); echo "  ❌ $1"; }
expect_code() { local want=$1 name=$2; shift 2; "$@" >"$T/out.txt" 2>&1; local got=$?; [ "$got" = "$want" ] && ok "$name" || { bad "$name (mã $got, cần $want)"; tail -5 "$T/out.txt"; }; }
expect_out()  { local pat=$1 name=$2; shift 2; "$@" >"$T/out.txt" 2>&1; grep -q -- "$pat" "$T/out.txt" && ok "$name" || { bad "$name (không thấy '$pat')"; tail -5 "$T/out.txt"; }; }
ob() { "$PY" -c "import json,sys;ops=json.load(open('.tracker/outbox.json'))['ops'];$1" ; }

echo "■ Studio chưa nối Sheet — mọi lệnh vẫn chạy"
expect_code 0 "tạo studio" "$VA" studio-init "$T/st"
cd "$T/st" || exit 1
expect_code 0 "tạo brand demo" "$VA" brand-new demo
expect_out "VD-" "dự án mới có mã VD" "$VA" new chua-noi --brand demo
[ ! -f .tracker/outbox.json ] && ok "không nối Sheet → không ghi hàng đợi" || bad "chưa nối mà vẫn ghi hàng đợi"

echo "■ Nối Sheet + cấu trúc"
expect_code 0 "nối Sheet" "$VA" sheet connect --url "https://docs.google.com/spreadsheets/d/1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789abcdefg/edit"
expect_code 0 "kế hoạch tạo cấu trúc" "$VA" sheet init-plan
"$PY" -c "
import json;p=json.load(open('.tracker/init-plan.json'));r=p['update_spreadsheet']
assert sum('addSheet' in x for x in r)==4
assert all('(' not in x[k]['fields'] for x in r for k in x if isinstance(x[k],dict) and 'fields' in x[k])
t=[x['addSheet']['properties']['title'] for x in r if 'addSheet' in x];assert t==['01 Brief & Việc','02 Source','03 Recap dựng','04 Tiêu chuẩn'],t" \
  && ok "init-plan đủ 4 tab đúng tên, field mask không dùng ngoặc" || bad "init-plan sai"
HDR_VIEC=$("$PY" -c "import json;print(json.dumps(json.load(open('$PLUGIN/templates/tracker.json'))['tabs']['Viec']['columns'],ensure_ascii=False))")
"$PY" - "$HDR_VIEC" "$T" <<'EOF'
import json, sys
h = json.loads(sys.argv[1]); t = sys.argv[2]
row = ["VD-990101-01"] + [""] * (len(h) - 1)
row[h.index("Trạng thái")] = "Đang dựng"; row[h.index("Ghi chú")] = "ghi chú người dùng"
json.dump({"range": "'01 Brief & Việc'!A3:AA", "values": [h, row]}, open(f"{t}/viec.json", "w"), ensure_ascii=False)
EOF
S=$("$PY" -c "import json;print(json.dumps(json.load(open('$PLUGIN/templates/tracker.json'))['tabs']['Source']['columns'],ensure_ascii=False))")
R=$("$PY" -c "import json;print(json.dumps(json.load(open('$PLUGIN/templates/tracker.json'))['tabs']['Recap']['columns'],ensure_ascii=False))")
echo "{\"values\":[$S,[\"VS-007\",\"B-roll\",\"lop-hoc.mp4\",\"lớp học\",\"\",\"\",\"\",\"\",\"Nội bộ\",\"Đã duyệt\",\"\",\"\"]]}" > "$T/source.json"
echo "{\"values\":[$R]}" > "$T/recap.json"
expect_out "1 dòng" "pull tab 01" "$VA" sheet pull Viec --file "$T/viec.json"
"$VA" sheet pull Source --file "$T/source.json" >/dev/null; "$VA" sheet pull Recap --file "$T/recap.json" >/dev/null

echo "■ Ghi theo từng bước"
printf 'Tháng trước tôi kiếm 250 triệu.\nTháng này tôi phải kiếm 500 triệu.\n' > "$T/script.txt"
"$VA" new thu-sheet --brand demo --ten "Thử Sheet" --ct CT-0001 --platform tiktok --length 60 --goal "comment KPI" --script "$T/script.txt" >/dev/null
VD=$("$PY" -c "import json;print(json.load(open('projects/thu-sheet/project.json'))['video_id'])")
ob "
o=[x for x in ops if x['tab']=='Viec' and x['values'].get('VD ID')=='$VD'][0];v=o['values']
assert o['row']==5, o['row']
assert v['Nguồn']=='Agent 01 – Content' and v['CT ID']=='CT-0001' and v['Kênh']=='TikTok' and v['Tỷ lệ']=='9:16', v
assert v['Brief / Kịch bản'].startswith('[CHỈ ĐỌC') and '500 triệu' in v['Brief / Kịch bản'], v
assert v['Trạng thái']=='Chờ footage' and v['Thời lượng mục tiêu']=='≤ 60 giây' and v['Tên dự án']=='Thử Sheet', v" \
  && ok "va new → dòng 5 tab 01 (Nguồn, CT, Kênh, kịch bản CHỈ ĐỌC, Chờ footage)" || bad "va new ghi tab 01 sai"
"$PY" - <<'EOF'
import json
words = [{"i": i, "w": w, "start": i * 0.4, "end": i * 0.4 + 0.35} for i, w in enumerate("Tháng trước tôi kiếm 250 triệu. Tháng này tôi phải kiếm 500 triệu.".split())]
json.dump({"words": words, "clips": [{"in": 0, "out": 6}], "duration": 6.0, "fps": 30}, open("projects/thu-sheet/work/timeline.json", "w"), ensure_ascii=False)
EOF
"$VA" captions thu-sheet >/dev/null
ob "
r=[x for x in ops if x['tab']=='Recap'];assert len(r)==1 and r[0]['row']==4 and r[0]['values']['Bước']=='Phụ đề', r
v=[x for x in ops if x['tab']=='Viec' and x['row']==5][0]['values'];assert v['Bước đang làm']=='Phụ đề' and v['Trạng thái']=='Đang dựng', v" \
  && ok "captions → Recap dòng 4 + Bước đang làm/Trạng thái (gộp cùng lệnh dòng 5)" || bad "captions ghi sai"
"$VA" captions thu-sheet >/dev/null
ob "assert len([x for x in ops if x['tab']=='Recap'])==1" && ok "chạy lại captions không sinh dòng Recap trùng" || bad "Recap bị trùng"
"$VA" approve thu-sheet --nguoi "Linh" --ban v2 --gop-y "ok" >/dev/null
ob "
v=[x for x in ops if x['tab']=='Viec' and x['row']==5][0]['values'];assert v['Bản duyệt']=='v2' and v['Người duyệt']=='Linh' and v['Trạng thái']=='Đã duyệt', v
r=[x for x in ops if x['tab']=='Recap' and x['values']['Bước']=='Duyệt'][0]['values'];assert r['Quyết định']=='Duyệt' and r['Góp ý người dùng']=='ok', r" \
  && ok "va approve → Bản duyệt / Người duyệt / Đã duyệt + Recap Duyệt" || bad "approve sai"
expect_code 0 "recap tay (kết quả video-qa)" "$VA" sheet recap thu-sheet --buoc QA --qa "2 lỗi ❌ đã sửa" --trang-thai "Chờ duyệt"
expect_code 1 "recap từ chối Bước lạ" "$VA" sheet recap thu-sheet --buoc "Bước lạ"

echo "■ Ghi đúng ô, không đè ô người dùng"
"$VA" sheet set VD-990101-01 "Trạng thái=Tạm dừng" >/dev/null
"$VA" sheet push > "$T/push.txt" 2>&1
COL_TT=$("$PY" -c "
import json;h=json.load(open('$PLUGIN/templates/tracker.json'))['tabs']['Viec']['columns']
def L(i):
  s='';i+=1
  while i: i,r=divmod(i-1,26);s=chr(65+r)+s
  return s
print(L(h.index('Trạng thái')), L(h.index('Ghi chú')))")
set -- $COL_TT
grep -q "'01 Brief & Việc'!$1""4:$1""4" "$T/push.txt" && ok "sửa dòng có sẵn chỉ ghi đúng ô ($1""4)" || { bad "push ghi sai vùng dòng có sẵn"; grep -n "!.4" "$T/push.txt" | head -3; }
grep -q "$2""4" "$T/push.txt" && bad "ghi đè cột Ghi chú của người dùng" || ok "không đụng ô Ghi chú người dùng tự ghi"
N=$("$PY" -c "import json;t=open('$T/push.txt').read();print(len(json.loads(t[:t.index(chr(10)+'▶')])['calls']))" 2>/dev/null || echo 0)
[ "$N" -ge 3 ] && ok "push in $N lệnh update_values" || bad "push không in được lệnh"
"$VA" sheet push --xong "$N" >/dev/null
ob "assert ops==[]" && ok "push --xong dọn hàng đợi" || bad "hàng đợi chưa dọn"

echo "■ Drive → Sheet"
"$VA" drive setup --url "https://drive.google.com/drive/folders/1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789abcdefg" --ids '{"final":"FINAL1234567890","footage":"FOOT1234567890","broll":"BROLL1234567890"}' >/dev/null
echo '{"files":[{"title":"lop-hoc.mp4","fileSize":"10","id":"DRV1","mimeType":"video/mp4"},{"title":"van-phong.mp4","fileSize":"20","id":"DRV2","mimeType":"video/mp4"}]}' > "$T/list.json"
"$VA" drive compare broll --file "$T/list.json" --brand demo >/dev/null
ob "
s={x['values'].get('VS ID') or '':x for x in ops if x['tab']=='Source'}
o7=[x for x in ops if x['tab']=='Source' and x['row']==4][0]['values'];assert o7.get('Drive File ID')=='DRV1' and 'Tên' not in o7, o7
n=[x for x in ops if x['tab']=='Source' and x['values'].get('VS ID')=='VS-008'][0]['values'];assert n['Tên']=='van-phong.mp4' and n['Nhóm']=='B-roll', n" \
  && ok "compare → 02 Source: dòng có sẵn chỉ thêm Drive ID, file mới VS-008" || bad "compare ghi Source sai"
mkdir -p "$T/dl"; "$PY" -c "
from PIL import Image;Image.new('RGB',(64,64),(100,50,200)).save('$T/dl/anh.png')" 2>/dev/null || printf 'x' > "$T/dl/anh.png"
"$VA" drive import broll "$T/dl" --brand demo >/dev/null
ob "o=[x for x in ops if x['tab']=='Source' and x['values'].get('Tên')=='anh.png'][0]['values'];assert o['VS ID']=='VS-009' and o['Thời lượng']=='ảnh', o" \
  && ok "import → 02 Source VS-009 (có Thời lượng)" || bad "import ghi Source sai"
printf 'fake' > projects/thu-sheet/output/final.mp4
"$VA" drive publish thu-sheet >/dev/null
ob "v=[x for x in ops if x['tab']=='Viec' and x['values'].get('Trạng thái')=='Chờ upload'];assert v, 'thiếu Chờ upload'" \
  && ok "publish → Trạng thái Chờ upload + Recap Bàn giao" || bad "publish ghi sai"
SIZES=$("$PY" -c "import json;print(json.dumps(json.load(open('projects/thu-sheet/project.json'))['drive']['final']['files']))")
expect_code 1 "link thiếu file → vẫn Chờ upload" "$VA" drive link thu-sheet final --url "https://drive.google.com/drive/folders/1JOB" --kiem '{}'
expect_code 0 "link đủ file" "$VA" drive link thu-sheet final --url "https://drive.google.com/drive/folders/1JOB" --kiem "$SIZES"
ob "
v=[x for x in ops if x['tab']=='Viec' and x['values'].get('VD ID','$VD')=='$VD' and x['row']==5]
vals={};[vals.update(x['values']) for x in v]
assert vals.get('Link final')=='https://drive.google.com/drive/folders/1JOB' and vals.get('Trạng thái')=='Đã bàn giao', vals" \
  && ok "link → Link final + Đã bàn giao" || bad "link ghi tab 01 sai"
expect_out "7. Bàn giao Drive" "va status có bước 7" "$VA" status thu-sheet

echo "■ Tiếng hiệu ứng (SFX) — resolve + props, không dựng"
FF=$("$PY" -c "import sys;sys.path.insert(0,'$PLUGIN/engine/scripts');from common import tool;print(tool('ffmpeg'))")
mkdir -p brand-kit/demo/music/sfx
"$FF" -v error -y -f lavfi -i "anoisesrc=d=0.4:a=0.5" -af "afade=t=out:d=0.4" brand-kit/demo/music/sfx/whoosh.mp3
"$FF" -v error -y -f lavfi -i "sine=f=880:d=0.15" brand-kit/demo/music/sfx/pop.mp3
"$FF" -v error -y -f lavfi -i "color=black:s=108x192:d=6" -f lavfi -i "sine=f=200:d=6" -shortest projects/thu-sheet/input/raw.mp4
"$PY" - "$PLUGIN" <<'PYEOF'
import json, sys
tlp = "projects/thu-sheet/work/timeline.json"; tl = json.load(open(tlp))
tl["source"] = {"file": "input/raw.mp4", "duration": 6, "width": 108, "height": 192}
tl["width"], tl["height"] = 1080, 1920
tl["graphics"] = [
    {"id": 1, "type": "Flash", "word_from": 0},
    {"id": 2, "type": "TitlePop", "word_from": 1, "props": {"text": "Hook"}},
    {"id": 3, "type": "KeywordBadge", "word_from": 6, "props": {"text": "500"}, "sfx": None},
    {"id": 4, "type": "CounterNumber", "word_from": 8, "props": {"to": 500}, "sfx": "pop.mp3", "sfx_volume": 0.2},
    {"id": 5, "type": "CTA", "at": "end", "props": {"headline": "Theo dõi"}},
]
json.dump(tl, open(tlp, "w"), ensure_ascii=False)
PYEOF
sfx() { "$PY" - "$PLUGIN" "$1" <<'PYEOF'
import json, sys
sys.path.insert(0, sys.argv[1] + "/engine/scripts")
from common import Project
from graphics import resolve_graphics, resolve_sfx
p = Project("thu-sheet"); tl = p.read_json("work/timeline.json")
ev, miss = resolve_sfx(resolve_graphics(tl), tl, p.brand)
exec(sys.argv[2])
PYEOF
}
sfx "assert [e['id'] for e in ev]==[4] and ev[0]['volume']==0.2, ev" \
  && ok "brand tắt SFX → chỉ đồ hoạ ghi sfx riêng mới kêu (sfx_volume riêng)" || bad "brand tắt mà vẫn kêu / thiếu tiếng riêng"
"$PY" -c "
import json;f='brand-kit/demo/brand.json';b=json.load(open(f));b['sfx']['enabled']=True;b['sfx']['volume']=0.7;json.dump(b,open(f,'w'),ensure_ascii=False)"
sfx "
d={e['id']:e for e in ev}
assert sorted(d)==[1,2,4], sorted(d)
assert d[1]['file']=='brand/music/sfx/whoosh.mp3' and d[2]['file']=='brand/music/sfx/pop.mp3' and d[1]['volume']==0.7, d
assert d[1]['start']==0 and 0.3<d[1]['dur']<0.5 and d[1]['duck']==0.6, d[1]
assert [g['id'] for g,_ in miss]==[5] and miss[0][1]=='music/sfx/ding.mp3', miss" \
  && ok "brand bật → Flash=whoosh, TitlePop=pop, sfx:null tắt riêng, thiếu ding.mp3 bị bỏ" || bad "resolve SFX theo brand sai"
expect_out "thiếu file tiếng music/sfx/ding.mp3" "gfx-check cảnh báo thiếu file SFX" "$VA" gfx-check thu-sheet
expect_code 0 "thiếu file SFX không chặn gfx-check" "$VA" gfx-check thu-sheet
grep -q "| whoosh.mp3 |" projects/thu-sheet/work/graphics.md && ok "graphics.md có cột Tiếng" || bad "graphics.md thiếu cột Tiếng"
"$PY" - "$PLUGIN" <<'PYEOF' && ok "render.prepare → props có sfx_events + file SFX trong public dir" || bad "prepare thiếu SFX"
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/engine/scripts")
import render
from common import Project
pub, props = render.prepare(Project("thu-sheet"))
tl = json.load(open(props))["timeline"]
assert [e["id"] for e in tl["sfx_events"]] == [1, 2, 4], tl["sfx_events"]
assert (Path(pub) / "brand/music/sfx/whoosh.mp3").exists() and (Path(pub) / "brand/music/sfx/pop.mp3").exists()
assert "sfx" in render.LAYERS and render.LAYERS["sfx"][0] == ".m4a"
PYEOF
"$PY" -c "
import json;f='projects/thu-sheet/work/timeline.json';t=json.load(open(f));t['sfx']=None;json.dump(t,open(f,'w'),ensure_ascii=False)"
sfx "assert [e['id'] for e in ev]==[4], ev" && ok "timeline sfx: null → tắt SFX tự động cho riêng video này" || bad "timeline sfx: null không tắt"
"$PY" - "$PLUGIN" <<'PYEOF' && ok "HUONG-DAN-GHEP có lớp 5-hieu-ung-am-thanh.m4a" || bad "HUONG-DAN-GHEP thiếu lớp SFX"
import sys
sys.path.insert(0, sys.argv[1] + "/engine/scripts")
import export
g = export.GUIDE.format(dur=6, broll_note="", music_note="", sfx_note=" (3 tiếng)")
assert "5-hieu-ung-am-thanh.m4a" in g and "(3 tiếng)" in g
PYEOF

echo "■ Hiệu ứng dạng file (fx-import / sfx-split / asset) — không dựng"
mkdir -p "$T/fxsrc/Kẻ line" "$T/fxsrc/Transitions fire"
# kẻ line giả: nền trong suốt, vạch trắng dài dần trong 1s rồi đứng yên tới 3s
"$FF" -v error -y -f lavfi -i "color=black:s=320x180:d=3:r=10,format=rgba" -vf "geq=r=255:g=255:b=255:a='if(between(Y,85,88)*lte(X,20+min(T,1)*260),255,0)'" -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le "$T/fxsrc/Kẻ line/01-1.mov"
cp "$T/fxsrc/Kẻ line/01-1.mov" "$T/fxsrc/Kẻ line/01-2.mov"
"$FF" -v error -y -f lavfi -i "color=black:s=216x384:d=1" -vf "drawbox=x='t*200':y=0:w=60:h=384:color=orange:t=fill" "$T/fxsrc/Transitions fire/Film 01.mp4"
(cd "$T/fxsrc" && zip -qr "$T/fx.zip" .)
expect_out "2 mới, 1 bản trùng" "fx-import đọc .zip: 1 line + 1 film, bỏ bản trùng hình" "$VA" fx-import "$T/fx.zip" --brand demo
"$PY" -c "
import json;i=json.load(open('brand-kit/demo/do-hoa-dong/index.json'))
a,b=i['ke-line/01-1'],i['ke-line/01-2'];l,al,real=(a,b,'ke-line/01-1') if 'kind' in a else (b,a,'ke-line/01-2');f=i['transitions-fire/film-01']
assert l['kind']=='line' and l['file'].endswith('.webm') and 0.8<=l['in']<=1.3 and l['box'][2]-l['box'][0]>0.6, l
assert al=={'alias':real}, al
assert f['kind']=='film' and f['blend']=='screen', f" && ok "index.json: đo đoạn vẽ vào + khung bao, film = screen, alias bản trùng" || bad "index.json sai"
[ -f brand-kit/demo/do-hoa-dong/_preview-ke-line.jpg ] && ok "có ảnh xem nhanh nhóm kẻ line" || bad "thiếu _preview-ke-line.jpg"
expect_out "0 mới, 0 bản trùng hình (ghi alias), 3 đã có" "fx-import lần 2 bỏ qua file đã có" "$VA" fx-import "$T/fx.zip" --brand demo
"$PY" - "$PLUGIN" <<'PYEOF' && ok "resolve_assets: id/alias → file brand, tự chọn, mẫu sai bị bỏ" || bad "resolve_assets sai"
import sys
sys.path.insert(0, sys.argv[1] + "/engine/scripts")
from common import load_brand
from fx_assets import resolve_assets
b = load_brand("demo")
import json
idx = json.load(open("brand-kit/demo/do-hoa-dong/index.json"))
alias = next(k for k, v in idx.items() if "alias" in v)
gs = [{"id": 1, "type": "LineCallout", "props": {"asset": alias}}, {"id": 2, "type": "FilmBurn", "props": {}},
      {"id": 3, "type": "LineCallout", "props": {"asset": "khong-co"}}, {"id": 4, "type": "Flash", "props": {}}]
keep, files, err = resolve_assets(gs, b)
assert [g["id"] for g in keep] == [1, 2, 4], keep
assert keep[0]["props"]["_asset"]["id"] == idx[alias]["alias"] and keep[0]["props"]["_asset"]["file"].startswith("brand/do-hoa-dong/")
assert files[0].startswith("do-hoa-dong/ke-line/01-") and files[1] == "do-hoa-dong/transitions-fire/film-01.mp4", files
assert err[0][0]["id"] == 3
PYEOF
"$FF" -v error -y -f lavfi -i "sine=f=600:d=0.3" -f lavfi -i "anullsrc=d=0.5" -f lavfi -i "sine=f=900:d=0.4" -filter_complex "[0][1][2]concat=n=3:v=0:a=1" "$T/tong-hop.m4a"
expect_out "| 2 |" "sfx-split --dry tìm được 2 tiếng theo khoảng lặng" "$VA" sfx-split "$T/tong-hop.m4a" --brand demo --dry
expect_code 0 "sfx-split --names cắt thành file" "$VA" sfx-split "$T/tong-hop.m4a" --brand demo --names "beep-thap,beep-cao"
[ -f brand-kit/demo/music/sfx/beep-thap.mp3 ] && [ -f brand-kit/demo/music/sfx/beep-cao.mp3 ] && ok "có beep-thap.mp3 + beep-cao.mp3" || bad "sfx-split không ra file"
expect_out "đã có — giữ nguyên" "sfx-split không ghi đè file đã có" "$VA" sfx-split "$T/tong-hop.m4a" --brand demo --cuts "0 0.8" --names "beep-thap,moi"

echo "■ Lọc source"
SRC="$T/src lộn xộn"; mkdir -p "$SRC/ngay 1" "$SRC/_bo-qua"
"$FF" -v error -y -f lavfi -i "testsrc2=s=360x640:d=2" -c:v libx264 -preset ultrafast "$SRC/ngay 1/a.mp4"
"$FF" -v error -y -f lavfi -i "mandelbrot=s=640x360:end_pts=2" -t 2 -c:v libx264 -preset ultrafast "$SRC/b.mp4"
cp "$SRC/ngay 1/a.mp4" "$SRC/a ban sao.mp4"
"$FF" -v error -y -f lavfi -i "color=c=0x050505:s=360x640:d=2" -c:v libx264 -preset ultrafast "$SRC/toi.mp4"
"$FF" -v error -y -f lavfi -i "sine=f=440:d=1" "$SRC/nhac.mp3"
cp "$SRC/b.mp4" "$SRC/_bo-qua/"
expect_out "5 file: 4 video, 0 ảnh, 1 âm thanh" "quét bỏ qua thư mục _ , đếm đúng loại" "$VA" loc-source quet "$SRC" --ten thu
"$PY" -c "
import json;m=json.load(open('loc-source/thu/manifest.json'));by={i['file']:i for i in m['items']}
assert 'trùng' in ' '.join(by['a ban sao.mp4']['canh_bao']) or 'trùng' in ' '.join(by['ngay 1/a.mp4']['canh_bao']), by
assert 'tối' in by['toi.mp4']['canh_bao'] and not by['b.mp4']['canh_bao'], by
assert by['nhac.mp3']['nhom']=='Âm thanh' and len(m['luoi'])==1" && ok "cảnh báo trùng/tối đúng, âm thanh tự vào nhóm, có lưới" || bad "cảnh báo/lưới sai"
expect_out "1 lưới chưa phân loại" "luoi liệt kê lưới còn lại" "$VA" loc-source luoi thu
expect_code 1 "xep chặn khi chưa xong" "$VA" loc-source xep thu --dich "$T/da-loc"
echo '[{"so":1,"nhom":"Cảnh A"},{"so":2,"nhom":"Cảnh B","tags":["x"]},{"so":3,"nhom":"Cảnh A","mo_ta":"bản sao","loai_bo":"trùng #1"},{"so":5,"nhom":"Cảnh A","loai_bo":"tối"}]' > "$T/kq.json"
expect_out "Còn 0 chưa phân loại" "ghi kết quả" "$VA" loc-source ghi thu "$T/kq.json"
expect_code 0 "xếp thư mục (bản ảo)" "$VA" loc-source xep thu --dich "$T/da-loc"
[ -f "$T/da-loc/00 Cần xem lại/a.mp4" ] && [ -f "$T/da-loc/01 Cảnh A/a ban sao.mp4" ] && [ -f "$T/da-loc/02 Cảnh B/b.mp4" ] && [ -f "$T/da-loc/02 Cảnh B/_mo-ta.json" ] \
  && [ -f "$SRC/b.mp4" ] && ok "đúng thư mục, có _mo-ta.json, gốc còn nguyên" || bad "xếp sai"
expect_code 0 "đưa nhóm vào B-roll brand" "$VA" loc-source broll thu --brand demo --nhom "Cảnh B"
"$PY" -c "import json;c=json.load(open('brand-kit/demo/broll/_mo-ta.json'));assert c['b.mp4']['tags']==['x'] and 'toi.mp4' not in c" \
  && ok "B-roll kèm mô tả, bỏ clip loại" || bad "B-roll sai"

echo "■ Phong cách chân thật (va style chan-that)"
cd "$T/st" || exit 1
expect_out "chan-that" "va style list có chan-that" "$VA" style list
expect_code 0 "áp chan-that cho dự án" "$VA" style thu-sheet chan-that
"$PY" - "$PLUGIN" <<'PYEOF' && ok "timeline: phụ đề trơn, tắt zoom, chỉ pop, không nhạc; render.resolve dùng đúng" || bad "áp phong cách sai"
import json, sys
sys.path.insert(0, sys.argv[1] + "/engine/scripts")
from common import Project
import render as R
p = Project("thu-sheet"); tl = p.read_json("work/timeline.json")
assert p.meta["style_preset"] == "chan-that" and tl["style_preset"] == "chan-that"
assert tl["captions"]["override"]["style"] == "plain" and tl["captions"]["override"]["uppercase"] is False, tl["captions"]
assert tl["zoom"]["intensity"] == 0 and tl["music"] is None
assert set(tl["sfx"]["map"].values()) == {"pop.mp3"} and tl["sfx"]["volume"] <= 0.35, tl["sfx"]
rtl, rb, _ = R.resolve(p, tl)
assert rb["zoom"]["intensity"] == 0 and rb["captions"]["style"] == "plain" and rb["captions"]["animation"] == "fade", (rb["zoom"], rb["captions"])
assert all(e["file"].endswith("pop.mp3") for e in rtl["sfx_events"]), rtl["sfx_events"]
from styles import load_style, cut_overrides
c = cut_overrides(load_style("chan-that"))
assert c["silence_max"] == 0.7 and c["pad"] == 0.15 and "ờ" not in c["fillers"] and "ừm" in c["fillers"], c
PYEOF
"$PY" - "$PLUGIN" <<'PYEOF' && ok "va qa: không ép thêm hiệu ứng, báo + tự bỏ chuyển cảnh kiểu template" || bad "qa phong cách sai"
import json, sys
sys.path.insert(0, sys.argv[1] + "/engine/scripts")
from common import Project
import qa
p = Project("thu-sheet"); tl = p.read_json("work/timeline.json")
score, issues, rtl = qa.check(p, tl)
codes = {i["code"] for i in issues}
assert "pc-chuyen-canh" in codes and not codes & {"mo-dau", "doan-trong"}, codes
done = qa.fix(p, tl, issues, rtl)
assert not any(g["type"] == "Flash" for g in tl["graphics"]) and any("kiểu template" in d for d in done), (done, tl["graphics"])
assert sum("kiểu template" in d for d in done) == 1, done
PYEOF
"$PY" - "$PLUGIN" <<'PYEOF' && ok "gfx-suggest theo phong cách: không quá giới hạn, không loại bị cấm" || bad "gfx-suggest vượt giới hạn phong cách"
import sys
sys.path.insert(0, sys.argv[1] + "/engine/scripts")
from common import Project
from styles import load_style
import roles
p = Project("thu-sheet"); tl = p.read_json("work/timeline.json")
st = load_style("chan-that")
picked, _ = roles.suggest({**tl, "graphics": []}, p.brand, "nhieu", None, st)
assert len(picked) <= st["gioi_han"]["do_hoa"], len(picked)
assert not any(c["main"][0] in st["cam_do_hoa"] for c in picked), [c["main"][0] for c in picked]
PYEOF
expect_code 0 "bỏ phong cách" "$VA" style thu-sheet --bo
"$PY" -c "import json;t=json.load(open('projects/thu-sheet/work/timeline.json'));m=json.load(open('projects/thu-sheet/project.json'));assert 'zoom' not in t and 'style_preset' not in t and 'style_preset' not in m" \
  && ok "--bo trả về theo brand" || bad "--bo còn sót"
expect_out "VD-" "va new --style chan-that ghi phong cách" "$VA" new thu-chan-that --brand demo --style chan-that
"$PY" -c "import json;assert json.load(open('projects/thu-chan-that/project.json'))['style_preset']=='chan-that'" \
  && ok "project.json có style_preset" || bad "va new không ghi style_preset"

echo "■ Biên lai · biến thể hook · trước/sau · học phong cách (1.14)"
cd "$T/st" || exit 1
expect_code 0 "tạo dự án thử hook" "$VA" new thu-hook --brand demo
"$FF" -v error -y -f lavfi -i "testsrc2=s=216x384:d=16:r=30" -f lavfi -i "sine=f=220:d=16" -shortest projects/thu-hook/input/raw.mp4
"$PY" - <<'PYEOF'
import json
S = ["Hôm nay mình chia sẻ cách làm video.", "Bạn có biết 90% người dựng tay mất cả ngày không?",
     "Mình sẽ đi từng bước một.", "Đầu tiên là cắt vấp.", "Sau đó thêm phụ đề cho rõ.", "Theo dõi để xem phần sau nhé."]
segs, i, t = [], 0, 0.3
for s in S:
    ws = []
    for w in s.split():
        ws.append({"i": i, "w": w, "start": round(t, 2), "end": round(t + 0.3, 2), "p": 0.9}); i += 1; t += 0.33
    segs.append({"start": ws[0]["start"], "end": ws[-1]["end"], "text": s, "words": ws}); t += 0.9
json.dump({"duration": 16.0, "language": "vi", "segments": segs}, open("projects/thu-hook/work/transcript.json", "w"), ensure_ascii=False)
PYEOF
expect_code 0 "cut-plan + apply-cuts + captions" bash -c "'$VA' cut-plan thu-hook && '$VA' apply-cuts thu-hook && '$VA' captions thu-hook"
expect_out "90%" "hook --de-xuat chấm câu hỏi có con số" "$VA" hook thu-hook --de-xuat
N=$("$PY" -c "import json;print(next(c['so'] for c in json.load(open('projects/thu-hook/work/hook-de-xuat.json')) if '90%' in c['text']))")
expect_code 0 "hook --tao" "$VA" hook thu-hook --tao "$N"
"$PY" - <<'PYEOF' && ok "biến thể: câu hook ở giây 0, không lặp, dài bằng bản gốc, lời theo thứ tự" || bad "biến thể hook sai"
import json
a = json.load(open("projects/thu-hook/work/timeline.json")); b = json.load(open("projects/thu-hook-hook-1/work/timeline.json"))
assert abs(a["duration"] - b["duration"]) < 0.05, (a["duration"], b["duration"])
assert b["words"][0]["w"] == "Bạn" and b["clips"][0].get("hook"), b["words"][:3]
assert sum(w["w"] == "90%" for w in b["words"]) == 1
assert all(x["start"] <= y["start"] for x, y in zip(b["words"], b["words"][1:]))
m = json.load(open("projects/thu-hook-hook-1/project.json")); assert m["goc"] == "thu-hook" and m["video_id"].endswith("-H1")
PYEOF
"$FF" -v error -y -f lavfi -i "color=0x223344:s=216x384:d=6:r=30" -f lavfi -i "sine=f=330:d=6" -shortest projects/thu-hook/output/final-preview.mp4
expect_code 0 "so-sanh canh" "$VA" so-sanh thu-hook --giay 3 --tieu-de "Trước và sau"
expect_code 0 "so-sanh noi" "$VA" so-sanh thu-hook --kieu noi --giay 4 --giay-truoc 1.5
"$PY" - "$PLUGIN" <<'PYEOF' && ok "so-sanh: 1080×1920, đúng độ dài" || bad "so-sanh sai khung/độ dài"
import sys; sys.path.insert(0, sys.argv[1] + "/engine/scripts")
from common import probe
a = probe("projects/thu-hook/output/so-sanh-canh.mp4"); b = probe("projects/thu-hook/output/so-sanh-noi.mp4")
assert (a["width"], a["height"]) == (1080, 1920) and abs(a["duration"] - 3) < 0.3, a
assert abs(b["duration"] - 4) < 0.4 and b["has_audio"], b
PYEOF
expect_out "Áp cắt" "bien-lai có thời gian từng bước" "$VA" bien-lai thu-hook --khong-token
[ -f projects/thu-hook/output/bien-lai.md ] && grep -q '"lenh": "hook"' projects/thu-hook/work/thoi-gian.jsonl \
  && ok "thoi-gian.jsonl ghi cả lệnh hook" || bad "thiếu nhật ký thời gian"
"$PY" - "$PLUGIN" <<'PYEOF' && ok "bien-lai đếm token từ nhật ký Claude giả, khớp đúng tên dự án" || bad "đếm token sai"
import json, os, sys, tempfile
sys.path.insert(0, sys.argv[1] + "/engine/scripts")
d = tempfile.mkdtemp(); os.makedirs(d + "/projects/x")
L = [{"type": "user", "timestamp": "2030-01-01T00:00:00Z", "message": {"content": "va autopilot thu-hook"}},
     {"type": "assistant", "timestamp": "2030-01-01T00:00:05Z", "message": {"id": "m1", "usage": {"input_tokens": 10, "output_tokens": 100, "cache_read_input_tokens": 1000, "cache_creation_input_tokens": 50}}},
     {"type": "assistant", "timestamp": "2030-01-01T00:00:05Z", "message": {"id": "m1", "usage": {"input_tokens": 10, "output_tokens": 100}}},
     {"type": "user", "timestamp": "2030-01-01T00:01:00Z", "message": {"content": "xong thu-hook"}},
     {"type": "assistant", "timestamp": "2030-01-01T05:00:00Z", "message": {"id": "m2", "usage": {"input_tokens": 9, "output_tokens": 999}}}]
open(d + "/projects/x/s.jsonl", "w").write("\n".join(json.dumps(x) for x in L))
open(d + "/projects/x/khac.jsonl", "w").write(json.dumps({"type": "user", "timestamp": "2030-01-01T00:00:00Z", "message": {"content": "thu-hook-hook-1"}}))
os.environ["CLAUDE_CONFIG_DIR"] = d
from datetime import datetime
import bien_lai
t = bien_lai.token_estimate("thu-hook", datetime(2020, 1, 1))
assert t["ra"] == 100 and t["doc_cache"] == 1000 and t["tin_nhan"] == 1 and t["phien"] == 1, t
PYEOF
"$FF" -v error -y -f lavfi -i "testsrc2=s=216x384:d=4:r=30" -f lavfi -i "color=red:s=216x384:d=4:r=30" -filter_complex "[0:v][1:v]concat=n=2:v=1[v]" -map "[v]" mau1.mp4
cp mau1.mp4 mau2.mp4
expect_code 0 "style-hoc phan-tich (không chép lời)" "$VA" style-hoc phan-tich gu-thu mau1.mp4 mau2.mp4 --brand demo --ten "Gu thử" --khong-chep-loi
[ -f brand-kit/demo/styles/gu-thu/ref-1/contact.png ] && [ -f brand-kit/demo/styles/gu-thu/phan-tich.md ] \
  && ok "có ảnh + phan-tich.md cho Claude xem" || bad "thiếu ảnh phân tích"
expect_code 1 "va style từ chối bản nháp còn can_dien" "$VA" style thu-hook gu-thu
expect_code 1 "style-hoc kiem báo còn can_dien" "$VA" style-hoc kiem gu-thu
"$PY" - <<'PYEOF'
import json
f = "brand-kit/demo/styles/gu-thu.json"; st = json.load(open(f))
st.pop("can_dien"); st["captions_override"].update({"style": "highlight-color", "y": 0.5, "uppercase": False})
st.update({"do_hoa_moi_phut": 2, "muc_do": "it", "audio": {"music": 0.6}}); st.pop("music", None)
json.dump(st, open(f, "w"), ensure_ascii=False)
PYEOF
expect_code 0 "style-hoc kiem hợp lệ" "$VA" style-hoc kiem gu-thu
expect_out "gu-thu" "va style list có phong cách học được" "$VA" style list
expect_code 0 "áp phong cách học được" "$VA" style thu-hook gu-thu
"$PY" - "$PLUGIN" <<'PYEOF' && ok "phong cách học được: phụ đề, âm lượng nhạc, trần đồ hoạ theo phút" || bad "áp phong cách học được sai"
import json, sys
sys.path.insert(0, sys.argv[1] + "/engine/scripts")
from common import Project
from styles import load_style
import roles
p = Project("thu-hook"); tl = p.read_json("work/timeline.json")
assert tl["style_preset"] == "gu-thu" and tl["captions"]["override"]["style"] == "highlight-color" and tl["audio"]["music"] == 0.6, tl.get("audio")
st = load_style("gu-thu")
picked, _ = roles.suggest({**tl, "graphics": []}, p.brand, "nhieu", None, st)
assert len(picked) <= max(1, round(2 * tl["duration"] / 60)), len(picked)
PYEOF

"$PY" - "$PLUGIN" <<'PYEOF' && ok "va qa có phong cách + quét mặt + chữ có vị trí: không lỗi (1.13 từng hỏng)" || bad "qa lỗi khi có phong cách và faces"
import json, sys
sys.path.insert(0, sys.argv[1] + "/engine/scripts")
from common import Project
import qa, timeline_v2 as T
p = Project("thu-hook"); tl = p.read_json("work/timeline.json")
tl["graphics"] = [{"id": 1, "type": "TitlePop", "word_from": 2, "duration": 2, "props": {"text": "thử", "y": 0.4}, "by": "ai"}]
T.save(p.work, tl)
json.dump({"step": 0.5, "items": [{"t": x / 2, "x": 0.3, "y": 0.2, "w": 0.4, "h": 0.4} for x in range(32)]}, open("projects/thu-hook/work/faces.json", "w"))
score, issues, rtl = qa.check(p, p.read_json("work/timeline.json"))
assert isinstance(score, int)
PYEOF

echo "■ Cấu trúc 10 nhóm skill (1.15)"
for d in references/video-samples references/script-formulas references/formulas assets/effects; do
  [ -d "$T/st/$d" ] && ok "studio có $d" || bad "studio thiếu $d"
done
[ -d "$T/st/projects/chua-noi/brief" ] && [ -d "$T/st/projects/chua-noi/performance" ] && ok "dự án mới có brief/ + performance/" || bad "dự án thiếu brief/ hoặc performance/"
expect_out "ti-le" "va render có tuỳ chọn --ti-le" "$VA" render --help
for s in setup video-research script-analysis edit-analysis edit-technique video-script source-analysis video-storyboard video-edit video-repurpose video-performance; do
  f="$PLUGIN/skills/$s/SKILL.md"
  head -4 "$f" 2>/dev/null | grep -q "^name: $s$" && ok "skill $s có SKILL.md đúng tên" || bad "skill $s thiếu/sai SKILL.md"
done
[ "$(ls -d "$PLUGIN"/skills/*/ | wc -l | tr -d ' ')" = 11 ] && ok "đúng 11 skill" || bad "số skill khác 11"
"$PY" - "$PLUGIN" <<'PYEOF' && ok "link file chức năng trong SKILL.md đều tồn tại, không còn tên skill cũ" || bad "link hỏng hoặc còn tên skill cũ"
import re, sys
from pathlib import Path
root = Path(sys.argv[1]) / "skills"
old = r"(/video-edit:|skill \*\*|\*\*)(edit-video|cut-stumbles|captions|broll|motion|export|tu-lai|promo|video-dai|bien-the|carousel|loc-source|storyboard|hoc-style|nghien-cuu|phan-tich-kich-ban|ky-thuat-moi|kich-ban|danh-gia|brand-setup|drive|sheet)(\*\*|\b)"
for f in root.rglob("*.md"):
    t = f.read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([\w.-]+\.md)\)", t):
        assert (f.parent / link).exists(), (f, link)
    assert not re.search(old, t), (f, re.search(old, t).group(0))
    if f.name == "SKILL.md":
        assert re.search(r"^name: " + f.parent.name + "$", t, re.M), f
PYEOF

cd "$PLUGIN" && rm -rf "$T"
echo
echo "Kết quả: $PASS đạt, $FAIL lỗi"
[ "$FAIL" = 0 ]
