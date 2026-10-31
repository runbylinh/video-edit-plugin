import sys, json, re
sys.path.insert(0,"/Users/tranthuylinh/.claude/plugins/cache/rbl-tools/video-edit/1.3.0/engine/scripts")
import build_captions as bc
S="/private/tmp/claude-501/-Users-tranthuylinh-Claude-Code/3f8dbaec-30dc-4126-b542-ac2aab79ac54/scratchpad"
raw=[r for r in json.load(open(S+"/bw3.json")) if r["s"]<91.12]
FIX={"cloth":"Claude","ạt":"ads","prom":"prompt","Cạch":"Gạch","cải":"cài","Ta":"Chúng ta","cốt":"Code","web":"quét","biểu":"build","quát":"Claude","quá":"Claude","Auto":"auto","google":"Google","drive":"Drive","sheet":"Sheet","facebook":"Facebook","tiktok":"TikTok","meta":"Meta"}
PROPER={"Claude","Content","Agent","Meta","Research","Strategy","Fanpage","Linh","Google","Drive","TikTok","Sheet","Facebook","Code","auto","Write","Calendar"}
words=[];i=0;k=0;prev_seg=None
while k<len(raw):
    w=raw[k]; t=w["w"]
    if t=="call" and k+1<len(raw) and raw[k+1]["w"].lower().startswith("result"):
        words.append({"i":i,"w":"research"+("," if raw[k+1]["w"].endswith(",") else ""),"start":w["s"],"end":raw[k+1]["e"],"seg":w["seg"]}); i+=1; k+=2; continue
    core=re.sub(r"[,.?!]+$","",t); tail=t[len(core):]
    words.append({"i":i,"w":FIX.get(core,core)+tail,"start":w["s"],"end":w["e"],"seg":w["seg"],"cap":core[:1].isupper() and FIX.get(core,core) not in PROPER}); i+=1; k+=1
words=[w for w in words if w["w"].strip()]
for n in range(len(words)-1):
    if words[n]["w"]=='thủ' and 57.5<words[n]["start"]<58.3 and words[n+1]["start"]-words[n]["end"]>1.2:
        sg=words[n]["seg"]; words[n+1:n+1]=[{'i':0,'w':'ghi','start':58.5,'end':58.8,'seg':sg,'cap':False},{'i':0,'w':'research,','start':58.85,'end':59.4,'seg':sg,'cap':False},{'i':0,'w':'đẩy','start':59.5,'end':59.85,'seg':sg,'cap':False}]
        break
for n,w in enumerate(words): w['i']=n
for n in range(len(words)-2):
    if words[n]["w"].lower()=='các' and words[n+1]["w"].lower()=='chị' and words[n+2]["w"].lower()=='nhìn': words[n+1]["w"]='anh chị'

MAXC=24
pages=[]
chunks=[];cur=[]
for n,w in enumerate(words):
    if cur and (w["seg"]!=cur[-1]["seg"] or (w.get("cap") and n>0) or w["start"]-cur[-1]["end"]>=0.45): chunks.append(cur);cur=[]
    cur.append(w)
if cur: chunks.append(cur)
for ch in chunks:
    ch[0]["w"]=ch[0]["w"][0].upper()+ch[0]["w"][1:]          # đầu câu viết hoa
    for pg in bc.split_even(bc.compound_units(ch),MAXC,1):
        flat=[w for u in pg for w in u]
        pages.append({"start":flat[0]["start"],"end":flat[-1]["end"],"lines":[[ {k:v for k,v in w.items() if k in("i","w","start","end")} for w in flat]]})
for a,b in zip(pages,pages[1:]):
    a["end"]=b["start"] if b["start"]-a["end"]<0.6 else a["end"]+0.25
pages[-1]["end"]+=0.4
json.dump({"pages":pages},open(S+"/rm/caps.json","w"),ensure_ascii=False)
print(len(pages), max(len(" ".join(w['w'] for w in p['lines'][0])) for p in pages))
for p in pages: print(f"{p['start']:.1f}-{p['end']:.1f}  "+" ".join(w['w'] for w in p['lines'][0]))
