import os; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json,glob,os,cv2,numpy as np
os.makedirs('out/t',exist_ok=True)
def save(src,dst,sz,q,gray=False,alpha=None):
    if os.path.exists(dst) and os.path.getmtime(dst)>os.path.getmtime(src): return
    i=cv2.imread(src,cv2.IMREAD_UNCHANGED); 
    if gray: i=i if i.ndim==2 else i[:,:,1]
    k=sz/max(i.shape[:2]); 
    if k<1: i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    if alpha is not None: a=cv2.resize(alpha,(i.shape[1],i.shape[0])); i=np.dstack([i[:,:,:3],a])
    cv2.imwrite(dst,i,[cv2.IMWRITE_WEBP_QUALITY,q])
BIG={'deco','persan','marble_01','herringbone_parquet','concrete_wall_008','asphalt_02','japanese_stone_wall','forest_leaves_02','red_plaster_weathered','wooden_panels','painted_plaster_wall','floor_tiles_06'}
for f in glob.glob('out/w/*.json'):
    for n,d in json.load(open(f))['mats'].items():
        if d.get('tex'):
            t=d['tex']; b=t in BIG
            save(f'assets/tex/{t}_diff.jpg',f'out/t/{t}_d.webp',1024 if b else 768,76); save(f'assets/tex/{t}_nor.jpg',f'out/t/{t}_n.webp',768 if b else 512,76); save(f'assets/tex/{t}_rough.jpg',f'out/t/{t}_r.webp',512,65,True)
        if d.get('prop'):
            p=d['prop']; k='p_'+os.path.basename(p).split('.')[0].replace('_diff_1k','')
            al=None
            for c in glob.glob(os.path.dirname(p)+'/*alpha*'): al=cv2.imread(c,0)
            save(p,f'out/t/{k}_d.webp',512,74,alpha=al if al is not None and ('leaf' in p or 'leaves' in p or 'plant' in p or 'fern' in p) else None)
            nn=p.replace('_diff_','_nor_gl_'); 
            if nn!=p and os.path.exists(nn): save(nn,f'out/t/{k}_n.webp',384,72)
if not os.path.exists('out/t/watern.webp'): cv2.imwrite('out/t/watern.webp',cv2.resize(cv2.imread('assets/img/watern.jpg'),(512,512)),[cv2.IMWRITE_WEBP_QUALITY,85])
print(sum(os.path.getsize(f) for f in glob.glob('out/t/*'))//1024,'Ko tex',sum(os.path.getsize(f) for f in glob.glob('out/w/*'))//1024,'Ko mondes')
