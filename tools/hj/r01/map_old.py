# 옛 아티팩트(기울기 보정본 좌표) → 새 PDF 좌표: 쪽마다 OCR 줄 글자를 맞대 1차 변환(x,y 각각)을 맞춘다
import pymupdf as fitz, json, re, difflib, numpy as np
old=json.load(open('/home/claude/old/r01.json'))
d=fitz.open('/home/claude/in1/행쟁1.pdf'); W,H=595.0,841.0
def newlines(i):
    out=[]
    for b in d[i].get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            cs=[c for s in l['spans'] for c in s['chars'] if c['c'].strip()]
            if cs: out.append((''.join(c['c'] for c in cs),l['bbox'],cs))
    return out
NL={i:newlines(i) for i in range(len(d))}
T={}
for i in range(len(d)):
    pts=[]
    olds=[s for s in old['search'] if s[0]==i and len(s[5])>=8]
    for s in olds:
        best=max(NL[i],key=lambda n:difflib.SequenceMatcher(None,s[5],n[0]).ratio(),default=None)
        if not best: continue
        r=difflib.SequenceMatcher(None,s[5],best[0]).ratio()
        if r>0.85: pts.append((s[1],s[2],s[1]+s[3],best[1][0]/W,best[1][1]/H,best[1][2]/W))
    if len(pts)>=3:
        P=np.array(pts)
        ax=np.polyfit(np.r_[P[:,0],P[:,2]],np.r_[P[:,3],P[:,5]],1); ay=np.polyfit(P[:,1],P[:,4],1)
        res=np.abs(np.polyval(ay,P[:,1])-P[:,4]).max()
        T[i]=(list(ax),list(ay),len(pts),round(float(res),4))
json.dump(T,open('/home/claude/work/old2new.json','w'))
for i,t in T.items(): print(i,[round(v,3) for v in t[0]],[round(v,3) for v in t[1]],t[2],t[3])
