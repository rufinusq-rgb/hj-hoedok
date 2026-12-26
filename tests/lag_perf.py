# 성능 측정: 1~12회차+사례·기출, CPU 4배 느리게(태블릿 흉내)
import asyncio,json,sys
sys.path.insert(0,'/home/claude/work/t')
src=open('/home/claude/work/t/check_gichul.py').read()
pre=src[:src.index('async def main')]
exec(pre)
THR=float(sys.argv[1]) if len(sys.argv)>1 else 4
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg,errs=await dev(b,'tab')
        for r in ('r01','r02','r03','r04','r05','r06','r07','r08','r09','r10','r11','r12'): await put(pg,f'/home/claude/work/{r}/교재_{r}.zip')
        for z in ('case1/사례과제1.zip','case2/사례과제2.zip','gichul/기출문제.zip'): await put(pg,'/home/claude/work/'+z)
        cdp=await pg.context.new_cdp_session(pg)
        await cdp.send('Emulation.setCPUThrottlingRate',{'rate':THR})
        t0=await pg.evaluate('performance.now()')
        await pg.goto(B+'app.html'); 
        await pg.wait_for_function("typeof D!=='undefined'&&D&&D.pages&&D.pages.length>400&&PG.length>400",timeout=400000)
        print('boot ms',await pg.evaluate('performance.now()'))
        await pg.wait_for_timeout(3000)
        r=await pg.evaluate('''(async()=>{const T=f=>{const a=performance.now();f();return Math.round(performance.now()-a)};
          // 많이 쓴 사람 흉내: 빈칸 전부 채점, 목차 전부 회독
          for(const b of D.blanks)U.res[b.id]={ok:2,ng:1,last:'ok',t:Date.now(),lastT:Date.now()};for(const h of D.heads)U.reads[h.id]=[Date.now(),Date.now()];
          const out={};out.ujson=Math.round(JSON.stringify(U).length/1024)+'KB';
          out.saveU=T(()=>{saveU()});
          out.renderAll=T(()=>renderAll());
          out.renderTree=T(()=>renderTree());
          out.recallOn=T(()=>setMode('recall'));out.recallOff=T(()=>setMode('recall'));
          out.blankOn=T(()=>setMode('blank'));
          out.mkOn=T(()=>setMK('mine'));out.mkOff=T(()=>setMK(false));
          out.treeActive=T(()=>renderTreeActive(false));
          out.dom=document.getElementsByTagName('*').length;
          return out})()''')
        print(json.dumps(r))
        fr=await pg.evaluate('''(async()=>{const v=$('#viewer');const ts=[];let last=performance.now();let run=true;
          const f=t=>{ts.push(t-last);last=t;if(run)requestAnimationFrame(f)};requestAnimationFrame(f);
          for(let k=0;k<240;k++){v.scrollTop+=200;await new Promise(r=>setTimeout(r,16))}
          await new Promise(r=>setTimeout(r,1500));run=false;
          ts.sort((a,b)=>a-b);
          const cv=PG.filter(p=>p.canvas);const big=cv.filter(p=>p.canvas.width>0).length;
          return {n:ts.length,med:Math.round(ts[ts.length>>1]),p95:Math.round(ts[Math.floor(ts.length*.95)]),max:Math.round(ts[ts.length-1]),long50:ts.filter(x=>x>50).length,canvases:cv.length,bigCanvas:big,dom:document.getElementsByTagName('*').length}})()''')
        print('scroll',json.dumps(fr))
        print('errors',errs); await b.close()
asyncio.run(main())
