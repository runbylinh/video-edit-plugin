"""Chia phụ đề 1 dòng cho style Giấy nhàu 3 vùng.
- Mỗi trang 1 dòng, trung bình ~5 chữ, tối đa ~26 ký tự; không để trang 1–3 chữ.
- Ngắt ở chỗ ngừng nói / dấu câu, không ngắt giữa từ ghép (nghiên cứu, thị trường, kết quả…).
- Tô từ khoá theo danh sách KEY (sửa cho từng video).
Dùng: python chia_phu_de.py words.json captions.json
words.json = [{"w": "chữ", "s": giây_bắt_đầu, "e": giây_kết_thúc, "br": 1 (tuỳ chọn: bắt buộc mở trang mới)}, …] (lấy từ whisper word_timestamps, đã sửa tên riêng)"""
import argparse
ap = argparse.ArgumentParser(); ap.add_argument("words"); ap.add_argument("out"); A = ap.parse_args()
import json
W=json.load(open(A.words))
PROPER={'Facebook','Threads','Google','Maps','Claude','Extension','GPT','AI','Ads','ChatGPT'}
for i,w in enumerate(W):
    c=w['w']
    if i and c[:1].isupper() and c.strip('.,?!') not in PROPER: w['w']=c[0].lower()+c[1:]
C=set(tuple(x.split()) for x in """nghiên cứu|thị trường|kết quả|doanh nghiệp|báo cáo|công khai|đối thủ|quảng cáo|thư viện|câu lệnh|thông tin|màn hình|chúng ta|anh chị|các anh|tổng hợp|thu thập|phân tích|khách hàng|so sánh|liệt kê|truy cập|tìm kiếm|thao tác|từ khóa|cơ chế|đường link|tính năng|căn bản|mong muốn|bây giờ|ví dụ|có sẵn|sơ sài|google maps|claude extension|gpt extension|cảm giác|tương tự|thậm chí|đơn giản|hiện tại|lá é|gà lá|lẩu gà|tự khắc|lượng lớn|bắt đầu|mọi người|khả năng|một số|nói chung|như vậy|nhìn thấy|đi vào|đi vô|đi quét|quét gần|gần hết|thằng gpt|facebook ads|chạy quảng|không ạ|nhỏ khi""".split('|'))
def low(w): return w['w'].strip('.,?!').lower()
n=len(W); INF=1e9
best=[INF]*(n+1); prv=[0]*(n+1); best[0]=0
for j in range(1,n+1):
    for L in range(1,8):
        i=j-L
        if i<0: break
        seg=W[i:j]; txt=' '.join(x['w'] for x in seg)
        if any(W[q].get('br') for q in range(i+1,j)): continue  # không gộp qua chỗ bắt đầu câu mới
        c=(L-5.2)**2
        if L==1: c+=60
        if L<=3: c+=14
        if L>6: c+=40
        if len(txt)>26: c+=12*(len(txt)-26)
        if j<n:
            if (low(W[j-1]),low(W[j])) in C: c+=50
            gap=W[j]['s']-W[j-1]['e']; c-=min(gap,1.0)*10
            if W[j-1]['w'].endswith(('.',',','?')): c-=6
        if seg[-1]['s']-seg[0]['s']>3.5: c+=20
        if best[i]+c<best[j]: best[j]=best[i]+c; prv[j]=i
cuts=[];j=n
while j>0: cuts.append((prv[j],j)); j=prv[j]
cuts.reverse()
KEY=['báo cáo','nguồn công khai','Facebook','Threads','Google Maps','fanpage','Claude Extension','thư viện quảng cáo','câu lệnh','chạy quảng cáo','thao tác','từ khóa','chụp màn hình','phân tích','so sánh','sơ sài','một số','quét gần hết','đường link','follow','research thị trường','tự khắc','lẩu gà lá é']
cap=[]
for i,j in cuts:
    p=W[i:j]; ws=[x['w'].rstrip(',') if k==len(p)-1 else x['w'] for k,x in enumerate(p)]; lw=[low(x) for x in p]; keys=[]
    for k in KEY:
        t=k.lower().split()
        for a in range(len(lw)-len(t)+1):
            if lw[a:a+len(t)]==t and not keys: keys=list(range(a,a+len(t)))
    cap.append({'s':p[0]['s'],'e':p[-1]['e'],'words':ws,'keys':keys})
for i in range(len(cap)-1): cap[i]['e']=min(max(cap[i]['e']+0.15,cap[i]['s']+0.7),cap[i+1]['s'])
cap[-1]['e']+=0.8
json.dump(cap,open(A.out,'w'),ensure_ascii=False)
print(len(cap),'trang · ≤3 chữ:',sum(len(c['words'])<=3 for c in cap),'· dài nhất',max(len(' '.join(c['words'])) for c in cap),'ký tự')
