import json,os,collections,re
R=['r%02d'%i for i in range(1,13)]
prev=None
for rk in R:
    d=json.load(open(f'{rk}/pkg/data/{rk}.json')); P=len(d['pages'])
    labs=[p['label'] for p in d['pages']]
    nums=[int(x) for x in labs if x.isdigit()]
    issues=[]
    # page images
    for p in d['pages']:
        f=f"{rk}/pkg/pages/{rk}/p{p['i']:02d}.jpg"
        if not os.path.exists(f): issues.append('noimg '+f)
    if nums and nums!=list(range(nums[0],nums[0]+len(nums))): issues.append('label gap')
    if prev is not None and nums and nums[0]!=prev+1: issues.append(f'round gap prev {prev} first {nums[0]}')
    if nums: prev=nums[-1]
    def chkbox(r,tag):
        x,y,w,h=r
        if not(0<=x<=1 and 0<=y<=1 and 0<w<=1 and 0<h<=0.2 and x+w<=1.01 and y+h<=1.01): issues.append(f'{tag} box {r}')
    ids=collections.Counter(b['id'] for b in d['blanks'])
    for k,v in ids.items():
        if v>1: issues.append('dup blank '+k)
    for b in d['blanks']:
        if not(0<=b['p']<P): issues.append('blank page '+b['id'])
        for r in b['r']: chkbox(r,b['id'])
        if b['r']==[]: issues.append('empty '+b['id'])
    # overlapping identical blanks
    seen=collections.defaultdict(list)
    for b in d['blanks']:
        for r in b['r']: seen[(b['p'],round(r[0],2),round(r[1],2))].append(b['id'])
    for k,v in seen.items():
        if len(v)>1: issues.append(f'overlap {v}')
    for h in d['heads']:
        if not(0<=h['p']<P): issues.append('head page '+h['t'])
        if 'r' in h and h['r']: chkbox(h['r'],'head '+h['t'][:10])
    # head order
    hs=sorted(d['heads'],key=lambda h:(h['p'],h['y']))
    if [h['t'] for h in hs]!=[h['t'] for h in d['heads']]: issues.append('heads not sorted')
    for s in d.get('stats',[]):
        if not(0<=s['p']<P): issues.append('stat page')
    st=d.get('remind',{}).get('steps',[])
    for s in st:
        if not(0<=s['p']<P): issues.append('remind page '+s['q'][:10])
    for t in d.get('tnotes',[]):
        if not(0<=t['p']<P): issues.append('tn page')
    for s in d.get('skips',[]):
        if not(0<=s['p']<P): issues.append('skip page')
    srch=d['search']; sp=collections.Counter(x[0] for x in srch)
    empty=[i for i in range(P) if sp[i]==0]
    print(rk,d.get('ver'),labs[0],'~',labs[-1],'pg',P,'heads',len(d['heads']),'bl',len(d['blanks']),'st',len(d.get('stats',[])),'sk',len(d.get('skips',[])),'rm',len(st),'tn',len(d.get('tnotes',[])),'nosearch',[labs[i] for i in empty])
    for x in issues[:15]: print('   !',x)
    if len(issues)>15: print('   ...',len(issues))
