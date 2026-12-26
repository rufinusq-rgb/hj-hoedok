# 합격자 두문자 글자를 교재 글자 위에 자리 잡기
import json,re
exec(open('items.py').read())
MAP=[l for l in open('make_dmx.py').read().split('MAP=[',1)[1].split(']',1)[0].replace('\n','').replace(' ','').replace("'",'').split(',') if l]
R={}
for i in range(1,13):
    rk='r%02d'%i;R[rk]=(json.load(open(f'/home/claude/work/{rk}/pkg/data/{rk}.json')),json.load(open(f'/home/claude/work/{rk}/pkg/data/{rk}_words.json')))
def lines(rk,p):
    d,_=R[rk];ss=sorted([s for s in d['search'] if s[0]==p],key=lambda s:s[2]+s[4]/2);L=[]
    for s in ss:
        cy=s[2]+s[4]/2;l=next((l for l in L if abs(l['cy']-cy)<max(.004,s[4]*.45)),None)
        if not l:l={'cy':cy,'y0':s[2],'seg':[]};L.append(l)
        l['seg'].append(s)
    for l in L:l['seg'].sort(key=lambda s:s[1])
    L.sort(key=lambda l:l['y0']);return L
import subprocess,difflib,os,hashlib
from PIL import Image
_IMG={}
def page_im(rk,p):
    k=(rk,p)
    if k not in _IMG:_IMG[k]=Image.open(f"/home/claude/work/{rk}/pkg/pages/{rk}/p{p:02d}.jpg").convert('L')
    return _IMG[k]
_TB={}
def tbox(rk,s):
    key=(rk,s[0],s[1],s[2])
    if key in _TB:return _TB[key]
    im=page_im(rk,s[0]);W,H=im.size
    x0=max(0,int((s[1]-.012)*W));y0=max(0,int((s[2]-.006)*H));x1=min(W,int((s[1]+s[3]+.012)*W));y1=min(H,int((s[2]+s[4]+.006)*H))
    c=im.crop((x0,y0,x1,y1));c=c.resize((c.width*3,c.height*3),Image.LANCZOS);c=c.point(lambda v:0 if v<120 else 255)
    fn='/tmp/tb_'+hashlib.md5(repr(key).encode()).hexdigest();c.save(fn+'.png')
    subprocess.run(['tesseract',fn+'.png',fn,'-l','kor','--psm','7','makebox'],capture_output=True)
    out=[]
    try:
        for ln in open(fn+'.box',encoding='utf-8'):
            a=ln.rstrip('\n').split(' ')
            if len(a)<6 or not a[0].strip():continue
            ch=a[0];bx0,by0,bx1,by1=map(int,a[1:5]);ch_h=c.height
            out.append((ch,[(x0+bx0/3)/W,(y0+(ch_h-by1)/3)/H,(bx1-bx0)/3/W,(by1-by0)/3/H]))
    except FileNotFoundError:pass
    _TB[key]=out;return out
import numpy as np
_RGB={}
def page_rgb(rk,p):
    k=(rk,p)
    if k not in _RGB:_RGB[k]=np.asarray(Image.open(f"/home/claude/work/{rk}/pkg/pages/{rk}/p{p:02d}.jpg").convert('RGB')).astype(np.int16)
    return _RGB[k]
STAT=[0,0]
_CELL={}
def unit(ch):
    if ch in '.,·\'"()[]{}:;!?“”‘’-~∙•': return 0.38
    if ch.isdigit() or ('a'<=ch.lower()<='z'): return 0.58
    return 1.0
