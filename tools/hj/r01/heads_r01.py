# 1회차 목차: 옛 아티팩트 r01.json의 heads(제목·단계·순서, 사용자 확인본)를 기준으로
# 새 PDF 글자층에서 같은 제목 줄을 찾아 위치를 다시 잡는다.
import pymupdf as fitz, re, json, difflib, sys
sys.path.insert(0,'/home/claude/work'); from heads_hj import lines, W, H, r4
old=json.load(open('/home/claude/old/r01.json'))['heads']
d=fitz.open('/home/claude/in1/행쟁1.pdf')
norm=lambda s:re.sub(r'[^가-힣A-Za-z()]','',re.sub(r'^(제\s*\d+\s*[편장절항]|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]|\(\d+\)|\d+\.)','',s))
LB={i:lines(d[i]) for i in range(len(d))}
out=[];bad=[]
for h in old:
    h=dict(h)
    if h['lv']==0 or h['w']==0: h.update(x=0,y=0,w=0,h=0); out.append(h); continue
    key=norm(h['t']); best=None
    for l in LB[h['p']]:
        if l['y']/H>0.9 or l['x']/W>0.4: continue
        nt=norm(l['t'])
        s=difflib.SequenceMatcher(None,key,nt[:len(key)+3]).ratio()
        if h['lv']==2 and re.match(r'^제\s*\d+\s*절',l['t']): s=max(s,0.95 if l['y']/H<0.2 else 0)
        if not best or s>best[0]: best=(s,l)
    s,l=best
    if s<0.75: bad.append((h['p'],h['t'],round(s,2),l['t'][:30]))
    # 줄 상자: 제목 길이만큼만 (뒤에 본문이 이어 붙은 줄 대비)
    w=l['w']
    if len(norm(l['t']))>len(key)+4 and h['lv']>=4:
        w=l['w']*min(1,(len(h['t'])+1)/max(1,len(l['t'])))
    h.update(x=r4(l['x']/W),y=r4(l['y']/H),w=r4(w/W),h=r4(l['h']/H),ocr=l['t'][:40],sc=round(s,2))
    out.append(h)
for b in bad: print('확인',b)
json.dump(out,open('/home/claude/work/heads_r01.json','w'),ensure_ascii=False,indent=0)
for h in out:
    if h.get('sc',1)<0.9 or (h.get('ocr') and len(norm(h['ocr']))>len(norm(h['t']))+4): print(h['p'],h['lv'],h['t'],'|',h.get('ocr'),h.get('sc'))
print(len(out))
