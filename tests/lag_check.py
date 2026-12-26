import asyncio,json
exec(open('/home/claude/work/t/check_gichul.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg,errs=await dev(b,'tab')
        for r in ('r01','r02','r03','r04'): await put(pg,f'/home/claude/work/{r}/교재_{r}.zip')
        await pg.goto(B+'app.html');await pg.wait_for_function("typeof D!=='undefined'&&D&&D.pages&&PG.length>100",timeout=400000);await pg.wait_for_timeout(2500)
        E=pg.evaluate
        # 1 펜 필기: 30쪽에 한 획 남기고 멀리 갔다 돌아오기
        r=await E("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));jumpTo(30,0);await w(1500);const i=30;
          note(i).strokes.push({c:'#000',w:3,a:1,p:[[.2,.2],[.5,.5]]});saveNote(i);drawStrokes(i);const w1=PG[i].canvas&&PG[i].canvas.width;
          jumpTo(PG.length-3,0);await w(2000);const gone=!PG[i].canvas;const empty=PG.filter(p=>p.canvas&&p.canvas.width>0).length;
          jumpTo(30,0);await w(2000);const back=PG[i].canvas&&PG[i].canvas.width;
          const px=(()=>{const c=PG[i].canvas;const g=c.getContext('2d');const d=g.getImageData(Math.round(c.width*.35),Math.round(c.height*.35),3,3).data;return Math.max(...d)})();
          return {w1,gone,canvasesWithInk:empty,back,ink:px}})()""")
        print('pen',json.dumps(r))
        # 2 빈칸 모드: 연 빈칸이 멀리 갔다 와도 열려 있음
        r=await E("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));setMode('blank');await w(300);
          const b=items('blanks').find(x=>x.p>40&&x.p<60);jumpTo(b.p,0);await w(1500);opened.add(b.id);renderPage(b.p);
          const cnt=()=>PG[b.p].ov.children.length;const c1=cnt();
          jumpTo(Math.min(PG.length-1,b.p+70),0);await w(2000);const c2=cnt();jumpTo(b.p,0);await w(2000);const c3=cnt();
          return {bp:b.p,c1,cleared:c2,c3,stillOpen:opened.has(b.id),dirty:DIRTY.size}})()""")
        print('blank',json.dumps(r))
        # 3 먼 쪽으로 깜빡이 이동
        r=await E("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));jumpTo(PG.length-5,.3,true,[.1,.3,.5,.05]);await w(300);const f1=PG[PG.length-5].ov.querySelectorAll('.flash').length;await w(1500);const f2=PG[PG.length-5].ov.querySelectorAll('.flash').length;return {f1,f2}})()""")
        print('flash',json.dumps(r))
        # 4 스크롤하면 목차 표시가 따라옴
        r=await E("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));renderTree();const v=$('#viewer');v.scrollTop=PG[60].box.offsetTop+200;await w(800);
          const on=[...document.querySelectorAll('#tree .node.on')].map(n=>n.dataset.hid);const pj=[...document.querySelectorAll('.pjump button.on')].map(b=>b.textContent);
          v.scrollTop=PG[5].box.offsetTop+200;await w(800);const on2=[...document.querySelectorAll('#tree .node.on')].map(n=>n.dataset.hid);const pj2=[...document.querySelectorAll('.pjump button.on')].map(b=>b.textContent);
          return {cur:CUR&&CUR.id,on,pj,on2,pj2}})()""")
        print('tree',json.dumps(r))
        # 5 목차 고치면 목차가 바로 바뀜(캐시)
        r=await E("""(()=>{const h=heads().find(x=>x.lv===4);const t0=h.t;patch('heads',h.id,{t:'바뀐제목XYZ'});renderTree();const ok=!!heads().find(x=>x.t==='바뀐제목XYZ')&&document.querySelector('#tree').textContent.includes('바뀐제목XYZ');
          patch('heads',h.id,{t:t0});return {ok,back:heads().find(x=>x.id===h.id).t===t0}})()""")
        print('headcache',json.dumps(r))
        # 6 확대 후 보이는 쪽 계산
        r=await E("""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));U.zoom=1.6;sizePages();await w(300);const v=$('#viewer');v.scrollTop=PG[40].box.offsetTop+10;await w(300);
          const vp=visiblePages();const real=PG.map((p,i)=>i).filter(i=>{const b=PG[i].box;return b.offsetTop<v.scrollTop+v.clientHeight-60&&b.offsetTop+b.offsetHeight>v.scrollTop+60});U.zoom=1;sizePages();return {vp,real}})()""")
        print('zoom',json.dumps(r))
        print('errors',errs);await b.close()
asyncio.run(main())
