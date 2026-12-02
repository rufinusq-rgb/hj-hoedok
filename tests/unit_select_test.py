import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        page=await (await b.new_context(viewport={'width':1400,'height':950})).new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await page.goto('http://localhost:8765/hj-hoedok/index.html#stay');await page.wait_for_timeout(800)
        await page.set_input_files('#zipIn','/home/claude/test/test_r01c.zip');await page.wait_for_selector('.pb button',timeout=60000);await page.click('.pb button');await page.wait_for_timeout(800)
        await page.goto('http://localhost:8765/hj-hoedok/app.html');await page.wait_for_timeout(5000)
        before=await page.evaluate("JSON.stringify([U.add,U.ov])")
        print('groups',await page.evaluate("buGroups().map(g=>[g.h&&g.h.t,g.ch.map(c=>[c.h.t,c.bs.length,c.kids.length,!!c.sub])])"))
        await page.evaluate("U.menu=true;applyMenu()");await page.click('text=단원 고르기');await page.wait_for_timeout(500)
        await page.screenshot(path='/home/claude/test/u_sheet.png')
        # 제2장 취소소송 (장 줄 체크 = 절 포함)
        await page.click('#sheet label:has-text("제2장 취소소송") input');await page.wait_for_timeout(200)
        await page.click('#sheet label:has-text("제2절 행정조직법") input');await page.wait_for_timeout(200)
        await page.click('#sheet button:has-text("모든 빈칸 풀기")');await page.wait_for_timeout(1500)
        print('bunit',await page.evaluate("U.bunit.map(id=>heads().find(h=>h.id===id).t)"),await page.evaluate("buLabel()"))
        print('in unit',await page.evaluate("items('blanks').filter(inUnit).length"),'closed',await page.evaluate("items('blanks').filter(b=>inUnit(b)&&!opened.has(b.id)).length"))
        for k in range(3):
            await page.evaluate("nextBlank('blank')");await page.wait_for_timeout(300)
        print('opened in unit',await page.evaluate("items('blanks').filter(b=>inUnit(b)&&opened.has(b.id)).map(b=>b.id)"))
        print('sub',await page.inner_text('#sub'))
        await page.screenshot(path='/home/claude/test/u_run.png')
        await page.reload();await page.wait_for_timeout(5000)
        print('after reload',await page.evaluate("U.bunit.length"),await page.evaluate("JSON.stringify([U.add,U.ov])")==before)
        await page.click('text=단원 해제');await page.wait_for_timeout(500)
        print('after clear',await page.evaluate("items('blanks').filter(inUnit).length"),errs);await b.close()
asyncio.run(main())
