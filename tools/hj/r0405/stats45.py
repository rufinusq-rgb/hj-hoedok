import json
DROP={'r04':{'s1-026','s1-056','s1-057','s1-058'},'r05':{'s1-003','s1-004','s1-005','s1-006','s1-009','s1-093'}}
for rk,sid in (('r04','s4'),('r05','s5')):
    R=json.load(open(f'/home/claude/work/{rk}/stats_raw.json')); out=[]
    for x in R:
        if x['id'] in DROP[rk]: continue
        if x['guess'] and x['law'] not in ('행정소송법','행정심판법'): continue   # 다른 법 추정은 버림
        x=dict(x); x.pop('guess'); out.append(x)
    for k,x in enumerate(out): x['id']=f'{sid}-%03d'%(k+1)
    json.dump(out,open(f'/home/claude/work/{rk}/stats_{rk}.json','w'),ensure_ascii=False)
    print(rk,len(R),'->',len(out),'행소·행심',sum(1 for x in out if x['law'] in('행정소송법','행정심판법')))
