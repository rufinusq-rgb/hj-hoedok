import pymupdf as fitz, sys
norm=fitz.open(sys.argv[1]); out=fitz.open()
for i in range(len(norm)):
    t=fitz.open(f'{sys.argv[2]}/p{i:02d}.pdf'); out.insert_pdf(t)
    p=out[-1]
    assert abs(p.rect.width-595)<1 and abs(p.rect.height-841)<1, p.rect
    p.show_pdf_page(p.rect,norm,i,overlay=False)
out.save(sys.argv[3],garbage=3,deflate=True)
