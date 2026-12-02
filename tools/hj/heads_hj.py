# 행쟁 교재: 목차 형광펜이 없으므로 OCR 줄의 번호 모양·글자 크기로 목차 단계를 정한다
# lv0 편, 1 장, 2 절, 3 항, 4 Ⅰ, 5 1., 6 (1)
import pymupdf as fitz, re, json, sys
W,H=595.0,841.0; r4=lambda v:round(v,4)
ROM=['Ⅰ','Ⅱ','Ⅲ','Ⅳ','Ⅴ','Ⅵ','Ⅶ','Ⅷ','Ⅸ','Ⅹ']
def lines(p):
    out=[]
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']).strip()
            if not t: continue
            sz=max(s['size'] for s in l['spans']); x0,y0,x1,y1=l['bbox']
            out.append(dict(t=t,sz=sz,x=x0,y=y0,w=x1-x0,h=y1-y0))
    out.sort(key=lambda l:(l['y'],l['x'])); return out
def detect(pdf, body_from, skip=()):
    d=fitz.open(pdf); heads=[]
    for i in range(body_from,len(d)):
        if i in skip: continue
        for l in lines(d[i]):
            t=l['t']; sz=l['sz']; yr=l['y']/H
            if yr<0.06 or yr>0.9 or l['x']/W>0.3: continue
            box=lambda: dict(x=r4(l['x']/W),y=r4(l['y']/H),w=r4(l['w']/W),h=r4(l['h']/H))
            m=re.match(r'^제\s*(\d+)\s*항\s*(.+)$',t)
            if m and sz>=13: heads.append(dict(p=i,lv=3,t=f'제{m[1]}항 {m[2].strip()}',**box())); continue
            m=re.match(r'^제\s*(\d+)\s*절\s*(.*)$',t)
            if m and sz>=11 and len(t)<25: heads.append(dict(p=i,lv=2,t=f'제{m[1]}절 {m[2].strip()}'.strip(),**box())); continue
            m=re.match(r'^제\s*(\d+)\s*장\s*(.*)$',t)
            if m and sz>=18: heads.append(dict(p=i,lv=1,t=f'제{m[1]}장 {m[2].strip()}'.strip(),**box())); continue
            m=re.match(r'^(\d+)\s*[\.,]\s*(\S.*)$',t)
            if m and 11.4<=sz<=13.8 and len(t)<60: heads.append(dict(p=i,lv=5,t=f'{m[1]}. {m[2].strip()}',**box())); continue
            m=re.match(r'^\((\d+)\)\s*(\S.*)$',t)
            if m and 11.1<=sz<=12.9 and len(t)<45: heads.append(dict(p=i,lv=6,t=f'({m[1]}) {m[2].strip()}',**box())); continue
            m=re.match(r'^([IVⅠ-Ⅹl1\[\]|피]{1,4})\s*\.?\s*([가-힣(].*)$',t)
            if m and sz>=13.0 and len(t)<45: heads.append(dict(p=i,lv=4,t='? '+m[2].strip(),**box())); continue
    # 로마 숫자: 항(lv3) 또는 상위가 바뀌면 Ⅰ부터 다시
    n=0
    for h in heads:
        if h['lv']<=3: n=0
        elif h['lv']==4: n+=1; h['t']=ROM[n-1]+' '+h['t'][2:]
    return heads
if __name__=='__main__':
    hs=detect(sys.argv[1],int(sys.argv[2]))
    for h in hs: print(h['p'],h['lv'],'  '*(h['lv']-1)+h['t'],h['x'],h['y'])
    print(len(hs))
