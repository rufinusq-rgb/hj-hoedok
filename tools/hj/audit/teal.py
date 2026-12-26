import json,numpy as np
from PIL import Image
from scipy import ndimage
out=[]
for i in range(1,13):
    rk='r%02d'%i; d=json.load(open(f'{rk}/pkg/data/{rk}.json'))
    for p in d['pages']:
        if not p['label'].isdigit(): continue
        j=p['i']; a=np.asarray(Image.open(f'{rk}/pkg/pages/{rk}/p{j:02d}.jpg').convert('RGB')).astype(np.int16)
        H,W,_=a.shape; R,G,B=a[...,0],a[...,1],a[...,2]
        m=(R<90)&(G-R>35)&(B-R>35)
        lab,n=ndimage.label(m)
        for sl in ndimage.find_objects(lab):
            h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
            if 28<=h<=46 and 28<=w<=46 and sl[1].start<0.25*W:
                fill=m[sl].mean()
                if fill<0.5: continue
                y=sl[0].start/H
                hs=[h for h in d['heads'] if h['p']==j and abs(h['y']-y)<0.02]
                if not hs: out.append(dict(rk=rk,p=j,lab=p['label'],k='teal',y=round(y,4),h=round(h/H,4),x=round(sl[1].start/W,3),w=0.6))
print(len(out)); json.dump(out,open('aud/teal.json','w'))
for o in out: print(o['rk'],o['lab'],o['y'])
