# r01.json 조립: build.py 결과(쪽·검색) + 목차(옛 확인본 제목을 새 위치로) + 빈칸 152 + 조문
import json, re, pymupdf as fitz, sys
sys.path.insert(0,'/home/claude/work'); from heads_hj import W,H,r4
S=json.load(open('/home/claude/work/r01/stage1.json'))
old=json.load(open('/home/claude/old/r01.json'))
pages=S['pages']
for p,o in zip(pages,old['pages']): p['label']=o['label']
d=fitz.open('/home/claude/in1/행쟁1.pdf')
heads=json.load(open('/home/claude/work/heads_r01.json'))
# 제목 상자 폭: 줄에 손글씨·본문이 이어 붙은 경우 제목 글자 수만큼만
for h in heads:
    oc=h.pop('ocr',None); h.pop('sc',None)
    if not h['w'] or not oc: continue
    n=len(re.sub(r'\s','',h['t']))
    if len(re.sub(r'\s','',oc))<=n+1: continue
    y=(h['y']+h['h']/2)*H; best=None
    for b in d[h['p']].get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            if not (l['bbox'][1]<=y<=l['bbox'][3]) or abs(l['bbox'][0]/W-h['x'])>0.01: continue
            cs=[c for s in l['spans'] for c in s['chars'] if c['c'].strip()]
            if len(cs)>=n: best=cs[n-1]['bbox'][2]
    if best: h['w']=r4(best/W-h['x']+0.003)
heads[0]['t']='앞부분 (표지·머리말·일러두기·목차)'
# 복습방법 노트(12회)의 우선 범위에 해당하는 제목: u=우선
PR={'1. 공정력':'u','Ⅰ 내용에 따른 분류':'u','Ⅲ 취소소송의 소송요건':'u','Ⅳ 취소소송의 판결':'u'}
for h in heads:
    if h['t'] in PR: h['pr']=PR[h['t']]
assert sum(1 for h in heads if h.get('pr'))==len(PR)
skips=json.load(open('/home/claude/work/skips_r01.json'))
for k,x in enumerate(skips):
    x['id']='k1-%02d'%(k+1); x['w']=round(1-2*x['x']+0.02,4); x.pop('t',None)
blanks=json.load(open('/home/claude/work/blanks_r01.json'))
stats=[{k:v for k,v in s.items() if k not in('txt','guess')} for s in json.load(open('/home/claude/work/stats_r01.json'))]
R=dict(round=1,title='1회차',range='1회차 (표지~35쪽)',exam='제1회 복습시험 (행정법 기초입문, 26/10/22) · 제2회 복습시험 (취소소송 개설 등, 26/10/23)',
       pages=pages,heads=heads,blanks=blanks,links=[],dumunja=[],search=S['search'],clues=[],maps={},stats=stats,caseMarks=[],proseMarks=[],skips=skips)
json.dump(R,open('/home/claude/work/r01/pkg/data/r01.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(heads),len(blanks),len(stats),[ (h['t'],h['w']) for h in heads if h['p'] in (23,26)])
