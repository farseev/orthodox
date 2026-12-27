import asyncio,sys
from playwright.async_api import async_playwright
L="ru en zh zh-hant ms ta hi id vi th ko ja tl es pt fr de el ar ro my km lo ml".split()
DS=['2026-12-27','2026-12-28','2026-12-31','2027-01-03','2027-01-06','2027-01-07','2027-01-09','2027-01-13']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); c=await b.new_context(viewport={'width':1280,'height':900}); g=await c.new_page(); errs=[]
        g.on('pageerror',lambda e:errs.append(str(e)))
        en={}
        for l in ['en']+[x for x in L if x!='en']:
            bad=[]
            for d in DS:
                await g.goto(f'http://127.0.0.1:8123/calendar.html?date={d}&lang={l}'); await g.wait_for_timeout(350)
                r=await g.evaluate("""()=>({lang:document.documentElement.lang,p:[...document.querySelectorAll('#sec-rubric .tr-t,#sec-rubric .variant-h,#sec-rubric .role,#sec-rubric .sec-note')].map(e=>e.textContent),s:[...document.querySelectorAll('#day .tr-t, main .tr-t')].map(e=>e.textContent),t:document.title,w:document.documentElement.scrollWidth-innerWidth})""")
                if l=='en': en[d]=r
                else:
                    same=[x for x in r['p']+r['s'] if x and x in set(en[d]['p']+en[d]['s']) and any(ch.isalpha() for ch in x)]
                    if l!='ru' and same: bad.append((d,len(same),same[0][:60]))
                if len(r['p'])<5 or r['w']>0: bad.append((d,'few/overflow',len(r['p']),r['w']))
            print(l,r['lang'],bad[:4])
        print('errors',errs[:3]); await b.close()
asyncio.run(main())
