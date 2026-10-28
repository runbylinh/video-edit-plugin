import subprocess, json
S="/private/tmp/claude-501/-Users-tranthuylinh-Claude-Code/3f8dbaec-30dc-4126-b542-ac2aab79ac54/scratchpad"
SC=S+"/screen.mp4"
P=[(7706.28,7707.52),(7708.62,7712.55),(7712.74,7714.48),(7716.80,7718.46)]
D=sum(b-a for a,b in P)
# 1) video màn hình ghép các mảnh (cho thẻ trong clip)
args=["ffmpeg","-v","error","-y"]; fc=[]
for k,(a,b) in enumerate(P):
    args+=["-ss",f"{a:.3f}","-t",f"{b-a+0.05:.3f}","-i",SC]
    fc.append(f"[{k}:v]trim=0:{b-a:.3f},setpts=PTS-STARTPTS,fps=30,scale=1920:1080[v{k}]")
fc.append("".join(f"[v{k}]" for k in range(len(P)))+f"concat=n={len(P)}:v=1:a=0[o]")
args+=["-filter_complex",";".join(fc),"-map","[o]","-c:v","libx264","-preset","fast","-crf","20","-pix_fmt","yuv420p",S+"/rm/public/strip_res.mp4"]
subprocess.run(args,check=True)
# 2) đoạn chèn: nền đen + tiếng của chị từ file màn hình (+2.6 dB cho bằng mic DJI)
args=["ffmpeg","-v","error","-y","-f","lavfi","-i",f"color=c=black:s=1080x1920:r=30:d={D:.3f}"]; fc=[]
for k,(a,b) in enumerate(P):
    args+=["-ss",f"{a:.3f}","-t",f"{b-a:.3f}","-i",SC]
    d=b-a
    fc.append(f"[{k+1}:a]aresample=48000,volume=2.6dB,afade=t=in:d=0.02,afade=t=out:st={d-0.02:.3f}:d=0.02,asetpts=PTS-STARTPTS[a{k}]")
fc.append("".join(f"[a{k}]" for k in range(len(P)))+f"concat=n={len(P)}:v=0:a=1[a]")
args+=["-filter_complex",";".join(fc),"-map","0:v","-map","[a]","-c:v","libx264","-preset","fast","-crf","16","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-t",f"{D:.3f}",S+"/ins.mp4"]
subprocess.run(args,check=True)
# 3) base mới = base[0,T] + chèn + base[T,hết]
T=60.36
BASE=S+"/base_pre_insert.mp4"
fc=(f"[0:v]trim=0:{T},setpts=PTS-STARTPTS[v0];[0:a]atrim=0:{T},asetpts=PTS-STARTPTS[a0];"
    f"[0:v]trim={T},setpts=PTS-STARTPTS[v2];[0:a]atrim={T},asetpts=PTS-STARTPTS[a2];"
    f"[1:v]setpts=PTS-STARTPTS[v1];[1:a]asetpts=PTS-STARTPTS[a1];"
    "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]")
subprocess.run(["ffmpeg","-v","error","-y","-i",BASE,"-i",S+"/ins.mp4","-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-preset","fast","-crf","16","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","-ar","48000",S+"/rm/public/base.mp4"],check=True)
json.dump({"T":T,"D":D},open(S+"/rm/ins.json","w"))
print("DONE",D)
