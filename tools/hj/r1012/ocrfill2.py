# ocrfill 개선판: ocr300(300dpi) 줄 글자로 search·words 채움. 줄 하나 = 낱말 하나(글자 칸 포함) → pkgblanks와 맞음.
import sys,json; sys.path.insert(0,'/home/claude/work/t'); from ocr300 import lines
rk,F,pgs=sys.argv[1],int(sys.argv[2]),[int(v) for v in sys.argv[3].split(',')]
r4=lambda v:round(v,4)
st=json.load(open(f'{rk}/stage1.json')); W=json.load(open(f'{rk}/pkg/data/{rk}_words.json'))
for lab in pgs:
    i=lab-F; st['search']=[s for s in st['search'] if s[0]!=i]; wd=[]
    for n,(t,cs) in enumerate(lines(rk,F,lab)):
        x0=cs[0][1]; x1=cs[-1][2]; y=min(c[3] for c in cs); h=max(c[3]+c[4] for c in cs)-y
        st['search'].append([i,r4(x0),r4(y),r4(x1-x0),r4(h),t])
        wd.append([r4(x0),r4(y),r4(x1-x0),r4(h),f'o{n}',[r4(c[1]) for c in cs]+[r4(cs[-1][2])]])
    W[str(i)]=wd; print(lab,len(wd))
st['search'].sort(key=lambda s:(s[0],s[2]))
json.dump(st,open(f'{rk}/stage1.json','w'),ensure_ascii=False); json.dump(W,open(f'{rk}/pkg/data/{rk}_words.json','w'),separators=(',',':'))
