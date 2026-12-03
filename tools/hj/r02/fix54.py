import pymupdf as fitz
norm=fitz.open('norm.pdf'); out=fitz.open()
for i in range(len(norm)):
    if len(norm[i].get_text().strip())>500:          # 원래 글자층이 있는 쪽(54쪽)은 OCR을 얹지 않음
        out.insert_pdf(norm,from_page=i,to_page=i); continue
    t=fitz.open(f'ocr/p{i:02d}.pdf'); out.insert_pdf(t); p=out[-1]
    p.show_pdf_page(p.rect,norm,i,overlay=False)
out.save('교재_r02_ocr.pdf',garbage=3,deflate=True)
print([len(p.get_text()) for p in out][-3:])
