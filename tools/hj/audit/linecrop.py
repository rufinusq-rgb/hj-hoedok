import json,sys,re,collections
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'/home/claude/work/t')
rk=sys.argv[1]; j=int(sys.argv[2]); which=sys.argv[3] if len(sys.argv)>3 else 'flag'
d=json.load(open(f'/home/claude/work/{rk}/pkg/data/{rk}.json'))
lines=[x for x in d['search'] if x[0]==j]
tri=json.load(open('/tmp/tri.json')) if which=='flag' else None
im=Image.open(f'/home/claude/work/{rk}/pkg/pages/{rk}/p{j:02d}.jpg'); W,H=im.size
sel=[]
for li,x in enumerate(lines):
    if which=='all' or any(tri.get(s[q:q+2],0)==0 for s in re.findall('[가-힣]+',x[5]) for q in range(len(s)-1)): sel.append(li)
rows=[]
for li in sel:
    x=lines[li]; y0=max(0,int((x[2]-0.004)*H)); y1=min(H,int((x[2]+x[4]+0.004)*H))
    rows.append((li,im.crop((int(0.03*W),y0,int(0.98*W),y1))))
F=ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumGothic.ttf',16) if __import__('os').path.exists('/usr/share/fonts/truetype/nanum/NanumGothic.ttf') else None
tot=sum(r.height+4 for _,r in rows)
o=Image.new('RGB',(W+40,tot+4),'white'); dr=ImageDraw.Draw(o); y=2
for li,r in rows:
    o.paste(r,(40,y)); dr.text((2,y+2),str(li),fill='red',font=F); y+=r.height+4
o.save(sys.argv[4] if len(sys.argv)>4 else '/tmp/lc.png')
for li in sel: print(li,lines[li][5])
