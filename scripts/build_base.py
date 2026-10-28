import subprocess, json
S="/private/tmp/claude-501/-Users-tranthuylinh-Claude-Code/3f8dbaec-30dc-4126-b542-ac2aab79ac54/scratchpad"
V2="/Users/tranthuylinh/Claude/Code/clip-agent-content/clip-agent-content-ghep-tho-v2.mp4"
rem=[(11.20,34.0),(14.45,16.30),(19.35,23.15),(35.62,37.05),(42.55,43.35),(45.85,46.40),(61.00,61.45),(67.27,67.55),(70.99,71.22),(75.66,75.935),(83.25,83.45),(90.05,91.75),(96.83,97.43),(99.42,103.55),(109.81,110.28),(114.60,114.88)]
rem.sort(); m=[]
for a,b in rem:
    if m and a<=m[-1][1]: m[-1]=(m[-1][0],max(m[-1][1],b))
    else: m.append((a,b))
END=116.60; keep=[]; p=0.0
for a,b in m:
    if a>p: keep.append((p,a))
    p=b
keep.append((p,END))
fc=[];ins=[]
for i,(a,b) in enumerate(keep):
    d=b-a
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos[v{i}]")
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.012:.3f}:d=0.012[a{i}]")
    ins.append(f"[v{i}][a{i}]")
fc.append("".join(ins)+f"concat=n={len(keep)}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg","-v","error","-y","-i",V2,"-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-c:v","libx264","-preset","fast","-crf","16","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000",S+"/rm/public/base.mp4"],check=True)
starts=[];t=0
for a,b in keep:
    starts.append(round(t,3)); t+=b-a
json.dump({"keep":keep,"starts":starts,"dur":t},open(S+"/rm/keep.json","w"))
print(len(keep),round(t,2))
