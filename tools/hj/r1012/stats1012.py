# r10~r12 조문: 이 범위는 「제38조 제1항, 제19조」처럼 행소법 안에서 이어지는 인용이 많아 법명 추정(G) 행소·행심을 기본으로 살리고, 맥락상 다른 법(연금법·도시정비법·토지보상법·행정절차법·부록 사례 등)은 뺌.
import json
r=lambda a,b:{f's1-{k:03d}' for k in range(a,b+1)}
DROP={'r10':r(143,151)|r(183,193)|r(201,206)|{'s1-209'},
      'r11':{'s1-033','s1-034','s1-058','s1-072','s1-114'},
      'r12':{'s1-054','s1-123'}|r(135,138)}
for rk,sid in (('r10','s10'),('r11','s11'),('r12','s12')):
    R=json.load(open(f'/home/claude/work/{rk}/stats_raw.json')); out=[]
    for x in R:
        if x['id'] in DROP[rk]: continue
        if x['guess'] and x['law'] not in ('행정소송법','행정심판법'): continue
        x=dict(x); x.pop('guess'); out.append(x)
    for k,x in enumerate(out): x['id']=f'{sid}-%03d'%(k+1)
    json.dump(out,open(f'/home/claude/work/{rk}/stats_{rk}.json','w'),ensure_ascii=False)
    print(rk,len(R),'->',len(out),'행소·행심',sum(1 for x in out if x['law'] in('행정소송법','행정심판법')))
