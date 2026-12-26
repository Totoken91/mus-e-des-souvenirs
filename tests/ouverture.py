import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); os.makedirs('out',exist_ok=True)
URL='file://'+ROOT+'/dist/Musee%20des%20souvenirs.html'; CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
import asyncio,os
from playwright.async_api import async_playwright
U=URL
G=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
INIT="window.__stop=true;localStorage.setItem('musee6-q','low');"
RDY="window.__m&&window.__m.S.root&&!window.__m.S.busy&&window.__m.S.room"
END="(document.querySelector('#start').classList.contains('gone')&&!window.__m.S.busy&&window.__m.S.room)||document.querySelector('#starterr').textContent"
ST="[document.querySelector('#starterr').textContent,document.querySelector('#start').classList.contains('gone'),window.__m.S.current?.name,window.__m.S.root?.total].join(' | ')"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=G)
    async def new(extra=''):
        pg=await b.new_page(viewport={'width':900,'height':620}); await pg.add_init_script(INIT+extra); await pg.goto(U); await pg.wait_for_function(RDY,timeout=90000); return pg
    async def fin(pg,n):
        try: await pg.wait_for_function(END,timeout=60000)
        except Exception: print('DELAI',end=' ')
        print(n,'->',await pg.evaluate(ST),flush=True); await pg.close()
    # gros bouton, sélecteur moderne refusé : ne doit jamais être appelé
    for d in ('liens','ecran','unique','mixte','verrou'):
        pg=await new("window.showDirectoryPicker=()=>{window.__called=1;return Promise.reject(new DOMException('system files','AbortError'))};")
        async with pg.expect_file_chooser(timeout=20000) as fc: await pg.click('#bopen')
        try: await (await fc.value).set_files('/tmp/petits/'+d,timeout=25000)
        except Exception as e: print('IMPORT',d,str(e)[:90])
        print('picker appelé:',await pg.evaluate('!!window.__called'),end=' '); await fin(pg,'bouton '+d)
    H="""const J=()=>new Promise(r=>{const c=document.createElement('canvas');c.width=60;c.height=40;c.toBlob(b=>r(new File([b],'a.jpg')),'image/jpeg')});
    const F=(n)=>[n,{kind:'file',name:n,getFile:J}],D=(n,l,bad)=>[n,{kind:'directory',name:n,entries:async function*(){for(const x of l)yield x;if(bad)throw new DOMException('refus','NotAllowedError')}}];"""
    pg=await new(H+"window.showDirectoryPicker=async()=>D('Photos',[F('a.jpg'),D('interdit',[],1),D('ok',[F('b.jpg'),F('c.jpg')])])[1];"); await pg.click('#balt'); await fin(pg,'sous-dossier interdit')
    pg=await new(H+"window.showDirectoryPicker=async()=>D('Photos',[],1)[1];"); await pg.click('#balt'); await pg.wait_for_function(END); await pg.screenshot(path='/tmp/err.png'); await fin(pg,'tout interdit')
    pg=await new("window.showDirectoryPicker=()=>Promise.reject(new DOMException('x','AbortError'));"); await pg.click('#balt'); await fin(pg,'refus secours')
    pg=await b.new_page(); await pg.add_init_script("HTMLCanvasElement.prototype.getContext=()=>null;"); await pg.goto(U); await pg.wait_for_timeout(2500); print('sans WebGL ->',await pg.evaluate("document.querySelector('#starterr').textContent"))
    await b.close()
asyncio.run(main())
