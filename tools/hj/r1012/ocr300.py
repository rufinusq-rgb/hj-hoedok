# 글자층 없는 쪽: PDF를 300dpi로 그려 tesseract kor(tsv)로 줄·낱말 상자를 얻음. lines(rk,F,lab) -> [(text, [(char,x0,x1,y,h)...])] (0~1 좌표)
import fitz,subprocess,csv,io,os,functools
@functools.lru_cache(None)
def lines(rk,F,lab):
    d=fitz.open(f'/home/claude/work/{rk}/교재_{rk}.pdf'); p=d[lab-F]
    png=f'/tmp/ocr_{rk}_{lab}.png'
    if not os.path.exists(png): p.get_pixmap(dpi=300).save(png)
    from PIL import Image; W,H=Image.open(png).size
    tsv=subprocess.run(['tesseract',png,'-','-l','kor','--psm','4','tsv'],capture_output=True,text=True).stdout
    L={}
    for r in csv.DictReader(io.StringIO(tsv),delimiter='\t',quoting=csv.QUOTE_NONE):
        if r['level']!='5' or not r['text'].strip() or float(r['conf'])<20: continue
        x,y,w,h=[int(r[k]) for k in ('left','top','width','height')]; t=r['text'].strip(); n=len(t)
        key=(int(r['block_num']),int(r['par_num']),int(r['line_num']))
        L.setdefault(key,[]).extend((t[k],(x+w*k/n)/W,(x+w*(k+1)/n)/W,y/H,h/H) for k in range(n))
    out=[]
    for k in sorted(L,key=lambda k:min(c[3] for c in L[k])):
        cs=sorted(L[k],key=lambda c:c[1]); out.append((''.join(c[0] for c in cs),cs))
    return tuple(out)
def find(rk,F,lab,ctx,ans):
    r4=lambda v:round(v,4)
    for t,cs in lines(rk,F,lab):
        k=t.find(ctx)
        if k>=0:
            k+=ctx.find(ans); seg=cs[k:k+len(ans)]
            import statistics as st
            y=st.median(c[3] for c in cs); h=min(st.median(c[4] for c in cs),0.016)
            return [[r4(seg[0][1]-0.006),r4(y-0.002),r4(seg[-1][2]-seg[0][1]+0.010),r4(h+0.004)]]
    return None
if __name__=='__main__':
    import sys
    for t,cs in lines(sys.argv[1],int(sys.argv[2]),int(sys.argv[3])): print(round(cs[0][3],3),t)
