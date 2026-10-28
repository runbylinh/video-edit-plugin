import sys, json, mlx_whisper
r=mlx_whisper.transcribe(sys.argv[1],path_or_hf_repo="mlx-community/whisper-large-v3-turbo",language="vi",word_timestamps=True,verbose=None,condition_on_previous_text=False)
out=[]
for si,s in enumerate(r["segments"]):
    for w in s.get("words",[]): out.append({"w":w["word"].strip(),"s":round(w["start"],2),"e":round(w["end"],2),"seg":si})
json.dump(out,open(sys.argv[2],"w"),ensure_ascii=False)
print(len(out),max(o["seg"] for o in out))
