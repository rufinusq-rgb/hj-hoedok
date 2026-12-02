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
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        tab,e1=await dev(b,'tab'); pc,e2=await dev(b,'pc')
        await put(tab,'/home/claude/test/old_r01.zip')
        print('drive after old', {k:v[1] for k,v in DRV.items()})
        await tab.evaluate("(async()=>{const a=await window.HJ.Local.all();})()")
        # 태블릿에 기록 하나
        await tab.goto(B+'app.html'); await tab.wait_for_timeout(5000)
        await tab.evaluate("U.add.blanks.push({id:'m-x1',q:'me',mine:1,rk:'r01',lp:13,r:[[.3,.3,.1,.02]],k:[[.3,.3,.1,.02]],chk:false,note:'',t:Date.now()});saveU()"); await tab.wait_for_timeout(1500)
        print('tab ver before', await tab.evaluate("window.HJ.Content.ver('r01')"), 'skips', await tab.evaluate("(D.skips||[]).length"))
        await put(pc,'/home/claude/work/r01/교재_r01.zip')
        print('drive after new', {k:v[1] for k,v in DRV.items()})
        # 태블릿 첫 화면(#stay): 새 판 받기 버튼
        await tab.goto(B+'index.html#stay'); await tab.wait_for_timeout(3000)
        t=await tab.inner_text('#ctRows'); print('tab stay row:', t.split('\n')[0:3])
        # 매일 열기(자동)
        await tab.goto(B+'index.html'); await tab.wait_for_timeout(15000)
        print('tab url', tab.url.split('/')[-1], 'ver', await tab.evaluate("window.HJ.Content.ver('r01')"))
        if 'app.html' in tab.url:
            await tab.wait_for_timeout(4000)
            print('tab skips', await tab.evaluate("(D.skips||[]).length"), 'my blank kept', await tab.evaluate("U.add.blanks.some(b=>b.id==='m-x1')"))
        # PC가 다시 열 때는 올리지 않음(같은 판)
        print('errors', e1, e2); await b.close()
asyncio.run(main())
