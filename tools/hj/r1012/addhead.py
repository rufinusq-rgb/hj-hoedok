import fitz,json
def add(rk,F,lab,lv,title,starts,maxy=400):
    d=fitz.open(f'/home/claude/work/{rk}/교재_{rk}.pdf'); p=d[lab-F]; bb=None
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']).strip()
            if t.startswith(starts) and l['bbox'][1]<maxy: bb=l['bbox'] if bb is None else (min(bb[0],l['bbox'][0]),min(bb[1],l['bbox'][1]),max(bb[2],l['bbox'][2]),max(bb[3],l['bbox'][3]))
    assert bb,(lab,starts)
    H=json.load(open(f'/home/claude/work/{rk}/heads_{rk}.json'))
    H=[h for h in H if not (h['p']==lab-F and h['t']==title)]
    H.append(dict(p=lab-F,lv=lv,t=title,x=round(bb[0]/595-0.004,4),y=round(bb[1]/841-0.003,4),w=round((bb[2]-bb[0])/595+0.008,4),h=round((bb[3]-bb[1])/841+0.006,4),d=0))
    H.sort(key=lambda h:(h['p'],h['y'])); json.dump(H,open(f'/home/claude/work/{rk}/heads_{rk}.json','w'),ensure_ascii=False); return len(H)
