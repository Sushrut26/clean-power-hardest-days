# usage: python3 shots.py <page url> <output folder> <log .txt>
import sys,asyncio,os
from playwright.async_api import async_playwright
async def main():
    url,out,log=sys.argv[1:4];os.makedirs(out,exist_ok=True);f=open(log,'w')
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1200,'height':900},color_scheme='light',device_scale_factor=1.5)
        err=[];pg.on('pageerror',lambda e:err.append(str(e)));await pg.goto(url);await pg.wait_for_timeout(4000);await pg.locator('select').first.select_option(label='Texas (ERCOT)');await pg.wait_for_timeout(8000)
        await pg.screenshot(path=f'{out}/top.png')
        for name,sel in (('plan','#ans'),('lines',':is(h2,h3):has-text("Which line would you")'),('datacenter','h2:has-text("Plug in a data center")'),('freeze','h2:has-text("The 2021 freeze")'),('nextyear',':is(h2,h3,h4):has-text("next year is worse")')):
            try:
                y=await pg.locator(sel).first.evaluate("e=>e.getBoundingClientRect().top+scrollY")
                await pg.evaluate(f"scrollTo(0,{y-24})");await pg.wait_for_timeout(2500)
                await pg.screenshot(path=f'{out}/{name}.png');print('ok',name,y,file=f)
            except Exception as e:print('fail',name,str(e)[:200],file=f)
        print('errors',err,file=f);await b.close()
asyncio.run(main())
