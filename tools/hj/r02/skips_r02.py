# 빠른 회독 상자: 판례 상자(민트 바탕)를 쪽 그림에서 찾고, 「판례」 머리줄마다 나눈다. 36쪽 위 기출 상자(회색)는 앞 회차에서 이어짐.
import pymupdf as fitz, numpy as np, json, re
from PIL import Image
d=fitz.open('교재_r02_ocr.pdf'); W,H=595.0,841.0; r4=lambda v:round(v,4)
def runs(b,mingap,minlen):
    out=[];i=0;n=len(b)
    while i<n:
        if b[i]:
            s=i;g=0
            while i<n and g<=mingap:
                g=0 if b[i] else g+1; i+=1
            e=i-g
            if e-s>=minlen: out.append((s,e))
        i+=1
    return out
res=[]
for i in range(len(d)):
    a=np.asarray(Image.open(f'pkg/pages/r02/p{i:02d}.jpg').convert('RGB')).astype(int); Hh,Ww=a.shape[:2]
    R,G,B=a[...,0],a[...,1],a[...,2]; lum=0.3*R+0.59*G+0.11*B
    m=(G-R>=7)&(lum>215)&(lum<253)
    if i==0: m=(abs(R-G)<8)&(R-B>=1)&(R-B<=12)&(lum>200)&(lum<236)
    xa,xb=int(0.12*Ww),int(0.88*Ww)
    rows=m[:,xa:xb].mean(1)>0.3
    for s,e in runs(rows,25,60):
        cols=m[s:e].mean(0)>0.3; cr=[c for c in runs(cols,20,200)]
        x0,x1=cr[0][0],cr[-1][1]
        res.append(dict(p=i,y0=s/Hh,y1=e/Hh,x0=x0/Ww,x1=x1/Ww))
# 같은 상자인데 바탕이 끊겨 둘로 잡힌 것 합치기
res.sort(key=lambda r:(r['p'],r['y0'])); mm=[]
for r in res:
    if mm and mm[-1]['p']==r['p'] and r['y0']-mm[-1]['y1']<0.02 and abs(r['x0']-mm[-1]['x0'])<0.01: mm[-1]['y1']=r['y1']; continue
    mm.append(r)
res=mm
# 판례 머리줄로 나누기
heads={}
for i,p in enumerate(d):
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']).strip()
            if re.match(r'^판\s*례',t) : heads.setdefault(i,[]).append(l['bbox'][1]/H)
heads.setdefault(7,[]).append(0.4328)   # 43쪽 판례 3 머리줄(OCR이 「판례」를 못 읽음)
out=[]
for r in res:
    hs=sorted(y for y in heads.get(r['p'],[]) if r['y0']-0.01<y<r['y1']-0.02)
    ded=[]
    for y in hs:
        if not ded or y-ded[-1]>0.03: ded.append(y)
    cuts=[r['y0']]+[y-0.006 for y in ded if y-0.006>r['y0']+0.02]+[r['y1']]
    for a,b in zip(cuts,cuts[1:]):
        out.append(dict(p=r['p'],k='기출' if r['p']==0 else '판례',x=r4(r['x0']),y=r4(a),w=r4(r['x1']-r['x0']),h=r4(b-a)))
for k,x in enumerate(out): x['id']='k2-%02d'%(k+1)
json.dump(out,open('skips_r02.json','w'),ensure_ascii=False)
for x in out: print(x['id'],x['p']+36,x['k'],x['x'],x['y'],x['w'],x['h'])
