# tesseract hOCR 글자 상자(300dpi, 595x841 쪽) → Book.chars와 같은 꼴
import re, html
S=72/300
def chars(path):
    t=open(path,encoding='utf-8').read(); out=[]; li=-1
    for lm in re.finditer(r"<span class='ocr_(?:line|caption|textfloat|header)'[^>]*title=\"bbox (\d+) (\d+) (\d+) (\d+)[^\"]*\">(.*?)(?=<span class='ocr_(?:line|caption|textfloat|header)'|</div>\s*</div>|\Z)",t,re.S):
        li+=1; lb=tuple(int(v)*S for v in lm.groups()[:4])
        for cm in re.finditer(r"<span class='ocrx_cinfo' title='x_bboxes (\d+) (\d+) (\d+) (\d+)[^']*'>([^<]*)</span>",lm.group(5)):
            c=html.unescape(cm.group(5))
            if c.strip(): out.append((c,tuple(int(v)*S for v in cm.groups()[:4]),li,lb))
    out.sort(key=lambda c:((c[3][1]+c[3][3])/2,c[2],c[1][0]))
    # 줄 번호를 정렬 순서로 다시
    m={};
    for c in out: m.setdefault(c[2],len(m))
    return [(c[0],c[1],m[c[2]],c[3]) for c in out]
