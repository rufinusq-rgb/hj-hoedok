import json,re,collections,difflib
def norm(t): return re.sub(r'[\s·\.\,\(\)\[\]「」『』\'"“”‘’:]','',t)
def strip_num(t): return re.sub(r'^(제\d+(편|장|절|항)|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩⅪⅫⅩⅢⅣⅤ]+|\d+\.|\(\d+\)|[①-⑳])\s*','',t)
A=[];B=[]
pat=re.compile(r'^(제\d+(편|장|절|항)|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩⅪ]|\d{1,2}\.(?!\d)|\(\d{1,2}\))')
for i in range(1,13):
    rk='r%02d'%i; d=json.load(open(f'{rk}/pkg/data/{rk}.json'))
    S=collections.defaultdict(list)
    for x in d['search']: S[x[0]].append(x)
    H=collections.defaultdict(list)
    for h in d['heads']: H[h['p']].append(h)
    for h in d['heads']:
        core=norm(strip_num(h['t']))[:10]
        if not core: continue
        L=S[h['p']]
        best=None
        for x in L:
            s=norm(x[5])
            if core in s or (len(core)>=4 and core[:6] in s):
                dy=abs(x[2]-h['y']); best=dy if best is None else min(best,dy)
        if best is None:
            # 비슷한 줄
            r=max([difflib.SequenceMatcher(None,core,norm(x[5])[:len(core)+4]).ratio() for x in L] or [0])
            A.append((rk,d['pages'][h['p']]['label'],h['lv'],h['t'],'notext',round(r,2)))
        elif best>0.03:
            A.append((rk,d['pages'][h['p']]['label'],h['lv'],h['t'],'y off',round(best,3)))
    for j,L in S.items():
        for x in L:
            t=x[5]
            if not pat.match(t): continue
            if len(t)>45 or t.endswith(('다.','다','.')) and len(t)>25: continue
            near=[h for h in H[j] if abs(h['y']-x[2])<0.02]
            if not near: B.append((rk,d['pages'][j]['label'],round(x[2],3),round(x[1],3),t))
json.dump({'A':A,'B':B},open('aud/heads.json','w'),ensure_ascii=False)
print('A',len(A),collections.Counter(a[4] for a in A)); print('B',len(B))
for a in A: print(a)
