import pymupdf as fitz, sys
src=fitz.open(sys.argv[1]); out=fitz.open()
for i in range(len(src)):
    p=out.new_page(width=595,height=841); p.show_pdf_page(p.rect,src,i)  # keeps aspect, centred
out.save(sys.argv[2],garbage=3,deflate=True)
o=fitz.open(sys.argv[2])
for i,p in enumerate(o):
    p.get_pixmap(matrix=fitz.Matrix(300/72,300/72),alpha=False).save(f'{sys.argv[3]}/p{i:02d}.png')
