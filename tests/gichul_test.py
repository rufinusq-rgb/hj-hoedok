# 교재 묶음 새 판: 기기 A가 새 판(ver 있음)을 넣어 드라이브에 올리면, 옛 판(ver 없음)을 가진 기기 B가 매일 열 때 자동으로 받는다. 기록은 그대로.
# 필요: /home/claude/test/old_r01.zip(ver 없는 판), /home/claude/work/r01/교재_r01.zip(ver 있는 판)
import asyncio,base64
from playwright.async_api import async_playwright
B='http://localhost:8765/hj-hoedok/'
DRV={}
FAKE="""(()=>{let _hj;Object.defineProperty(window,'HJ',{configurable:true,get(){return _hj},set(I){_hj=I;
I.Drive.token=()=>'tok';I.Drive.configured=()=>true;
I.Drive.list=async()=>JSON.parse(await window.fkList());I.Drive.find=async n=>(JSON.parse(await window.fkList())).find(f=>f.name===n)||null;
I.Drive.saveBlob=async(n,b,m,props)=>{const d=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)});await window.fkPut(n,d,JSON.stringify(props||{}));return n};
I.Drive.readBlob=async(id)=>{const d=await window.fkGet(id);return await (await fetch(d)).blob()};
I.Sync.push=async()=>Date.now();I.Sync.pull=async()=>({action:'none'});I.Patches.sync=async()=>({up:0,down:0});}})})();"""
async def dev(b,name):
    ctx=await b.new_context(viewport={'width':1200,'height':900}); await ctx.add_init_script(FAKE)
    await ctx.expose_function('fkList',lambda: __import__('json').dumps([{'id':k,'name':k,'size':len(v[0]),'modifiedTime':'2026-12-03T00:00:00Z','appProperties':v[1]} for k,v in DRV.items()]))
    await ctx.expose_function('fkPut',lambda n,d,p: DRV.__setitem__(n,(d,__import__('json').loads(p))))
    await ctx.expose_function('fkGet',lambda n: DRV[n][0])
    page=await ctx.new_page(); errs=[]; page.on('pageerror',lambda e:errs.append(str(e))); page.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    return page,errs
async def put(page,zp):
    await page.goto(B+'index.html#stay'); await page.wait_for_timeout(1500)
    await page.set_input_files('#zipIn',zp)
    for _ in range(120):
        await page.wait_for_timeout(1000)
        if '보관 완료' in await page.inner_text('body'): break
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg,errs=await dev(b,'tab')
        for r in ('r01','r02','r03','r04','r05','r06','r07','r08','r09','r10','r11','r12'): await put(pg,f'/home/claude/work/{r}/교재_{r}.zip')
        await put(pg,'/home/claude/work/case1/사례과제1.zip'); await put(pg,'/home/claude/work/case2/사례과제2.zip'); await put(pg,'/home/claude/work/gichul/기출문제.zip')
        print('drive',len(DRV))
        await pg.goto(B+'app.html'); await pg.wait_for_timeout(7000)
        print(await pg.evaluate("JSON.stringify({pages:D.pages.length,heads:D.heads.length,blanks:D.blanks.length,stats:(D.stats||[]).length,skips:(D.skips||[]).length,remind:(D.remind||[]).length,tn:(D.tnotes||[]).length,first:D.pages[0].label,last:D.pages[D.pages.length-1].label})"))
        print(await pg.evaluate("JSON.stringify(D.rounds.map(r=>[r.key,r.range,r.start,r.n]))"))
        print(await pg.evaluate("JSON.stringify({pr:D.heads.filter(h=>h.pr).map(h=>h.t),bq:Object.entries(D.blanks.reduce((a,b)=>{const k=String(b.q).split('-')[0];a[k]=(a[k]||0)+1;return a},{})),quiz:D.quiz&&D.quiz.title,items:D.quiz&&D.quiz.items.map(i=>[i.q,i.no,i.ask.length,i.ans.length]),qspans:(D.qspans||[]).map(s=>[s.q,s.p]),vis:getComputedStyle(document.querySelector('#quizBtn')).display, b3:D.blanks.filter(b=>String(b.q).startsWith('4-')).length})"))
        print(await pg.evaluate("JSON.stringify({btn:document.querySelector('#quizBtn').textContent,title:D.quiz.title,n:D.quiz.items.length,g:D.quiz.items.filter(i=>i.iss).length,unres:D.quiz.items.filter(i=>i.iss).flatMap(i=>i.iss).filter(x=>!issHead(x)).length,gc:Object.keys(gcMap()).length,top:Object.entries(gcMap()).sort((a,b)=>b[1].length-a[1].length).slice(0,8).map(([k,v])=>[D.heads.find(h=>h.id===k).t,v.length])})"))
        await pg.evaluate('openQuiz()'); await pg.wait_for_timeout(800); await pg.screenshot(path='/tmp/g1.png')
        await pg.evaluate("U.qPart='기출';openQuiz()"); await pg.wait_for_timeout(600); await pg.screenshot(path='/tmp/g2.png')
        await pg.evaluate("openQuiz(D.quiz.items.find(i=>i.lb==='35회 1번').q)"); await pg.wait_for_timeout(800)
        await pg.click('#sheet button:has-text("답 보기")'); await pg.wait_for_timeout(600); await pg.screenshot(path='/tmp/g3.png',full_page=False)
        await pg.evaluate("document.querySelector('#sheet .sb').scrollTop=99999"); await pg.wait_for_timeout(300); await pg.screenshot(path='/tmp/g4.png')
        await pg.click('.iss button >> nth=0'); await pg.wait_for_timeout(1500); print('after jump sheet hidden',await pg.evaluate("$('#sheet').hidden"), await pg.evaluate("CUR&&CUR.t"))
        await pg.evaluate("$('#sheet').hidden=true;U.bkMode=true;renderTree()"); await pg.wait_for_timeout(500)
        await pg.screenshot(path='/tmp/g5.png')
        await pg.evaluate("openBlank(D.heads.find(h=>h.t.startsWith('제2항 원고적격')))"); await pg.wait_for_timeout(800)
        box=await pg.evaluate("(()=>{const r=document.querySelector('.bkpad canvas').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
        await pg.mouse.move(box[0]+40,box[1]+40); await pg.mouse.down(); 
        for k in range(20): await pg.mouse.move(box[0]+40+k*12,box[1]+40+(k%5)*6)
        await pg.mouse.up()
        await pg.screenshot(path='/tmp/g6.png')
        await pg.click('#sheet button:has-text("정답 보기")'); await pg.wait_for_timeout(600); await pg.screenshot(path='/tmp/g7.png')
        await pg.click('.qj button.o'); await pg.wait_for_timeout(800); print('bres',await pg.evaluate("JSON.stringify(U.bres)"), await pg.evaluate("document.querySelector('#sheet h2')&&document.querySelector('#sheet h2').textContent"))
        await pg.evaluate("$('#sheet').hidden=true;renderTree()"); await pg.wait_for_timeout(300)
        await pg.evaluate("openQuiz(null,gcMap()[D.heads.find(h=>h.t.startsWith('1. 허용범위(허용한계)')).id].map(i=>i.q))"); await pg.wait_for_timeout(500); await pg.screenshot(path='/tmp/g8.png')
        await pg.screenshot(path='/tmp/a1.png')
        print('errors',errs); await b.close()
asyncio.run(main())
