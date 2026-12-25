# 교재 PDF 글자층의 글자 상자로 빈칸 만들기 (행쟁_r04_빈칸.py 방식을 함수로). 같은 문맥이 여러 번이면 위쪽 첫 번째(본문).
import pymupdf as fitz, statistics
W,H=595.0,841.0; r4=lambda v:round(v,4)
NORM=str.maketrans({'‘':"'",'’':"'",'“':'"','”':'"','ㆍ':'·','・':'·','∙':'·'})
def run(pdf,F,A,prefix,start=1):
    d=fitz.open(pdf)
    def pagechars(i):
        L=[]
        for b in d[i].get_text('rawdict')['blocks']:
            for l in b.get('lines',[]):
                cs=[c for s in l['spans'] for c in s['chars'] if c['c'].strip()]
                if cs: L.append((l['bbox'],cs))
        L.sort(key=lambda x:((x[0][1]+x[0][3])/2,x[0][0]))
        return [(c['c'],c['bbox'],li) for li,(bb,cs) in enumerate(L) for c in cs]
    PC={}; out=[]; rows=[]; bad=0
    for n,(q,ans,lab,ctx) in enumerate(A):
        assert ans in ctx,(q,ans,ctx)
        i=lab-F; PC.setdefault(i,pagechars(i)); cs=PC[i]; s=''.join(c[0] for c in cs).translate(NORM)
        ks=[];k=-1
        while True:
            k=s.find(ctx,k+1)
            if k<0: break
            ks.append(k)
        if not ks: print('문맥 없음',q,ans,lab,ctx); bad+=1; continue
        if len(ks)>1: print('첫 번째 씀',q,ans,lab)
        k=ks[0]+ctx.find(ans); seg=cs[k:k+len(ans)]
        hm=statistics.median(c[1][3]-c[1][1] for c in seg); rects=[]
        for li in sorted(set(c[2] for c in seg)):
            g=[c for c in seg if c[2]==li]
            x0=min(c[1][0] for c in g); x1=max(c[1][2] for c in g); cy=statistics.median((c[1][1]+c[1][3])/2 for c in g)
            rects.append([r4((x0-0.6)/W),r4((cy-hm/2-0.6)/H),r4((x1-x0+1.2)/W),r4((hm+1.2)/H)])
        nid=prefix+'%03d'%(start+n)
        out.append(dict(id=nid,q=q,p=i,r=rects,k=rects,chk=False,note='')); rows.append((nid,q,lab,ans))
    print(pdf.split('/')[-1],len(out),len(A),'bad',bad); return out,rows
