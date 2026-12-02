# 1회차 빈칸: 옛 아티팩트 빈칸 152개(제1회 90 + 제2회 62)의 답을 새 PDF 글자층에서 다시 찾아 상자를 만든다.
import pymupdf as fitz, json, re, numpy as np
old=json.load(open('/home/claude/old/r01.json')); T=json.load(open('/home/claude/work/old2new.json'))
OA={a['id']:a for a in json.load(open('/home/claude/work/old_answers.json'))}
d=fitz.open('/home/claude/in1/행쟁1.pdf'); W,H=595.0,841.0; r4=lambda v:round(v,4)
FIX={'b1-002':'국가','b1-032':'복효적','b2-004':'기관소송','b2-008':'주관적','b2-011':'객관적','b2-005':'3'}
def clean(a):
    a=a.replace('|','')
    a=a.strip("'‘’\",.:;· ")
    if a.count('(')>a.count(')') and a.endswith('('): a=a[:-1]
    if a.count(')')>a.count('('): a=a.rstrip(')')
    return a.strip("'‘’\",.:;· ")
def pagechars(i):
    L=[]
    for b in d[i].get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            cs=[c for s in l['spans'] for c in s['chars'] if c['c'].strip()]
            if cs: L.append((l['bbox'],cs))
    L.sort(key=lambda x:((x[0][1]+x[0][3])/2,x[0][0]))
    return [(c['c'],c['bbox'],li,bb) for li,(bb,cs) in enumerate(L) for c in cs]
PC={}
out=[];rows=[]
for n,b in enumerate(old['blanks']):
    i=b['p']; PC.setdefault(i,pagechars(i)); cs=PC[i]; s=''.join(c[0] for c in cs)
    ans=FIX.get(b['id'],clean(OA[b['id']]['a']))
    ax,ay=T[str(i)][0],T[str(i)][1]; r=b['r'][0]
    cx=np.polyval(ax,r[0]+r[2]/2)*W; cy=np.polyval(ay,r[1]+r[3]/2)*H
    best=None;k=-1
    while True:
        k=s.find(ans,k+1)
        if k<0: break
        c=cs[k]; dist=abs((c[1][1]+c[1][3])/2-cy)*3+abs(c[1][0]-(np.polyval(ax,r[0])*W))
        if best is None or dist<best[0]: best=(dist,k)
    if best is None: print('못 찾음',b['id'],ans); continue
    k=best[1]; seg=cs[k:k+len(ans)]; rects=[]
    for li in sorted(set(c[2] for c in seg)):
        g=[c for c in seg if c[2]==li]; bb=g[0][3]
        x0=min(c[1][0] for c in g); x1=max(c[1][2] for c in g); y0=min(c[1][1] for c in g); y1=max(c[1][3] for c in g)
        y0=min(y0,bb[1]); y1=max(y1,bb[3])
        rects.append([r4((x0-0.6)/W),r4((y0-0.4)/H),r4((x1-x0+1.2)/W),r4((y1-y0+0.8)/H)])
    q=str(b['q']); q=q if q.startswith('2-') else '1-'+q
    nid='b1-%03d'%(n+1)
    out.append(dict(id=nid,q=q,p=i,r=rects,k=rects,chk=False,note=''))
    rows.append((nid,q,i-7,ans,round(best[0],1)))
json.dump(out,open('/home/claude/work/blanks_r01.json','w'),ensure_ascii=False)
json.dump(rows,open('/home/claude/work/blank_rows.json','w'),ensure_ascii=False)
for r in rows:
    if r[4]>25: print('멀다',r)
print(len(out))
