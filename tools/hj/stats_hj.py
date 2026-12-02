# 조문 인용 찾기: 2차 법전 수록 법령만. 법명 없으면 같은 쪽(없으면 앞쪽) 마지막 법을 따른다.
import pymupdf as fitz, re, json, sys
W,H=595.0,841.0; r4=lambda v:round(v,4)
CODE=['대한민국헌법','민법','근로기준법','파견근로자 보호 등에 관한 법률','기간제 및 단시간근로자 보호 등에 관한 법률','산업안전보건법',
 '산업재해보상보험법','고용보험법','노동조합 및 노동관계조정법','근로자참여 및 협력증진에 관한 법률','노동위원회법',
 '공무원의 노동조합 설립 및 운영 등에 관한 법률','교원의 노동조합 설립 및 운영 등에 관한 법률','민사소송법','민사소송규칙','민사집행법',
 '민사집행규칙','소송촉진 등에 관한 특례법','소액사건심판법','상고심절차에 관한 특례법','정부조직법','행정기본법','행정규제기본법',
 '행정심판법','행정소송법','행정소송규칙','행정대집행법','행정절차법','공공기관의 정보공개에 관한 법률','교원의 지위 향상 및 교육활동 보호를 위한 특별법',
 '행정조사기본법','개인정보 보호법']
AB={'행법':'행정심판법','행소법':'행정소송법','행심법':'행정심판법','행절법':'행정절차법','정보공개법':'공공기관의 정보공개에 관한 법률','헌법':'대한민국헌법',
 '민소법':'민사소송법','민집법':'민사집행법','노조법':'노동조합 및 노동관계조정법','노동조합법':'노동조합 및 노동관계조정법','근기법':'근로기준법',
 '산재법':'산업재해보상보험법','산재보험법':'산업재해보상보험법','파견법':'파견근로자 보호 등에 관한 법률','기간제법':'기간제 및 단시간근로자 보호 등에 관한 법률',
 '노위법':'노동위원회법','교원지위법':'교원의 지위 향상 및 교육활동 보호를 위한 특별법','행정조사법':'행정조사기본법','개인정보보호법':'개인정보 보호법'}
OTHER=['행정업무의운영및혁신에관한규정','행정업무규정','지방공무원수당등에관한규정','국가배상법','도로교통법','지방공무원법','국가공무원법','지방자치법','건축법','식품위생법','공무원연금법','국세기본법','공인노무사법',
 '산업입지','토지보상법','하천법','감염병','병역법','여객자동차','부가가치세법','소득세법','법인세법','관세법','도시','주택법','의료법','약사법','공유수면']
names=sorted([(c.replace(' ',''),c) for c in CODE]+[(k,v) for k,v in AB.items()]+[(o,None) for o in OTHER],key=lambda x:-len(x[0]))
LAW='|'.join(re.escape(n) for n,_ in names)
PAT=re.compile(r'(?:(?P<law>'+LAW+r'|동법|같은법)[」』\'’")]?(?P<sr>시행령)?)?제(?P<art>\d{1,3})조(?:의(?P<sub>\d))?(?P<det>(?:제?\d{1,2}[항호문]|단서|본문|전단|후단)*)')
LMAP={n:v for n,v in names}
def chars(page):
    L=[]
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            cs=[c for s in l['spans'] for c in s['chars'] if c['c'].strip()]
            if cs: L.append((l['bbox'],cs))
    L.sort(key=lambda x:((x[0][1]+x[0][3])/2,x[0][0]))
    return [(c['c'],c['bbox'],li,bb) for li,(bb,cs) in enumerate(L) for c in cs]
def rects(seg):
    out=[]
    for li in sorted(set(c[2] for c in seg)):
        g=[c for c in seg if c[2]==li]; bb=g[0][3]
        x0=min(c[1][0] for c in g); x1=max(c[1][2] for c in g)
        out.append([r4(x0/W),r4(bb[1]/H),r4((x1-x0)/W),r4((bb[3]-bb[1])/H)])
    return out
def find(pdf, pages, sid='s1'):
    d=fitz.open(pdf); res=[]; cur=None
    for i in pages:
        cs=chars(d[i]); s=''.join(c[0] for c in cs)
        for m in PAT.finditer(s):
            lw=m.group('law')
            if lw in ('동법','같은법') or lw is None: law=cur; guess=lw is None
            else:
                law=LMAP[lw]; law=(law+' 시행령') if (law and m.group('sr')) else law; cur=law if law else ('#'+lw); guess=False
                if law is None: continue
            if not law or law.startswith('#'): continue
            det=m.group('det'); det=re.sub(r'제?(\d+)([항호문])',r'제\1\2 ',det).replace('단서',' 단서').strip()
            det=re.sub(r'\s+',' ',det)
            res.append(dict(p=i,law=law,art=int(m.group('art')),sub=('의'+m.group('sub')) if m.group('sub') else '',detail=det,
                            r=rects(cs[m.start():m.end()]),txt=m.group(0),guess=guess))
    for k,x in enumerate(res): x['id']=f'{sid}-%03d'%(k+1)
    return res
if __name__=='__main__':
    R=find(sys.argv[1],range(int(sys.argv[2]),int(sys.argv[3])))
    for x in R: print(x['id'],x['p'],x['law'],x['art'],x['sub'],x['detail'],'|',x['txt'],'(법명 추정)' if x['guess'] else '')
    json.dump(R,open(sys.argv[4],'w'),ensure_ascii=False)
