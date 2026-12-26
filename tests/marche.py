import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); os.makedirs('out',exist_ok=True)
URL='file://'+ROOT+'/dist/Musee%20des%20souvenirs.html'; CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':320,'height':200}); logs=[]
        pg.on('console',lambda m: logs.append(m.text[:300]) if m.type in('error','warning') and 'GPU stall' not in m.text else None); pg.on('pageerror',lambda e: logs.append('PAGEERR '+str(e)+(e.stack or '')[:400]))
        await pg.add_init_script("window.__stop=true;localStorage.setItem('musee6-q','low')"); await pg.goto(URL); await pg.wait_for_function("window.__m&&window.__m.S.root&&!window.__m.S.busy",timeout=90000)
        for w in 'palais patio bambou tokyo metro ocean glace orbite maison cinema'.split():
            r=await pg.evaluate("""async(w)=>{const M=window.__m,S=M.S;S.idle=false;while(S.busy)await new Promise(r=>setTimeout(r,50));const f=S.folders.find(f=>f.name==='2006 Ski dans les Alpes');f.world=w;await M.goTo(f,0,{type:'entrance'},'none');const p0=M.player.pos.toArray().map(v=>+v.toFixed(1));const lift=!!S.room.lift,n=S.room.n,len=S.room.len,tris=(M.E.renderer.render(M.E.scene,M.E.camera),M.E.renderer.info.render.triangles),calls=M.E.renderer.info.render.calls;let t=performance.now(),k=0;M.keys.add('KeyW');M.keys.add('ShiftLeft');
              for(;k<900&&S.current===f&&!S.busy;k++){t+=50;M.tick(t);if(k%20===0)await new Promise(r=>setTimeout(r,0));}M.keys.clear();const p1=M.player.pos.toArray().map(v=>+v.toFixed(1));while(S.busy)await new Promise(r=>setTimeout(r,50));
              // et par l'ascenseur
              await M.goTo(f,0,{type:'elevator'},'none');const e=M.player.pos.toArray().map(v=>+v.toFixed(1));return [w,'baies',n,'départ',p0,'pas',k,'fin',p1,'asc',lift,e,'tri',tris,'appels',calls].join(' ')}""",w)
            print(r,flush=True)
        print('\n'.join(dict.fromkeys(logs[:10]))); await b.close()
asyncio.run(main())
