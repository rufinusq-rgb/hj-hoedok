# 글자층이 없는 쪽(r09 287~289)을 tesseract kor로 읽어 search·words에 채움. 글자 칸은 낱말 너비를 글자 수로 고르게 나눔.
import sys,json,subprocess,re,csv,io
rk,F,pgs=sys.argv[1],int(sys.argv[2]),[int(v) for v in sys.argv[3].split(',')]
r4=lambda v:round(v,4)
st=json.load(open(f'{rk}/stage1.json')); W=json.load(open(f'{rk}/pkg/data/{rk}_words.json'))
for lab in pgs:
    i=lab-F; img=f'{rk}/pkg/pages/{rk}/p{i:02d}.jpg'
    from PIL import Image; im=Image.open(img); Iw,Ih=im.size
    tsv=subprocess.run(['tesseract',img,'-','-l','kor','--psm','4','tsv'],capture_output=True,text=True).stdout
    rows=list(csv.DictReader(io.StringIO(tsv),delimiter='\t',quoting=csv.QUOTE_NONE))
    lines={}; wd=[]
    for r in rows:
        if r['level']!='5' or not r['text'].strip() or float(r['conf'])<30: continue
        x,y,w,h=[int(r[k]) for k in ('left','top','width','height')]
        key=f"o{r['block_num']}-{r['par_num']}-{r['line_num']}"
        t=r['text'].strip(); n=len(t)
        bs=[r4((x+w*k/n)/Iw) for k in range(n+1)]
        wd.append([r4(x/Iw),r4(y/Ih),r4(w/Iw),r4(h/Ih),key,bs])
        L=lines.setdefault(key,[Iw,Ih,0,0,[]]); L[0]=min(L[0],x);L[1]=min(L[1],y);L[2]=max(L[2],x+w);L[3]=max(L[3],y+h);L[4].append(t)
    st['search']=[s for s in st['search'] if s[0]!=i]
    for k,(x0,y0,x1,y1,ts) in sorted(lines.items(),key=lambda kv:kv[1][1]):
        st['search'].append([i,r4(x0/Iw),r4(y0/Ih),r4((x1-x0)/Iw),r4((y1-y0)/Ih),''.join(ts)])
    W[str(i)]=wd; print(lab,len(lines),len(wd))
st['search'].sort(key=lambda s:(s[0],s[2]))
json.dump(st,open(f'{rk}/stage1.json','w'),ensure_ascii=False); json.dump(W,open(f'{rk}/pkg/data/{rk}_words.json','w'),separators=(',',':'))
