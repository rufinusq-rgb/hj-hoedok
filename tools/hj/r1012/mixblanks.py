# PDF 글자층(pdfblanks) + 글자층 없는 쪽은 300dpi OCR(ocr300.find). A 항목 (q,ans,lab,ctx[,extra_w]). OCR 쪽은 OCRP에 쪽 번호.
import sys; sys.path.insert(0,'/home/claude/work/t')
from pdfblanks import run as prun
from ocr300 import find
def run(rk,F,A,prefix,OCRP=(),start=1):
    out=[];rows=[];bad=[]
    for n,a in enumerate(A):
        q,ans,lab,ctx=a[:4]; ew=a[4] if len(a)>4 else 0
        assert ans in ctx,(q,ans,ctx)
        nid=prefix+'%03d'%(start+len(out))
        if lab in OCRP:
            r=find(rk,F,lab,ctx,ans)
            if not r: bad.append((q,ans,lab,ctx)); continue
            o=dict(id=nid,q=q,p=lab-F,r=r,k=r,chk=False,note='')
        else:
            import io,contextlib
            with contextlib.redirect_stdout(io.StringIO()): oo,rr=prun(f'/home/claude/work/{rk}/교재_{rk}.pdf',F,[(q,ans,lab,ctx)],prefix,start+len(out))
            if not oo: bad.append((q,ans,lab,ctx)); continue
            o=oo[0]
        if ew: o['r'][-1][2]=round(o['r'][-1][2]+ew,4); o['k']=o['r']
        out.append(o); rows.append((nid,q,lab,ans))
    print(rk,len(out),len(A),'bad',len(bad)); [print('  BAD',b) for b in bad]
    return out,rows
