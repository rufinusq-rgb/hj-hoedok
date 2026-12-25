# r02 36~53쪽 검수: 쪽 그림 2배 재OCR(ocrimg) 줄 + 눈으로 고친 줄(FX) → search 교체
import json,sys; sys.path.insert(0,'/home/claude/work/t'); from ocrimg import lines
FX=json.load(open('/home/claude/work/t/r02fx.json'))
def page(j):
    out=[]
    for n,(t,cs) in enumerate(lines('r02',j)):
        t=FX.get(str(j),{}).get(str(n),t)
        if not t: continue
        x0=cs[0][1]; x1=cs[-1][2]; y=min(c[3] for c in cs); h=max(c[3]+c[4] for c in cs)-y
        out.append([j,round(x0,4),round(y,4),round(x1-x0,4),round(h,4),t])
    for k,t in FX.get(str(j),{}).items():
        if k.startswith('+'): out.append([j,0.16,round(float(k[1:]),4),0.73,0.016,t])
    return out
if __name__=='__main__':
    f='/home/claude/work/r02/pkg/data/r02.json'; d=json.load(open(f))
    P=[int(k) for k in FX]
    d['search']=[s for s in d['search'] if s[0] not in P]
    for j in P: d['search']+=page(j)
    d['search'].sort(key=lambda s:(s[0],s[2]))
    json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':')); print('pages',P,len(d['search']))
