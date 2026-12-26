# 본문 줄 끝 글자 빠짐 탐지: 잉크 오른끝이 search 상자 오른끝보다 0.010 이상 더 나간 줄
import json,sys,numpy as np
from PIL import Image
out=[]
for i in range(1,13):
    rk='r%02d'%i; d=json.load(open(f'{rk}/pkg/data/{rk}.json'))
    S={}
    for x in d['search']: S.setdefault(x[0],[]).append(x)
    for p in d['pages']:
        j=p['i']; L=S.get(j,[])
        if not L: continue
        a=np.asarray(Image.open(f'{rk}/pkg/pages/{rk}/p{j:02d}.jpg').convert('RGB')).astype(np.int16); H,W,_=a.shape
        mx=a.max(2); mn=a.min(2); ink=(mx<120)&((mx-mn)<45)
        for x in L:
            y0=int((x[2]+x[4]*0.15)*H); y1=int((x[2]+x[4]*0.85)*H)
            if y1<=y0: continue
            bx1=x[1]+x[3]; bx0=x[1]
            # 오른쪽: 상자 끝에서 0.06 안쪽까지 잉크 찾기 (단, 다음 상자가 있으면 그 앞까지)
            nxt=[z[1] for z in L if z is not x and z[1]>bx1-0.002 and min(x[2]+x[4],z[2]+z[4])-max(x[2],z[2])>0.5*x[4]]
            lim=min([bx1+0.06]+[n-0.004 for n in nxt])
            c0=int(bx1*W)+2; c1=int(lim*W)
            if c1>c0:
                seg=ink[y0:y1,c0:c1].sum(0)>0
                if seg.any():
                    # 잉크가 상자 끝 바로 뒤(0.012 안)에 이어서 있으면 빠짐 의심
                    k=np.where(seg)[0]
                    gap=k[0]/W; ext=(k[-1]+1)/W
                    if gap<0.012 and ext>0.010:
                        out.append(dict(rk=rk,p=j,lab=p['label'],k='R',y=round(x[2],4),h=round(x[4],4),ext=round(ext,3),t=x[5][-10:]))
            prv=[z[1]+z[3] for z in L if z is not x and z[1]+z[3]<bx0+0.002 and min(x[2]+x[4],z[2]+z[4])-max(x[2],z[2])>0.5*x[4]]
            lim=max([bx0-0.06]+[n+0.004 for n in prv])
            c1=int(bx0*W)-2; c0=int(lim*W)
            if c1>c0:
                seg=ink[y0:y1,c0:c1].sum(0)>0
                if seg.any():
                    k=np.where(seg)[0]; gap=(c1-c0-k[-1])/W; ext=(c1-c0-k[0])/W
                    if gap<0.012 and ext>0.010:
                        out.append(dict(rk=rk,p=j,lab=p['label'],k='L',y=round(x[2],4),h=round(x[4],4),ext=round(ext,3),t=x[5][:10]))
    print(rk,len(out),file=sys.stderr)
json.dump(out,open('aud/cut2.json','w'),ensure_ascii=False)
import collections; print(collections.Counter((o['rk'],o['k']) for o in out))
