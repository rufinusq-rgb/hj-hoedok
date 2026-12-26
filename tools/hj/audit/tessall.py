# 모든 쪽을 2배 tesseract로 읽어 aud/tess/rNN_pNN.json 저장 (줄: [y0,y1,x0,x1,text])
import sys,json,os,subprocess
sys.path.insert(0,'/home/claude/work/t'); from ocrimg import lines
os.makedirs('/home/claude/work/aud/tess',exist_ok=True)
jobs=[]
for i in range(1,13):
    rk='r%02d'%i; d=json.load(open(f'/home/claude/work/{rk}/pkg/data/{rk}.json'))
    for p in d['pages']: jobs.append((rk,p['i']))
part=int(sys.argv[1]); n=int(sys.argv[2])
for k,(rk,j) in enumerate(jobs):
    if k%n!=part: continue
    f=f'/home/claude/work/aud/tess/{rk}_p{j:02d}.json'
    if os.path.exists(f): continue
    L=[]
    for t,cs in lines(rk,j):
        L.append([min(c[3] for c in cs),max(c[3]+c[4] for c in cs),cs[0][1],cs[-1][2],t])
    json.dump(L,open(f,'w'),ensure_ascii=False)
    try: os.remove(f'/tmp/oi_{rk}_{j}.png')
    except: pass
