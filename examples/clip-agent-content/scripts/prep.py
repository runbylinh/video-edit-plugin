import numpy as np, subprocess, json, os
S=os.environ.get("CLIP_WORK","work")  # thư mục làm việc (bw3.json, rm/keep.json…)
SC=os.environ.get("CLIP_MAN_HINH","source-man-hinh.mp4")  # video quay màn hình
keep=json.load(open(S+"/rm/keep.json")); joins=keep["starts"][1:]
def load(f,ss,d):
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-t",str(d),"-i",f,"-map","0:a:0","-ac","1","-ar","8000","-f","f32le","-"],capture_output=True)
    return np.frombuffer(r.stdout,dtype=np.float32)
def env(x):
    x=np.abs(x); n=len(x)//80*80; return x[:n].reshape(-1,80).mean(1)   # 100Hz
base=env(load(S+"/rm/public/base.mp4",0,200))
clusters=[(6480,6620),(6690,6790),(7100,7180),(7180,7340),(7340,7380),(7440,7480),(7510,7570)]
cl=[(a,env(load(SC,a,b-a))) for a,b in clusters]
def best(ps,pe):
    a=base[int(ps*100):int(pe*100)]
    if len(a)<30: return None
    a=(a-a.mean()); na=np.linalg.norm(a)+1e-9
    res=(-1,0)
    for c0,e in cl:
        if len(e)<=len(a): continue
        # normalized cross-corr
        num=np.correlate(e,a,"valid")  # sum(e*a) (a zero-mean so e mean cancels)
        cs=np.concatenate([[0],np.cumsum(e)]); cs2=np.concatenate([[0],np.cumsum(e*e)])
        n=len(a); s1=cs[n:]-cs[:-n]; s2=cs2[n:]-cs2[:-n]
        var=np.maximum(s2-s1*s1/n,1e-9)
        r=num/(na*np.sqrt(var))
        i=int(np.argmax(r))
        if r[i]>res[0]: res=(float(r[i]),c0+i/100.0)
    return res

SEGS=[(0,1925.45),(6.85,1943.9),(11.35,1524.0),(14.25,1533.3),(16.55,1536.15),(28.3,1551.8),(34.0,908.45),(39.95,914.7),(45.85,948.9),(48.65,978.2),(55.45,990.9),(61.05,1580.7),(65.85,1588.6),(70.85,1601.78),(72.47,1604.8),(75.87,1720.0),(81.07,1858.9),(82.97,1862.0),(87.27,1105.4),(94.87,1144.1),(103.07,1158.5),(109.57,1754.5)]
K=keep["keep"]; ST=keep["starts"]
def v2_of(t):
    for i in range(len(K)):
        if ST[i]-1e-6<=t<(ST[i+1] if i+1<len(ST) else 1e9): return K[i][0]+(t-ST[i])
def base_of(v):
    for i,(a,b) in enumerate(K):
        if a-1e-6<=v<=b+1e-6: return ST[i]+(v-a)
    return None
INS=json.load(open(S+"/rm/ins.json")); TT=INS["T"]; DD=INS["D"]
joins=set(round(j+DD,3) if j>=TT else j for j in ST[1:])
joins|={TT,round(TT+DD,3)}
for v,_ in SEGS[1:]:
    b=base_of(v)
    if b is not None: joins.add(round(b+(DD if b>=TT else 0),3))
joins=sorted(joins)
def expected(a):
    if a>=TT+DD-1e-6: a=a-DD
    v=v2_of(a+0.001); seg=[x for x in SEGS if x[0]<=v+1e-6][-1]
    return seg[1]+(v-seg[0])+5603.36
def refine(a,b,exp):
    if b-a<1.2: return exp,None
    x=base[int(a*100):int(b*100)]; x=x-x.mean(); nx=np.linalg.norm(x)+1e-9
    c0=exp-0.7; n=len(x)
    e=env(load(SC,c0,(b-a)+1.6))
    if len(e)<=n: return exp,None
    num=np.correlate(e,x,"valid"); cs=np.concatenate([[0],np.cumsum(e)]); cs2=np.concatenate([[0],np.cumsum(e*e)])
    s1=cs[n:]-cs[:-n]; s2=cs2[n:]-cs2[:-n]; r=num/(nx*np.sqrt(np.maximum(s2-s1*s1/n,1e-9)))
    i=int(np.argmax(r)); t=c0+i/100.0
    return (t,float(r[i])) if r[i]>0.6 and abs(t-exp)<0.7 else (exp,float(r[i]))
items=json.load(open(S+"/rm/items.json"))
for it in items:
    s,e=it["start"],it["end"]
    cuts=[s]+[j for j in joins if s+0.05<j<e-0.05]+[e]
    it["pieces"]=[]
    for a,b in zip(cuts,cuts[1:]):
        exp=expected(a); t,c=refine(a,b,exp)
        it["pieces"].append({"a":round(a,3),"b":round(b,3),"sc":round(t,3),"exp":round(exp,3),"corr":(round(c,2) if c is not None else None)})
    print(it["id"],[(p["a"],p["b"],p["sc"],round(p["sc"]-p["exp"],2),p["corr"]) for p in it["pieces"]],flush=True)
    args=["ffmpeg","-v","error","-y"]; fc=[]
    for k,p in enumerate(it["pieces"]):
        d=p["b"]-p["a"]
        args+=["-ss",f"{p['sc']:.3f}","-t",f"{d+0.05:.3f}","-i",SC]
        fc.append(f"[{k}:v]trim=0:{d:.3f},setpts=PTS-STARTPTS,fps=30,scale=1920:1080[v{k}]")
    fc.append("".join(f"[v{k}]" for k in range(len(it['pieces'])))+f"concat=n={len(it['pieces'])}:v=1:a=0[o]")
    args+=["-filter_complex",";".join(fc),"-map","[o]","-c:v","libx264","-preset","fast","-crf","20","-pix_fmt","yuv420p",f"{S}/rm/public/strip_{it['id']}.mp4"]
    subprocess.run(args,check=True)
json.dump(items,open(S+"/rm/items_out.json","w"))
print("DONE",flush=True)
