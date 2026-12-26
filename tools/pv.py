import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); os.makedirs('out',exist_ok=True)
URL='file://'+ROOT+'/dist/Musee%20des%20souvenirs.html'; CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
import asyncio,base64,io,sys
from PIL import Image
from playwright.async_api import async_playwright
V={'rotonde':(0,-9.2,0,9),'nuages':(0,-9,0,7),'palais':(0,-2,0,7),'patio':(-.5,-3.2,0,4),'bambou':(0,-3.6,0,6),'tokyo':(0,-2.6,0,8),'metro':(3.0,-2.4,-7,5),'ocean':(0,-2.4,0,8),'glace':(0,-4,0,8),'orbite':(.3,-2.4,-8,6),'maison':(0,-2.9,0,2),'cinema':(0,-2.6,0,9)}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':900,'height':900}); await pg.add_init_script("window.__stop=true;localStorage.setItem('musee6-q','high')")
        await pg.goto(URL); await pg.wait_for_function("window.__m&&window.__m.S.root",timeout=60000)
        for w in (sys.argv[1].split(',') if len(sys.argv)>1 else V):
            x,z,y,pt=V[w]
            n=await pg.evaluate("""async ([w,x,z,y,p])=>{const M=window.__m,S=M.S; for(let i=0;i<200&&S.busy;i++)await new Promise(r=>setTimeout(r,100)); S.idle=false; const hub=w==='rotonde'||w==='nuages'; const f=hub?S.root:S.folders.find(f=>!f.hub&&f.media.length>=16&&f.media.length<24); f.world=w; await M.goTo(f,0,{type:'entrance'},'none'); for(let i=0;i<400&&(M.Q.pending.length||M.Q.active);i++)await new Promise(r=>setTimeout(r,100));
              M.player.pos.set(x,0,-z); M.player.yaw=-y*Math.PI/180; M.player.pitch=p*Math.PI/180; M.player.kick=0; M.E.camera.fov=66; M.E.camera.updateProjectionMatrix(); for(let i=0;i<24;i++){S.room.frame=i;for(const f of S.room.anims)f(0.05,M.E.time.value+=0.05);} for(const f of S.room.fades)f.mat.color.setScalar(f.to); S.room.fades.length=0; S.room.frame=40; for(const f of S.room.anims)f(0.01,M.E.time.value); M.camPose(); M.finishRoom(S.room); M.E.final.uniforms.uVig.value=0; S.busy=true; M.tick(performance.now()); M.tick(performance.now()+16); S.busy=false; return document.querySelector('#c').toDataURL('image/png')}""",[w,x,z,y,pt])
            im=Image.open(io.BytesIO(base64.b64decode(n.split(',')[1]))).convert('RGB').resize((768,768),Image.LANCZOS); im.save(f'out/pv/pv_{w}.webp',quality=80,method=6); print(w,flush=True)
        await b.close()
asyncio.run(main())