def cells(rk,s):
    key=(rk,s[0],s[1],s[2])
    if key in _CELL:return _CELL[key]
    A=page_rgb(rk,s[0]);H,W,_=A.shape;txt=s[5];n=len(txt)
    x0=max(0,int((s[1]-.006)*W));x1=min(W,int((s[1]+s[3]+.006)*W));y0=max(0,int(s[2]*H));y1=min(H,int((s[2]+s[4])*H)+1)
    C=A[y0:y1,x0:x1];m=(C.max(axis=2)<125)&((C.max(axis=2)-C.min(axis=2))<60)
    rows=m.mean(axis=1);m[rows>0.45,:]=False
    col=m.any(axis=0);runs=[];i=0;L=len(col)
    while i<L:
        if col[i]:
            j=i
            while j<L and col[j]:j+=1
            runs.append([i,j]);i=j
        else:i+=1
    if not runs or n==0:_CELL[key]=None;return None
    U=[unit(c) for c in txt];ext=runs[-1][1]-runs[0][0];w0=ext/(sum(U)*1.12)
    rr=[]
    for r in runs:
        w=r[1]-r[0];q=int(round(w/w0)) if w>1.6*w0 else 1
        for t in range(q):rr.append([r[0]+w*t/q,r[0]+w*(t+1)/q])
    runs=rr;M=len(runs)
    if M<n:_CELL[key]=None;return None
    INF=1e18;import math
    # dp[i][j]: 앞 i개 글자를 앞 j개 덩어리로
    dp=[[INF]*(M+1) for _ in range(n+1)];bk=[[0]*(M+1) for _ in range(n+1)];dp[0][0]=0
    for i in range(1,n+1):
        ew=U[i-1]*w0
        lo=i;hi=M-(n-i)
        for j in range(lo,hi+1):
            best=INF;bj=0
            for k in range(max(i-1,j-6),j):
                if dp[i-1][k]>=INF:continue
                wd=runs[j-1][1]-runs[k][0];gap=0
                for t in range(k+1,j):gap=max(gap,runs[t][0]-runs[t-1][1])
                c=dp[i-1][k]+((wd-ew)/w0)**2+ (5*(gap/w0) if gap>0.18*w0 else 0)
                if c<best:best=c;bj=k
            dp[i][j]=best;bk[i][j]=bj
    if dp[n][M]>=INF:_CELL[key]=None;return None
    out=[None]*n;j=M
    for i in range(n,0,-1):
        k=bk[i][j];out[i-1]=[(x0+runs[k][0])/W,s[2],(runs[j-1][1]-runs[k][0])/W,s[4]];j=k
    _CELL[key]=out;return out
import sys as _s;_s.path.insert(0,'/home/claude/work/t')
def tlines(rk,p):
    f=f'/home/claude/work/dmx/tc2/{rk}_{p}.json'
    if os.path.exists(f):return json.load(open(f))
    import csv,io
    A=page_rgb(rk,p).astype(np.uint8);H0,W0,_=A.shape
    mx=A.max(axis=2);bw=np.where(mx<135,0,255).astype(np.uint8)
    im=Image.fromarray(bw).resize((W0*2,H0*2),Image.LANCZOS);png=f'/tmp/tc2_{rk}_{p}.png';im.save(png);W,H=W0*2,H0*2
    tsv=subprocess.run(['tesseract',png,'-','-l','kor','--psm','4','tsv'],capture_output=True,text=True).stdout
    L={}
    for r in csv.DictReader(io.StringIO(tsv),delimiter='\t',quoting=csv.QUOTE_NONE):
        if r['level']!='5' or not r['text'].strip() or float(r['conf'])<10: continue
        x,y,w,h=[int(r[k]) for k in ('left','top','width','height')]; t=r['text'].strip(); n=len(t)
        key=(int(r['block_num']),int(r['par_num']),int(r['line_num']))
        L.setdefault(key,[]).append([[t[k],(x+w*k/n)/W,(x+w*(k+1)/n)/W,y/H,h/H] for k in range(n)])
    out=[]
    for kq in sorted(L,key=lambda kq:min(g[0][3] for g in L[kq])):
        ws=sorted(L[kq],key=lambda g:g[0][1]); cs=[c for g in ws for c in g]; out.append([''.join(c[0] for c in cs),cs])
    json.dump(out,open(f,'w'),ensure_ascii=False);os.remove(png);return out
def tlines_old(rk,p):
    f=f'/home/claude/work/dmx/tc/{rk}_{p}.json'
    if os.path.exists(f):return json.load(open(f))
    from ocrimg import lines as _L
    out=[[t,[list(c) for c in cs]] for t,cs in _L(rk,p)];json.dump(out,open(f,'w'),ensure_ascii=False)
    try:os.remove(f'/tmp/oi_{rk}_{p}.png')
    except:pass
    return out
