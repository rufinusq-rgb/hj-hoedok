# 묶음(rNN.json + rNN_words.json)의 글자 위치로 빈칸 상자 만들기 (교재 PDF 없이). 행쟁_r03_빈칸.py의 방식을 함수로.
import json
r4=lambda v:round(v,4)
def run(P,rk,F,A,prefix,start=1):
    R=json.load(open(f'{P}/{rk}.json')); WD=json.load(open(f'{P}/{rk}_words.json'))
    def pagechars(i):
        lines=[s for s in R['search'] if s[0]==i]; byl={}
        for w in WD[str(i)]: byl.setdefault(w[4],[]).append(w)
        groups=list(byl.values()); out=[]; used=set()
        for li,s in enumerate(lines):
            x,y,t=s[1],s[2],s[5]
            g=[k for k,gr in enumerate(groups) if k not in used and abs(gr[0][1]-y)<0.0005 and abs(min(w[0] for w in gr)-x)<0.0005]
            assert len(g)==1,(i,li,t[:20],len(g)); used.add(g[0]); gr=sorted(groups[g[0]],key=lambda w:w[0])
            bx=[(w[5][j],w[5][j+1],w[1],w[3]) for w in gr for j in range(len(w[5])-1)]
            assert len(bx)==len(t),(i,t[:20],len(bx),len(t))
            out+=[(c,b,li) for c,b in zip(t,bx)]
        return out
    PC={}; out=[]; rows=[]; bad=0
    for n,(q,ans,lab,ctx) in enumerate(A):
        assert ans in ctx,(q,ans,ctx)
        i=lab-F; PC.setdefault(i,pagechars(i)); cs=PC[i]; s=''.join(c[0] for c in cs)
        ks=[];k=-1
        while True:
            k=s.find(ctx,k+1)
            if k<0: break
            ks.append(k)
        if not ks: print('문맥 없음',q,ans,lab,ctx); bad+=1; continue
        if len(ks)>1: print('첫 번째 씀',q,ans,lab)
        k=ks[0]+ctx.find(ans); seg=cs[k:k+len(ans)]; rects=[]
        for li in sorted(set(c[2] for c in seg)):
            g=[c[1] for c in seg if c[2]==li]
            x0=min(b[0] for b in g); x1=max(b[1] for b in g)
            rects.append([r4(x0-0.001),r4(g[0][2]-0.0005),r4(x1-x0+0.002),r4(g[0][3]+0.001)])
        nid=prefix+'%03d'%(start+n)
        out.append(dict(id=nid,q=q,p=i,r=rects,k=rects,chk=False,note='')); rows.append((nid,q,lab,ans))
    print(rk,len(out),len(A),'bad',bad); return out,rows
