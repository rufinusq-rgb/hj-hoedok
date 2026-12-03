# 빠른 회독 상자: 판례 상자(민트 바탕) + 기출·사례 상자(회색 바탕). 판례 머리줄마다 나눔. (r02 skips_r02.py, r03 방식)
import pymupdf as fitz, numpy as np, json, re, sys
from PIL import Image
r4=lambda v:round(v,4); H=841.0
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
def run(rk,F,pdf,sid):
    d=fitz.open(pdf); res=[]
    for i in range(len(d)):
        a=np.asarray(Image.open(f'/home/claude/work/{rk}/pkg/pages/{rk}/p{i:02d}.jpg').convert('RGB')).astype(int); Hh,Ww=a.shape[:2]
        R,G,B=a[...,0],a[...,1],a[...,2]; lum=0.3*R+0.59*G+0.11*B
        for kind,m in (('판례',(G-R>=7)&(lum>215)&(lum<253)),('기출',(abs(R-G)<8)&(R-B>=1)&(R-B<=12)&(lum>200)&(lum<236))):
            xa,xb=int(0.12*Ww),int(0.88*Ww)
            rows=m[:,xa:xb].mean(1)>0.3
            for s,e in runs(rows,25,60):
                cols=m[s:e].mean(0)>0.3; cr=runs(cols,20,200)
                if not cr: continue
                x0,x1=cr[0][0],cr[-1][1]
                if (x1-x0)/Ww<0.5: continue
                res.append(dict(p=i,k=kind,y0=s/Hh,y1=e/Hh,x0=x0/Ww,x1=x1/Ww))
    res.sort(key=lambda r:(r['p'],r['y0'])); mm=[]
    for r in res:
        if mm and mm[-1]['p']==r['p'] and mm[-1]['k']==r['k'] and r['y0']-mm[-1]['y1']<0.02 and abs(r['x0']-mm[-1]['x0'])<0.01: mm[-1]['y1']=r['y1']; continue
        mm.append(r)
    heads={}
    for i,p in enumerate(d):
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                t=''.join(s['text'] for s in l['spans']).strip()
                if re.match(r'^판\s*례',t): heads.setdefault(i,[]).append(l['bbox'][1]/H)
    out=[]
    for r in mm:
        if r['y1']-r['y0']<0.03: continue
        hs=sorted(y for y in heads.get(r['p'],[]) if r['y0']-0.01<y<r['y1']-0.02) if r['k']=='판례' else []
        ded=[]
        for y in hs:
            if not ded or y-ded[-1]>0.03: ded.append(y)
        cuts=[r['y0']]+[y-0.006 for y in ded if y-0.006>r['y0']+0.02]+[r['y1']]
        for a,b in zip(cuts,cuts[1:]):
            out.append(dict(p=r['p'],k=r['k'],x=r4(r['x0']),y=r4(a),w=r4(r['x1']-r['x0']),h=r4(b-a)))
    for k,x in enumerate(out): x['id']=f'{sid}-%02d'%(k+1)
    json.dump(out,open(f'/home/claude/work/{rk}/skips_{rk}.json','w'),ensure_ascii=False)
    print(rk,len(out),{k:sum(1 for x in out if x['k']==k) for k in ('판례','기출')})
    return out
run('r04',116,'/home/claude/work/r04/교재_r04.pdf','k4'); run('r05',141,'/home/claude/work/r05/교재_r05.pdf','k5')
