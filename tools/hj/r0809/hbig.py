import fitz,sys
pdf,F=sys.argv[1],int(sys.argv[2]); d=fitz.open(pdf)
for i,p in enumerate(d):
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']).strip(); sz=max(s['size'] for s in l['spans'])
            if t and sz>=13.3 and l['bbox'][0]<200 and '행정소송' != t[-4:]: print(i+F,round(l['bbox'][1]),round(sz,1),round(l['bbox'][0]),t[:60])
