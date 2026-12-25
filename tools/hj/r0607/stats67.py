# r06·r07 조문: stats_hj 결과 중 법명 추정(G)은 맥락으로 행소법이 맞는 것만 살림. 6회차 32·34번은 추정이 행심법으로 나왔지만 행소법 제18조 제2·3항.
import json
KEEP={'r06':{'s1-002','s1-012','s1-013','s1-014','s1-018','s1-019','s1-020','s1-022','s1-023','s1-028','s1-029','s1-032','s1-034','s1-070','s1-071','s1-074','s1-084','s1-085','s1-095','s1-096','s1-097','s1-098','s1-099'},
      'r07':{'s1-011','s1-012','s1-014','s1-015','s1-018','s1-027','s1-029','s1-030','s1-034','s1-040','s1-041','s1-043','s1-044','s1-046','s1-077','s1-079','s1-087','s1-088','s1-089','s1-099','s1-101','s1-129','s1-133','s1-147','s1-149'}}
FIX={'r06':{'s1-032':'행정소송법','s1-034':'행정소송법'}}
for rk,sid in (('r06','s6'),('r07','s7')):
    R=json.load(open(f'/home/claude/work/{rk}/stats_raw.json')); out=[]
    for x in R:
        if x['guess'] and x['id'] not in KEEP[rk]: continue
        x=dict(x); x.pop('guess')
        if x['id'] in FIX.get(rk,{}): x['law']=FIX[rk][x['id']]
        if rk=='r06' and x['law']=='행정심판법' and str(x['art'])=='17': continue   # 182쪽 판례 속 옛 고지서 문구(구 행정심판법 제17조)
        out.append(x)
    for k,x in enumerate(out): x['id']=f'{sid}-%03d'%(k+1)
    json.dump(out,open(f'/home/claude/work/{rk}/stats_{rk}.json','w'),ensure_ascii=False)
    print(rk,len(R),'->',len(out),'행소·행심',sum(1 for x in out if x['law'] in('행정소송법','행정심판법')))
