# search 줄 vs tesseract 줄 비교: search에 빠진 글자(tess에는 있음) 찾기
import json,re,os,difflib,collections,sys
H=lambda t:re.sub(r'[^가-힣0-9]','',t)
out=[]
for i in range(1,13):
    rk='r%02d'%i; d=json.load(open(f'{rk}/pkg/data/{rk}.json'))
    S=collections.defaultdict(list)
    for x in d['search']: S[x[0]].append(x)
    for p in d['pages']:
        j=p['i']; f=f'aud/tess/{rk}_p{j:02d}.json'
        if not os.path.exists(f): continue
        T=json.load(open(f))
        rows=[]
        for x in sorted(S[j],key=lambda x:x[2]):
            for r in rows:
                if min(r[1],x[2]+x[4])-max(r[0],x[2])>0.5*min(r[1]-r[0],x[4]): r[2].append(x); r[0]=min(r[0],x[2]); r[1]=max(r[1],x[2]+x[4]); break
            else: rows.append([x[2],x[2]+x[4],[x]])
        for r in rows:
            xs=sorted(r[2],key=lambda z:z[1]); x=xs[0]
            y0,y1=r[0],r[1]; x0=min(z[1] for z in xs); x1=max(z[1]+z[3] for z in xs)
            tl=[t for t in T if min(y1,t[1])-max(y0,t[0])>0.5*min(y1-y0,t[1]-t[0])]
            if not tl: continue
            tt=H(''.join(t[4] for t in sorted(tl,key=lambda t:t[2]))); ss=H(''.join(z[5] for z in xs))
            if len(tt)<6 or len(ss)<3: continue
            sm=difflib.SequenceMatcher(None,ss,tt,autojunk=False)
            match=sum(b.size for b in sm.get_matching_blocks())
            if match/len(tt)<0.55: continue
            miss=[]
            for op,a0,a1,b0,b1 in sm.get_opcodes():
                if op in('insert','replace') and (b1-b0)-(a1-a0)>=2:
                    seg=tt[b0:b1]
                    if len(re.sub(r'\d','',seg))>=2: miss.append((a0,seg))
            if miss:
                out.append(dict(rk=rk,p=j,lab=p['label'],y=round(y0,4),h=round(y1-y0,4),s=''.join(z[5] for z in xs),t=tt,miss=[m[1] for m in miss],pos=['end' if a>=len(ss)-1 else 'start' if a==0 else 'mid' for a,_ in miss]))
json.dump(out,open('aud/tcmp.json','w'),ensure_ascii=False)
c=collections.Counter(o['rk'] for o in out); print(len(out),c)
pc=collections.Counter((o['rk'],o['lab']) for o in out); print(pc.most_common(15))
