# 묶음 쪽 그림(jpg)을 2배로 키워 tesseract kor psm4로 줄 글자 + 글자 상자(0~1)
import subprocess,csv,io,os,functools
from PIL import Image
@functools.lru_cache(None)
def lines(rk,j,psm='4'):
    src=f'/home/claude/work/{rk}/pkg/pages/{rk}/p{j:02d}.jpg'; png=f'/tmp/oi_{rk}_{j}.png'
    im=Image.open(src).convert('L'); W0,H0=im.size
    if not os.path.exists(png): im.resize((W0*2,H0*2),Image.LANCZOS).save(png)
    W,H=W0*2,H0*2
    tsv=subprocess.run(['tesseract',png,'-','-l','kor','--psm',psm,'tsv'],capture_output=True,text=True).stdout
    L={}
    for r in csv.DictReader(io.StringIO(tsv),delimiter='\t',quoting=csv.QUOTE_NONE):
        if r['level']!='5' or not r['text'].strip() or float(r['conf'])<10: continue
        x,y,w,h=[int(r[k]) for k in ('left','top','width','height')]; t=r['text'].strip(); n=len(t)
        key=(int(r['block_num']),int(r['par_num']),int(r['line_num']))
        L.setdefault(key,[]).append([(t[k],(x+w*k/n)/W,(x+w*(k+1)/n)/W,y/H,h/H) for k in range(n)])
    out=[]
    for k in sorted(L,key=lambda k:min(g[0][3] for g in L[k])):
        ws=sorted(L[k],key=lambda g:g[0][1]); cs=[c for g in ws for c in g]; out.append((''.join(c[0] for c in cs),cs))
    return tuple(out)
if __name__=='__main__':
    import sys
    for t,cs in lines(sys.argv[1],int(sys.argv[2])): print(round(cs[0][3],3),t)
