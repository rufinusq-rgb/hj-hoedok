# 검수: OCR 쪽 search 줄 글자 고침. FIX[rk][page index] = {line index: text}
import json,sys
FIX=json.load(open('/home/claude/work/t/fix_search.json'))
for rk,pages in FIX.items():
    f=f'/home/claude/work/{rk}/pkg/data/{rk}.json'; d=json.load(open(f))
    for j,m in pages.items():
        L=[x for x in d['search'] if x[0]==int(j)]
        for li,t in m.items(): L[int(li)][5]=t
    json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':')); print(rk,sum(len(m) for m in pages.values()))
