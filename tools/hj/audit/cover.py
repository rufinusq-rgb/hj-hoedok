# 쪽 그림 잉크 줄 vs search 줄 상자: 빠진 줄(miss), 줄 끝/앞 잘림(cut)
import json,sys,numpy as np
from PIL import Image
out=[]
for i in range(1,13):
    rk='r%02d'%i; d=json.load(open(f'{rk}/pkg/data/{rk}.json'))
    S={}
    for x in d['search']: S.setdefault(x[0],[]).append(x)
    for p in d['pages']:
        j=p['i']; lab=p['label']
        a=np.asarray(Image.open(f'{rk}/pkg/pages/{rk}/p{j:02d}.jpg').convert('RGB')).astype(np.int16)
        H,W,_=a.shape
        mx=a.max(2); mn=a.min(2)
        ink=(mx<120)&((mx-mn)<45)   # 검은 글자(형광펜 위 포함), 색 펜 제외
        x0,x1=int(.08*W),int(.95*W)
        prof=ink[:,x0:x1].sum(1)
        rows=prof>3
        bands=[];k=0
        while k<H:
            if rows[k]:
                s=k
                while k<H and rows[k]: k+=1
                if k-s>=12: bands.append((s,k))
            else: k+=1
        L=S.get(j,[])
        for s,e in bands:
            ys,ye=s/H,e/H
            cols=np.where(ink[s:e,x0:x1].sum(0)>0)[0]
            if len(cols)==0: continue
            ix0=(cols[0]+x0)/W; ix1=(cols[-1]+x0)/W
            if ix1-ix0<0.04: continue
            cov=[x for x in L if min(ye,x[2]+x[4])-max(ys,x[2])>0.4*(ye-ys)]
            if not cov:
                out.append(dict(rk=rk,p=j,lab=lab,k='miss',y=round(ys,4),h=round(ye-ys,4),x=round(ix0,3),w=round(ix1-ix0,3)))
            else:
                bx1=max(x[1]+x[3] for x in cov); bx0=min(x[1] for x in cov)
                if ix1-bx1>0.025 or bx0-ix0>0.025:
                    out.append(dict(rk=rk,p=j,lab=lab,k='cut',y=round(ys,4),h=round(ye-ys,4),x=round(ix0,3),w=round(ix1-ix0,3),bx0=round(bx0,3),bx1=round(bx1,3),t=cov[0][5][-12:]))
    print(rk,len(out),file=sys.stderr)
json.dump(out,open('aud/cover.json','w'),ensure_ascii=False)
import collections
print(collections.Counter((o['rk'],o['k']) for o in out))
