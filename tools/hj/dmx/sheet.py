import json,sys
from PIL import Image,ImageDraw,ImageFont
res=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'place.json'))
F=ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf',22) if __import__('os').path.exists('/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf') else ImageFont.load_default()
tiles=[]
for r in res:
    T=r['t']
    if not T: tiles.append((r,None));continue
    byp={}
    for i,t in enumerate(T):byp.setdefault(t['lp'],[]).append((i,t))
    ims=[]
    for p,L in byp.items():
        im=Image.open(f"/home/claude/work/{r['rk']}/pkg/pages/{r['rk']}/p{p:02d}.jpg").convert('RGB');W,H=im.size;d=ImageDraw.Draw(im)
        y0=min(t['r'][1] for _,t in L)-.01;y1=max(t['r'][1]+t['r'][3] for _,t in L)+.01
        for i,t in L:
            x,y,w,h=t['r'];d.rectangle([x*W-2,y*H-2,(x+w)*W+2,(y+h)*H+2],outline=(255,0,0),width=3);d.text((x*W,y*H-24),str(i+1),fill=(255,0,0),font=F)
        c=im.crop((int(.05*W),int(max(0,y0-.02)*H),int(.95*W),int(min(1,y1)*H)))
        if c.height>700:c=c.resize((int(c.width*700/c.height),700))
        ims.append(c)
    hh=sum(i.height for i in ims)+40;wd=max(i.width for i in ims);t=Image.new('RGB',(wd,hh),'white');dd=ImageDraw.Draw(t)
    dd.text((5,5),f"#{r['k']} {r['dm']}  miss={''.join(r['miss'])}",fill=(0,0,200),font=F);y=40
    for i in ims:t.paste(i,(0,y));y+=i.height
    tiles.append((r,t))
n=0
for s in range(0,len(tiles),4):
    grp=[t for _,t in tiles[s:s+4] if t is not None]
    if not grp:continue
    sc=[g.resize((1100,int(g.height*1100/g.width))) for g in grp]
    S=Image.new('RGB',(1100,sum(g.height for g in sc)+10*len(sc)),'gray');y=0
    for g in sc:S.paste(g,(0,y));y+=g.height+10
    S.save(f'chk/s{s//4:02d}.jpg',quality=70);n+=1
print(n)
