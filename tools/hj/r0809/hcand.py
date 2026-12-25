import fitz,sys,re
pdf,F=sys.argv[1],int(sys.argv[2])
d=fitz.open(pdf)
pat=re.compile(r'^(제\s*\d+\s*[편장절항]|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]|[0-9]{1,2}\s*\.|\(\s*\d+\s*\)|[1ㅍ파▪■VIⅡ]\s?\S)')
for i,p in enumerate(d):
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']).strip(); sz=max(s['size'] for s in l['spans'])
            if not t: continue
            x,y=l['bbox'][0],l['bbox'][1]
            if x>200: continue
            if pat.match(t) and len(t)<70 and not re.search(r'[다]\.?$',t):
                print(i+F,round(y),round(sz,1),round(x),t)
