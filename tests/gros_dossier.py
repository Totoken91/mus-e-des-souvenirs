import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); os.makedirs('out',exist_ok=True)
URL='file://'+ROOT+'/dist/Musee%20des%20souvenirs.html'; CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
import asyncio,time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-precise-memory-info'])
        for mob in (False,True):
            kw=dict(viewport={'width':390,'height':780},has_touch=True,is_mobile=True,device_scale_factor=2) if mob else dict(viewport={'width':1100,'height':640})
            c=await b.new_context(**kw); pg=await c.new_page(); logs=[]; pg.on('pageerror',lambda e: logs.append('PAGEERR '+str(e)+(e.stack or '')[:500])); pg.on('console',lambda m: logs.append(m.text[:200]) if m.type=='error' else None)
            await pg.add_init_script("window.__stop=true;localStorage.setItem('musee6-q','low')"); await pg.goto(URL); await pg.wait_for_function("window.__m&&window.__m.S.room",timeout=90000)
            T="async(n)=>{const M=window.__m;let t=performance.now();for(let i=0;i<n;i++){t+=33;M.tick(t);await new Promise(r=>setTimeout(r,5));}}"
            if mob:
                await pg.evaluate(T,6); await pg.screenshot(path='out/m0.png',timeout=60000); await pg.click('#bdemo')
            else:
                t=time.time(); await pg.set_input_files('#dirinput',sys.argv[1] if len(sys.argv)>1 else '/tmp/gros/Disque',timeout=240000); print('import',round(time.time()-t,1))
            t=time.time(); await pg.wait_for_function("!window.__m.S.idle&&window.__m.S.room&&!window.__m.S.busy",timeout=240000); print('prêt',round(time.time()-t,1))
            await pg.evaluate("for(let i=0;i<0;i++);"); await pg.wait_for_timeout(4500); await pg.evaluate("document.querySelector('#help').classList.remove('on')"); await pg.evaluate(T,25); await pg.screenshot(path=f'out/{"m1" if mob else "n0"}.png',timeout=60000)
            if not mob:
                print(await pg.evaluate("(()=>{const S=window.__m.S;return {n:S.folders.length,total:S.root.total,hubs:S.folders.filter(f=>f.hub).length,maxKids:Math.max(...S.folders.map(f=>f.children.length)),maxMedia:Math.max(...S.folders.map(f=>f.media.length)),mem:Math.round(performance.memory.usedJSHeapSize/1e6),kids:S.root.children.map(c=>c.name+':'+c.children.length)}})()"))
                await pg.evaluate("window.__m.goTo(window.__m.S.folders.find(f=>f.name==='À trier'),0,{type:'entrance'},'none')"); await pg.wait_for_timeout(1500); await pg.evaluate(T,25); await pg.screenshot(path='out/n1.png',timeout=60000)
            else: await pg.click('#belev'); await pg.wait_for_timeout(400); await pg.screenshot(path='out/m2.png',timeout=60000)
            print(logs[:5]); await c.close()
        await b.close()
asyncio.run(main())
