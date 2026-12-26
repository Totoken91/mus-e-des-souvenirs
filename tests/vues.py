import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); os.makedirs('out',exist_ok=True)
URL='file://'+ROOT+'/dist/Musee%20des%20souvenirs.html'; CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
# captures : python3 tests/vues.py monde[:vue,...] ...   vue = x,z(depuis l'entrée),yaw°,pitch°[,eye]
import asyncio,sys,json,time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1200,'height':700}); logs=[]
        pg.on('console',lambda m: logs.append(m.text[:700]) if m.type in('error','warning') and 'GPU stall' not in m.text else None); pg.on('pageerror',lambda e: logs.append('PAGEERR '+str(e)+(e.stack or '')[:600]))
        await pg.add_init_script("window.__stop=true;window.__tr=1;localStorage.setItem('musee6-q','high')")
        await pg.goto(URL); await pg.wait_for_function("window.__m&&window.__m.S.root",timeout=60000)
        await pg.evaluate("document.querySelector('#start').style.display='none'; document.querySelector('#fade').style.display='none'")
        for a in sys.argv[1:]:
            w,_,vs=a.partition(':'); vs=[v for v in vs.split('/') if v] or ['0,0,0,3']
            await pg.evaluate("""async (w)=>{const M=window.__m,S=M.S; for(let i=0;i<200&&S.busy;i++)await new Promise(r=>setTimeout(r,100)); S.idle=false; const hub=w==='rotonde'||w==='nuages'; const f=hub?S.root:S.folders.find(f=>!f.hub&&f.media.length>=16&&f.media.length<24)||S.folders.find(f=>!f.hub); f.world=w; await M.goTo(f,0,{type:'entrance'},'none'); for(let i=0;i<300&&(M.Q.pending.length||M.Q.active);i++)await new Promise(r=>setTimeout(r,100)); }""",w)
            for i,v in enumerate(vs):
                q=[float(x) for x in v.split(',')]
                n=await pg.evaluate("""([x,z,y,p,e])=>{const M=window.__m; M.player.pos.set(x,0,-z); M.player.yaw=-y*Math.PI/180; M.player.pitch=p*Math.PI/180; M.player.eye=e||1.62; M.player.kick=0; M.E.camera.fov=M.E.baseFov; M.E.camera.updateProjectionMatrix(); if(!M.S.room._t){M.S.room._t=1;for(let i=0;i<24;i++){for(const f of M.S.room.anims)f(0.05,M.E.time.value+=0.05);} for(const f of M.S.room.fades)f.mat.color.setScalar(f.to); M.S.room.fades.length=0; M.S.room.frame=40; for(const f of M.S.room.anims)f(0.01,M.E.time.value); M.finishRoom(M.S.room);} if(M.S.room.train&&window.__tr){const T=M.S.room.train;T.g.visible=true;T.g.position.z=-18;T.st.on=true;T.st.z=-18;for(const f of M.S.room.anims)f(0.001,M.E.time.value);} M.camPose(); M.S.busy=true; M.tick(performance.now()); M.tick(performance.now()+16); M.S.busy=false; const I=M.E.renderer.info.render; return document.querySelector('#c').toDataURL('image/jpeg',.9)}""",q+[0]*(5-len(q)))
                import base64; open(f'out/z_{w}_{i}.jpg','wb').write(base64.b64decode(n.split(',')[1]))
        print('\n'.join(dict.fromkeys(logs[:12]))); await b.close()
asyncio.run(main())
