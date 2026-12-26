import json,re,collections,sys,os
pat=re.compile(r'^(\d{1,2}\.(?!\d)|\(\d{1,2}\)|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]|제\d+(편|장|절|항))\s*[가-힣「]')
src=sys.argv[1] if len(sys.argv)>1 else 'search'
out=[]
for i in range(1,13):
    rk='r%02d'%i; d=json.load(open(f'{rk}/pkg/data/{rk}.json'))
    S=collections.defaultdict(list)
    if src=='search':
        for x in d['search']: S[x[0]].append((x[2],x[1],x[3],x[5]))
    else:
        for p in d['pages']:
            f=f'aud/tess/{rk}_p{p["i"]:02d}.json'
            if os.path.exists(f):
                for y0,y1,x0,x1,t in json.load(open(f)): S[p['i']].append((y0,x0,x1-x0,t))
    for p in d['pages']:
        if not p['label'].isdigit(): continue
        j=p['i']
        for y,x,w,t in S[j]:
            if not pat.match(t) or x>0.3 or w>0.6 or y>0.9 or y<0.07: continue
            if any(s['p']==j and s['y']-0.004<=y<=s['y']+s['h'] for s in d.get('skips',[])): continue
            if any(h['p']==j and abs(h['y']-y)<0.02 for h in d['heads']): continue
            out.append(dict(rk=rk,p=j,lab=p['label'],k='head?',y=round(y,4),h=0.02,x=round(x,3),w=round(w,3),t=t))
json.dump(out,open(f'aud/hc_{src}.json','w'),ensure_ascii=False)
print(len(out))
for o in out: print(o['rk'],o['lab'],o['y'],o['t'][:40])
