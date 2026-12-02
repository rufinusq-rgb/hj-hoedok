import pymupdf as fitz, json, numpy as np
old=json.load(open('/home/claude/old/r01.json')); T=json.load(open('/home/claude/work/old2new.json'))
d=fitz.open('/home/claude/in1/행쟁1.pdf'); W,H=595.0,841.0
def chars(i):
    out=[]
    for b in d[i].get_text('rawdict')['blocks']:
        for li,l in enumerate(b.get('lines',[])):
            for s in l['spans']:
                for c in s['chars']:
                    if c['c'].strip(): out.append((c['c'],c['bbox']))
    return out
CH={}
res=[]
for b in old['blanks']:
    i=b['p']; ax,ay=T[str(i)][0],T[str(i)][1]
    CH.setdefault(i,chars(i)); txt=[]
    for r in b['r']:
        x0=np.polyval(ax,r[0]);x1=np.polyval(ax,r[0]+r[2]);y0=np.polyval(ay,r[1]);y1=np.polyval(ay,r[1]+r[3])
        sel=[c for c in CH[i] if x0*W-1<=(c[1][0]+c[1][2])/2<=x1*W+1 and y0*H-2<=(c[1][1]+c[1][3])/2<=y1*H+2]
        sel.sort(key=lambda c:c[1][0]); txt.append(''.join(c[0] for c in sel))
    res.append(dict(id=b['id'],q=b['q'],p=i,lab=i-7,a='|'.join(txt),note=b.get('note',''),chk=b.get('chk')))
json.dump(res,open('/home/claude/work/old_answers.json','w'),ensure_ascii=False,indent=0)
for r in res: print(r['id'],r['q'],r['lab'],r['a'],('※'+r['note']) if r['note'] else '', 'CHK' if r['chk'] else '')
