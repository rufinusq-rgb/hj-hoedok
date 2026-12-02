# 빠른 회독에서 건너뛸 상자 찾기: 판례 상자(판례 N …), 기출·사례 문제 상자([제N회 …])
# 상자 첫 줄 글자로 시작을 찾고, 그 줄 왼쪽 바로 옆(상자 안쪽 여백) 세로줄의 바탕색을 따라 내려가 상자 끝을 찾는다.
import pymupdf as fitz, numpy as np, re, sys, json
W,H=595.0,841.0; r4=lambda v:round(v,4); DPI=100; S=DPI/72
def find(pdf,pages):
    d=fitz.open(pdf); out=[]
    for i in pages:
        pg=d[i]; pm=pg.get_pixmap(dpi=DPI,colorspace=fitz.csGRAY); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width)
        L=[]
        for b in pg.get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                t=''.join(s['text'] for s in l['spans']).strip()
                if t: L.append((l['bbox'],t))
        for bb,t in L:
            if re.match(r'^판례\s*\d',t): k='판례'
            elif re.match(r'^\[제\s*\d+회',t): k='기출'
            else: continue
            x=int((bb[0]-3)*S); y=int((bb[1]+2)*S)
            col=a[:,max(0,x-2):x+1].min(axis=1)  # 세로줄(3px)의 가장 밝은 값 대신 어두운 값 → 글자 없는 여백이라 바탕색
            bg=int(np.median(a[y:y+int(8*S),max(0,x-2):x+1]))
            if bg>=250:   # 왼쪽이 흰색이면 상자 바탕이 없는 형식 → 다음 시작 줄 또는 빈 줄까지
                bg=None
            yy=y; white=0
            while yy<pm.height-1:
                v=int(np.median(a[yy,max(0,x-2):x+1]))
                if (bg is not None and v>=250) or (bg is None and False): white+=1
                else: white=0
                if white>int(4*S): break
                yy+=1
            y1=(yy-white)/S
            if k=='판례' or bg is None:   # 바탕이 거의 흰 상자: 들여 쓴 글 줄이 이어지는 데까지
                y1=bb[3]; lx=bb[0]
                for b2,t2 in sorted(L,key=lambda z:z[0][1]):
                    if b2[1]<=bb[1]+1: continue
                    if b2[1]-y1>14 or b2[0]<lx-6 or b2[1]>H*0.9: break
                    y1=b2[3]
            out.append(dict(p=i,k=k,y=r4((bb[1]-4)/H),h=r4((y1-bb[1]+6)/H),x=r4((bb[0]-10)/W),t=t[:40]))
        # 앞쪽 상자가 쪽 끝까지 이어졌으면 이 쪽 위에도 이어지는 부분이 있다
        prev=[r for r in out if r['p']==i-1 and r['k']=='기출']
        if prev and L:
            top=min((bb for bb,t in L if bb[1]/H>0.08),key=lambda b:b[1])
            x=int((top[0]-3)*S); yy=int(top[1]*S); white=0
            if int(np.median(a[yy+2:yy+int(8*S),max(0,x-2):x+1]))>=250: prev=None
            while prev and yy<pm.height-1:
                v=int(np.median(a[yy,max(0,x-2):x+1]))
                white=white+1 if v>=250 else 0
                if white>int(4*S): break
                yy+=1
            y1=(yy-white)/S
            if prev and y1-top[1]>20: out.append(dict(p=i,k='기출',y=r4((top[1]-4)/H),h=r4((y1-top[1]+6)/H),x=r4((top[0]-10)/W),t='(앞쪽에서 이어짐)'))
    # 같은 상자 안에 시작 줄이 둘이면(기출 여러 개가 한 상자) 합침
    out.sort(key=lambda r:(r['p'],r['y'])); m=[]
    for r in out:
        if m and m[-1]['p']==r['p'] and r['y']<m[-1]['y']+m[-1]['h']-0.005 and m[-1]['k']==r['k']:
            m[-1]['h']=r4(max(m[-1]['y']+m[-1]['h'],r['y']+r['h'])-m[-1]['y']); continue
        m.append(r)
    return m
if __name__=='__main__':
    R=find(sys.argv[1],range(int(sys.argv[2]),int(sys.argv[3])))
    for r in R: print(r)
    json.dump(R,open(sys.argv[4],'w'),ensure_ascii=False)
