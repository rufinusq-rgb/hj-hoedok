import json,sys
from PIL import Image,ImageDraw
items=json.load(open(sys.argv[1])); pre=sys.argv[2]; per=int(sys.argv[3]) if len(sys.argv)>3 else 18
D={}
def dat(rk):
    if rk not in D: D[rk]=json.load(open(f'/home/claude/work/{rk}/pkg/data/{rk}.json'))
    return D[rk]
cells=[]
for n,o in enumerate(items):
    d=dat(o['rk']); im=Image.open(f"/home/claude/work/{o['rk']}/pkg/pages/{o['rk']}/p{o['p']:02d}.jpg").convert('RGB'); W,H=im.size
    dr=ImageDraw.Draw(im)
    for x in d['search']:
        if x[0]==o['p'] and abs(x[2]-o['y'])<0.06: dr.rectangle([x[1]*W,x[2]*H,(x[1]+x[3])*W,(x[2]+x[4])*H],outline=(0,90,255),width=2)
    y0=max(0,int((o["y"]-0.004)*H)); y1=min(H,int((o["y"]+o["h"]+0.004)*H))
    c=im.crop((0,y0,W,y1)); c=c.resize((900,int(c.height*900/W)))
    cells.append((f"{n} {o['rk']} {o['lab']} {o['k']}",c))
for s in range(0,len(cells),per):
    ch=cells[s:s+per]; Ht=sum(c.height+18 for _,c in ch)
    o=Image.new('RGB',(900,Ht),'white'); dr=ImageDraw.Draw(o); y=0
    for l,c in ch: dr.text((2,y+2),l,fill='red'); o.paste(c,(0,y+16)); y+=c.height+18
    o.save(f'{pre}{s//per}.png')
print((len(cells)+per-1)//per)
