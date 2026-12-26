import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); os.makedirs('out',exist_ok=True)
URL='file://'+ROOT+'/dist/Musee%20des%20souvenirs.html'; CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
import asyncio,base64
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1100,'height':640}); logs=[]
        pg.on('console',lambda m: logs.append(m.text[:300]) if m.type in('error','warning') and 'GPU stall' not in m.text else None); pg.on('pageerror',lambda e: logs.append('PAGEERR '+str(e)+(e.stack or '')[:500]))
        await pg.add_init_script("window.__stop=true;localStorage.setItem('musee6-q','low')")
        await pg.goto(URL); await pg.wait_for_function("window.__m&&window.__m.S.room",timeout=90000)
        T="async(n)=>{const M=window.__m;let t=performance.now();for(let i=0;i<n;i++){t+=33;M.tick(t);await new Promise(r=>setTimeout(r,5));}}"
        await pg.evaluate(T,20); await pg.screenshot(path='out/u0.png',timeout=60000)
        await pg.click('#bdemo'); await pg.wait_for_function("!window.__m.S.idle&&window.__m.S.room&&!window.__m.S.busy",timeout=90000); await pg.evaluate(T,30); await pg.wait_for_timeout(500); await pg.screenshot(path='out/u1.png',timeout=60000)
        # porte : clic d'action et traversée
        print(await pg.evaluate("(()=>{const {S,doAction}=window.__m;const t=S.room.triggers.find(t=>t.action.type==='door'&&t.action.to.parent===S.current);window.__m.player.pos.copy(t.pos).addScaledVector(t.normal,3.4);window.__m.player.yaw=Math.atan2(t.normal.x,t.normal.z);window.__m.camPose();return [S.room.triggers.length,t.action.label]})()"))
        await pg.evaluate(T,2); await pg.screenshot(path='out/u2.png',timeout=60000)
        await pg.evaluate("(()=>{const {S,doAction}=window.__m;const t=S.room.triggers.find(t=>t.action.type==='door'&&t.action.to.parent===S.current);doAction(t.action)})()"); await pg.evaluate(T,40)
        await pg.wait_for_function("!window.__m.S.busy",timeout=60000); print('dans',await pg.evaluate("[window.__m.S.current.name,window.__m.S.room.world]"))
        # marcher jusqu'au bout et sortir par la porte nord
        await pg.evaluate("(()=>{const M=window.__m;const a=M.S.room.anchors.find(a=>a.kind==='next');M.player.pos.copy(a.pos).addScaledVector(a.nrm,4);M.player.pos.y=0;M.player.yaw=Math.atan2(a.nrm.x,a.nrm.z);M.keys.add('KeyW')})()"); await pg.evaluate(T,110); await pg.evaluate("window.__m.keys.clear()"); await pg.wait_for_function("!window.__m.S.busy",timeout=60000); print('puis',await pg.evaluate("[window.__m.S.current.name,window.__m.S.room.world]"))
        await pg.keyboard.press('e'); await pg.wait_for_timeout(400); await pg.screenshot(path='out/u3.png',timeout=60000)
        await pg.fill('#esearch','bretagne'); await pg.wait_for_timeout(200); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(1900); await pg.screenshot(path='out/u4.png',timeout=60000)
        await pg.wait_for_function("!window.__m.S.busy",timeout=60000); print('ascenseur',await pg.evaluate("[window.__m.S.current.name,window.__m.S.room.world,window.__m.S.current.children.map(c=>c.name)]"))
        await pg.evaluate("(()=>{const S=window.__m.S;const f=S.folders.find(f=>!f.hub);window.__m.doAction({type:'media',media:f.media[3]})})()"); await pg.wait_for_timeout(1200); await pg.screenshot(path='out/u5.png',timeout=60000); await pg.keyboard.press('Escape')
        print('\n'.join(dict.fromkeys(logs[:15]))); await b.close()
asyncio.run(main())
