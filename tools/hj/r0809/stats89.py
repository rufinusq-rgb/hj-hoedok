# r08·r09 조문: stats_hj 결과 중 법명 추정(G)은 맥락으로 행소법이 맞는 것만 살림. r08 s1-019(각주 365 제26조)는 행소법. r09 287~289쪽은 글자층이 없어 조문을 못 잡음.
import json
KEEP={'r08':{'s1-014','s1-015','s1-019'},
      'r09':{'s1-050','s1-051','s1-062','s1-067','s1-070','s1-073','s1-080'}}
FIX={'r08':{'s1-019':'행정소송법'}}
DROP={'r08':{'s1-009','s1-036','s1-037','s1-038','s1-039','s1-040'}}
for rk,sid in (('r08','s8'),('r09','s9')):
    R=json.load(open(f'/home/claude/work/{rk}/stats_raw.json')); out=[]
    for x in R:
        if x['id'] in DROP.get(rk,()): continue
        if x['guess'] and x['id'] not in KEEP[rk]: continue
        x=dict(x); x.pop('guess')
        if x['id'] in FIX.get(rk,{}): x['law']=FIX[rk][x['id']]
        out.append(x)
    for k,x in enumerate(out): x['id']=f'{sid}-%03d'%(k+1)
    json.dump(out,open(f'/home/claude/work/{rk}/stats_{rk}.json','w'),ensure_ascii=False)
    print(rk,len(R),'->',len(out),'행소·행심',sum(1 for x in out if x['law'] in('행정소송법','행정심판법')))