def cbox_key(rk,s,k):
    n=len(s[5]);cy=s[2]+s[4]/2;ex=s[1]+s[3]*k/n;best=None
    TLs=tlines(rk,s[0])
    for L in (5,4,3):
        key=s[5][k:k+L]
        if len(key)<L:continue
        for t,cs in TLs:
            st=0
            while True:
                i=t.find(key,st)
                if i<0:break
                st=i+1;c=cs[i];yc=c[3]+c[4]/2
                sc=abs(yc-cy)*3+abs(c[1]-ex)
                if abs(yc-cy)<.04 and (best is None or sc<best[0]):
                    hs=sorted(q[4] for q in cs);mh=hs[len(hs)//2];cys=sorted(q[3]+q[4]/2 for q in cs);mc=cys[len(cys)//2]
                    best=(sc,c,mc,mh)
        if best:break
    if not best:return None
    sc,c,mc,mh=best;cw=min(c[2]-c[1],mh*1852/1309*1.1)
    return [c[1]-.001,mc-mh*.62-.002,cw+.002,mh*1.24+.004]
def cbox(rk,s,k):
    r=cbox_key(rk,s,k)
    if r:STAT[0]+=1;STAT[1]+=1;return r
    STAT[1]+=1;n=len(s[5]);cy=s[2]+s[4]/2
    TL=[(t,cs) for t,cs in tlines(rk,s[0]) if cs and abs((cs[0][3]+cs[0][4]/2)-cy)<.035]
    best=None
    for t,cs in TL:
        sm=difflib.SequenceMatcher(None,s[5],t,autojunk=False);ratio=sm.ratio()
        if ratio<0.45:continue
        bi=None
        exp=k*len(t)/max(1,len(s[5]))
        for L in (4,3,2):
            key=s[5][k:k+L]
            if len(key)<L:continue
            occ=[i for i in range(len(t)) if t.startswith(key,i)]
            if occ:bi=min(occ,key=lambda i:abs(i-exp));break
        for tag,i1,i2,j1,j2 in ([] if bi is not None else sm.get_opcodes()):
            if i1<=k<i2:
                if tag=='equal' or (tag=='replace' and i2-i1==j2-j1):bi=j1+k-i1
                elif tag=='replace' and j2>j1:bi=j1+int((k-i1)*(j2-j1)/(i2-i1))
                break
        if bi is None or bi>=len(cs):continue
        c=cs[bi];hs=sorted(q[4] for q in cs);mh=hs[len(hs)//2];cys=sorted(q[3]+q[4]/2 for q in cs);mc=cys[len(cys)//2];ly0=mc-mh*0.62;ly1=mc+mh*0.62
        if best is None or ratio>best[0]:best=(ratio,c,ly0,ly1,mh)
    if best:
        STAT[0]+=1;c=best[1];cw=min(c[2]-c[1],best[4]*1309/1852*1.9/1.0*0.0+ (best[4]*1852/1309)*1.1);return [c[1]-.001,best[2]-.002,cw+.002,best[3]-best[2]+.004]
    cs=cells(rk,s)
    if cs:return cs[k]
    return [s[1]+s[3]/n*k,s[2],s[3]/n,s[4]]
def stream(rk,p0,y0,p1,y1):
    S=[]
    for p in range(p0,p1+1):
        for l in lines(rk,p):
            if (p,l['cy'])<(p0,y0-.003) or (p,l['cy'])>(p1,y1):continue
            for s in l['seg']:
                for k,ch in enumerate(s[5]):S.append((ch,s,k))
    return S
def section(rk,hid):
    d,_=R[rk];hs=sorted(d['heads'],key=lambda h:(h['p'],h['y']));i=next(j for j,h in enumerate(hs) if h['id']==hid);h=hs[i]
    end=None
    for g in hs[i+1:]:
        if g['lv']<=h['lv']:end=g;break
    if end is None:p1,y1=min(len(d['pages'])-1,h['p']+5),1
    else:p1,y1=end['p'],end['y']
    if p1>h['p']+5:p1,y1=h['p']+5,1
    return h,(h['p'],h['y'],p1,y1)
def keys(dm,ta):
    words=[w for w in re.split(r'[\s,~/+()·:<>\-→.?]+',' '.join(ta)) if w]
    return words
OV=json.load(open('ov.json')) if os.path.exists('ov.json') else {}
res=[]
for k,((dm,ta,tq,kw),m) in enumerate(zip(ITEMS,MAP)):
    o=OV.get(str(k),{});m=o.get('m',m)
    rk,hid=m.split(':');h,(p0,y0,p1,y1)=section(rk,hid)
    if 'pages' in o:p0,y0,p1,y1=o['pages'][0],0,o['pages'][1],1
    if 'py' in o:p0,y0,p1,y1=o['py']
    core=re.sub(r'\(.*?\)','',dm);letters=[c for c in core if '가'<=c<='힣']
    S=stream(rk,p0,y0,p1,y1);txt=''.join(c for c,_,_ in S)
    W=keys(dm,ta);used=set();pos=0;out=[];miss=[]
    KS=o.get('keys')
    if KS:W=KS
    for li,c in enumerate(letters):
        if KS and KS[li] is None:
            fbn=sum(1 for x in KS[:li] if x is None)
            hs=[q for q in R[rk][0]['search'] if q[0]==h['p'] and abs((q[2]+q[4]/2)-(h['y']+h['h']/2))<.01]
            if hs:
                q=max(hs,key=lambda q:q[3]);f0=next((i for i,ch in enumerate(q[5]) if '가'<=ch<='힣'),0);kk=min(len(q[5])-1,f0+fbn)
                out.append({'lp':q[0],'r':[round(v,4) for v in cbox(rk,q,kk)],'c':c,'ch':q[5][kk],'fb':1,'ctx':'(제목)'+q[5][:12]});continue
            miss.append(c);continue
        cands=[W[li]] if KS else [w for wi,w in enumerate(W) if w[0]==c and wi not in used]
        hit=None
        for w in cands[:2]:
            for L in ((len(w),) if KS else (min(4,len(w)),3,2)):
                key=w[:L]
                if len(key)<2:continue
                j=txt.find(key,pos)
                if j<0:j=txt.find(key)
                if j>=0:hit=(j,W.index(w) if not KS else None);break
            if hit:break
        if hit is None and not KS:
            j=txt.find(c,pos)
            if 0<=j<pos+400:hit=(j,None)
        if hit is None:miss.append(c);continue
        j,wi=hit
        if wi is not None:used.add(wi)
        pos=j+1;off=o.get('off',[0]*len(letters))[li] if KS else 0;j+=off;ch,s,kk=S[j];rb=cbox(rk,s,kk);dx=o.get('dx',{}).get(str(li),0);rb[0]+=dx*rb[3]*1852/1309*0.95;out.append({'lp':s[0],'r':[round(v,4) for v in rb],'c':c,'ch':ch,'fb':0 if ch==c else 1,'ctx':txt[max(0,j-4):j]+'['+txt[j]+']'+txt[j+1:j+5]})
    res.append({'k':k,'dm':dm,'p0':p0,'p1':p1,'rk':rk,'h':hid,'ht':h['t'],'letters':letters,'t':out,'miss':miss})
import cv2
_BL={}
def blobs(rk,p):
    if (rk,p) in _BL:return _BL[(rk,p)]
    A=page_rgb(rk,p);H,W,_=A.shape
    m=((A[:,:,2]>185)&(A[:,:,1]>185)&(A[:,:,0]<205)&((A[:,:,2]-A[:,:,0])>35)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(m);out=[]
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if 15<=w<=36 and 15<=h<=36 and a>=0.5*w*h and 0.6<w/h<1.6:out.append([x/W,y/H,w/W,h/H])
    _BL[(rk,p)]=out;return out
SN=0
for r in res:
    used=set()
    for t in r['t']:
        if t.get('fb') and t['ch']!=t['c']:continue
        x,y,w,h=t['r'];cx,cy=x+w/2,y+h/2;cw=h*1852/1309
        bs=[(abs(b[0]+b[2]/2-cx),i,b) for i,b in enumerate(blobs(r['rk'],t['lp'])) if abs(b[1]+b[3]/2-cy)<h*0.7 and abs(b[0]+b[2]/2-cx)<cw*2.6 and (t['lp'],i) not in used]
        if bs:
            d,i,b=min(bs);used.add((t['lp'],i));t['r']=[round(b[0]-.001,4),round(b[1]-.001,4),round(b[2]+.002,4),round(b[3]+.002,4)];t['snap']=1;SN+=1
print('snapped',SN)
json.dump(res,open('place.json','w'),ensure_ascii=False)
print('tess hit',STAT)
full=sum(1 for r in res if not r['miss']);print('full',full,'of',len(res))
for r in res:
    print(r['k'],r['dm'],r['rk'],r['p0'],r['p1'],'miss',''.join(r['miss']),'|',' '.join(x['ctx'] for x in r['t']))
