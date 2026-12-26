import bpy, re, math, json, os, sys, zlib, struct, glob, time
import numpy as np
from mathutils import Vector, Matrix, Euler
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); pi=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
if not hasattr(bpy.types.Scene,'cycles'): bpy.ops.preferences.addon_enable(module='cycles')
MATS={}
def mat(name,tex=None,tint=(1,1,1),tile=2.0,rough=.6,metal=0.,emit=None,col=None,nrm=1.0,fx=None,**kw):
    """tex: nom Poly Haven; tint multiplie; emit=(r,g,b) force; fx: matériau spécial géré par le moteur (non cuit)"""
    MATS[name]=dict(tex=tex,tint=list(tint),tile=tile,rough=rough,metal=metal,emit=emit,col=col,nrm=nrm,fx=fx,**kw); return name
_avg={}
def srgb2lin(c): c=np.asarray(c,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def avgcol(path):
    if path not in _avg:
        im=bpy.data.images.load(path); a=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(a); _avg[path]=srgb2lin(a.reshape(-1,4)[::97,:3]).mean(0); bpy.data.images.remove(im)
    return _avg[path]
_bm={}
PROPIMG={}
def bakemat(name):
    if name in _bm: return _bm[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); d=MATS.get(name)
    if d and d['emit']:
        e=nt.nodes.new('ShaderNodeEmission'); mx=max(d['emit']); e.inputs[0].default_value=(*[c/mx for c in d['emit']],1); e.inputs[1].default_value=mx*d.get('bk',1); nt.links.new(e.outputs[0],out.inputs[0])
    else:
        b=nt.nodes.new('ShaderNodeBsdfDiffuse')
        if name in PROPIMG: c=avgcol(PROPIMG[name])
        elif d['col'] is not None: c=np.array(d['col'])
        elif d['fx']: c=np.array([.1,.1,.1])
        else: c=avgcol(f'{ROOT}/assets/tex/{d["tex"]}_diff.jpg')
        c=np.clip(c*np.array(d['tint'] if d else (1,1,1)),0,.88)
        b.inputs[0].default_value=(*c,1); nt.links.new(b.outputs[0],out.inputs[0])
    t=nt.nodes.new('ShaderNodeTexImage'); t.name='BAKE'; nt.nodes.active=t
    _bm[name]=m; return m

class Mod:
    def __init__(s,name):
        s.name=name; s.R=None; s.G={'a':[],'p':[],'f':[],'b':[]}; s.anchors=[]; s.lights=[]; s.obst=[]
    def rot(s,V):
        V=np.asarray(V,float)
        if s.R is None: return V
        c,q=math.cos(s.R),math.sin(s.R); return np.stack([V[...,0]*c-V[...,1]*q,V[...,0]*q+V[...,1]*c,V[...,2]],-1)
    # --- primitives : grille de points (nu,nv,3) + uv en mètres
    def patch(s,m,P,UV,smooth=True,flip=False,grp=None):
        P=np.asarray(P,float); UV=np.asarray(UV,float); nu,nv=P.shape[:2]
        idx=np.arange(nu*nv).reshape(nu,nv)
        F=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)
        if flip: F=F[:,::-1]
        s._add(m,P.reshape(-1,3),F,UV.reshape(-1,2),smooth,grp)
    def _add(s,m,V,F,UV,smooth,grp=None):
        g=grp or ('f' if MATS.get(m,{}).get('fx') else 'a'); s.G[g].append((m,s.rot(V),F,np.asarray(UV,float),smooth))
    def quad(s,m,p,uv=None,grp=None):
        p=np.asarray(p,float); 
        if uv is None:
            u=p[1]-p[0]; v=p[3]-p[0]; lu=np.linalg.norm(u); lv=np.linalg.norm(v); n=np.cross(u,v); a=np.argmax(abs(n))
            ax={0:(1,2),1:(0,2),2:(0,1)}[a]; uv=p[:,ax]
        s._add(m,p,[(0,1,2,3)],uv,False,grp)
    def box(s,m,c,d,rz=0,rx=0,ry=0,faces='xXyYzZ',grp=None,bev=0):
        hx,hy,hz=[k/2 for k in d]; R=Euler((rx,ry,rz)).to_matrix()
        if bev>0: return s.bbox(m,c,d,rz,rx,ry,bev,grp)
        Fs={'x':[(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)],'X':[(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],'y':[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],'Y':[(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)],'z':[(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)],'Z':[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]}
        ax={'x':(1,2),'X':(1,2),'y':(0,2),'Y':(0,2),'z':(0,1),'Z':(0,1)}
        for f in faces:
            L=np.array([(a*hx,b*hy,e*hz) for a,b,e in Fs[f]]); W=np.array([R@Vector(q) for q in L])+np.array(c)
            uv=(L+np.array(c))[:,ax[f]]
            s._add(m,W,[(0,1,2,3)],uv,False,grp)
    def bbox(s,m,c,d,rz,rx,ry,b,grp=None):
        # boîte arrondie : superellipsoïde simple par bmesh
        import bmesh
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts: v.co=Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(b,min(d)*.49),segments=2,profile=.7,affect='EDGES')
        R=Euler((rx,ry,rz)).to_matrix(); bm.normal_update(); bm.verts.index_update()
        V=[];F=[];UV=[]
        for f in bm.faces:
            a=max(range(3),key=lambda i:abs(f.normal[i])); ax={0:(1,2),1:(0,2),2:(0,1)}[a]; i0=len(V)
            for v in f.verts: V.append(tuple(R@v.co+Vector(c))); UV.append((v.co[ax[0]]+c[ax[0]],v.co[ax[1]]+c[ax[1]]))
            F.append(tuple(range(i0,len(V))))
        bm.free(); s._add(m,V,F,UV,False,grp)
    def lathe(s,m,x,y,prof,seg=24,a0=0,a1=2*pi,grp=None,smooth=True,z=0):
        pr=np.array(prof,float); A=np.linspace(a0,a1,seg+1); arc=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]); R=max(pr[:,0].max(),.01)
        P=np.stack([np.stack([x+r*np.cos(A),y+r*np.sin(A),np.full_like(A,z+h)],-1) for r,h in pr],1); UV=np.stack([np.stack([A*R,np.full_like(A,t)],-1) for t in arc],1)
        s.patch(m,P,UV,smooth,grp=grp)
    def cyl(s,m,x,y,z0,z1,r,seg=20,cap=False,grp=None,r1=None):
        s.lathe(m,x,y,([(0,z0)] if cap else [])+[(r,z0),(r if r1 is None else r1,z1)]+([(0,z1)] if cap else []),seg,grp=grp,smooth=not cap)
    def tube(s,m,pts,r,seg=8,grp=None):
        pts=np.array(pts,float); n=len(pts); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
        up=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]); A=np.linspace(0,2*pi,seg+1); P=[];L=0;UV=[]
        for i in range(n):
            a=np.cross(T[i],up); a/=np.linalg.norm(a)+1e-9; b=np.cross(a,T[i]); rr=r if np.isscalar(r) else r[i]
            P.append(pts[i]+rr*(np.cos(A)[:,None]*a+np.sin(A)[:,None]*b)); UV.append(np.stack([A*rr,np.full(seg+1,L)],-1))
            if i<n-1: L+=np.linalg.norm(pts[i+1]-pts[i])
        s.patch(m,np.array(P),np.array(UV),True,grp=grp)
    def ext(s,m,prof,y0,y1,smooth=False,flip=False,ny=1,grp=None):
        """profil [(x,z)] extrudé selon y"""
        pr=np.array(prof,float); arc=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]); Y=np.linspace(y0,y1,ny+1)
        if smooth: s.patch(m,[[(x,y,z) for y in Y] for x,z in pr],[[(y,a) for y in Y] for a in arc],True,flip,grp)
        else:
            for i in range(len(pr)-1): s.patch(m,[[(x,y,z) for y in Y] for x,z in pr[i:i+2]],[[(y,a) for y in Y] for a in arc[i:i+2]],False,flip,grp)
    def prop(s,asset,loc,rot=0,scale=1,ratio=1,tris=None,keep=None,rx=0):
        for m,V,F,UV in loadprop(asset,ratio,keep):
            c,q=math.cos(rot),math.sin(rot); W=V*scale
            if rx: cx,sx=math.cos(rx),math.sin(rx); W=np.stack([W[:,0],W[:,1]*cx-W[:,2]*sx,W[:,1]*sx+W[:,2]*cx],-1)
            W=np.stack([W[:,0]*c-W[:,1]*q,W[:,0]*q+W[:,1]*c,W[:,2]],-1)+np.array(loc)
            s.G['p'].append((m,s.rot(W),F,UV,True))
    def photo(s,x,y,z,n,w,h,style='',**k): s.anchors.append(dict(t='photo',p=s.rot([x,y,z]).tolist(),n=s.rot(n).tolist(),w=w,h=h,style=style,**k))
    def anchor(s,t,p,n=(0,1,0),**k): s.anchors.append(dict(t=t,p=s.rot(p).tolist(),n=s.rot(n).tolist(),**k))
    def light(s,kind,loc,energy,color=(1,1,1),size=.3,size_y=None,rot=None,target=None,spot=60,blend=.6): s.lights.append(dict(kind=kind,loc=s.rot(loc).tolist(),energy=energy,color=color,size=size,size_y=size_y,rot=rot,target=None if target is None else s.rot(target).tolist(),spot=spot,blend=blend))
    def block(s,x0,x1,y0,y1): s.obst.append([x0,x1,y0,y1])
def backdoor(m,x,y,z,dw,dh,sgn):
    MATS.setdefault('_noir',dict(tex=None,tint=[1,1,1],tile=1,rough=1,metal=0,emit=None,col=(.01,.01,.01),nrm=1,fx=None))
    m.box('_noir',(x,y,z),(dw+.6,.05,dh+.6),grp='b')
_props={}
def loadprop(asset,ratio=1,keep=None):
    k=(asset,ratio,keep)
    if k in _props: return _props[k]
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/assets/mod/{asset}/{asset}.gltf'); obs=[o for o in bpy.data.objects if o not in before]; res=[]
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); mn=None
    for o in obs:
        if o.type!='MESH' or (keep and not re.search(keep,o.name)): continue
        if ratio<1: md=o.modifiers.new('d','DECIMATE'); md.ratio=ratio
    dg=bpy.context.evaluated_depsgraph_get()
    for o in obs:
        if o.type!='MESH' or (keep and not re.search(keep,o.name)): continue
        ev=o.evaluated_get(dg); me=ev.to_mesh(); me.calc_loop_triangles(); M=np.array(o.matrix_world)
        V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        uvl=me.uv_layers.active.data; UV=np.empty(len(me.loops)*2,np.float32); uvl.foreach_get('uv',UV); UV=UV.reshape(-1,2)
        lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv)
        T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3); mi=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('material_index',mi)
        for i in np.unique(mi):
            bmt=o.material_slots[i].material; img=None;alpha=False
            for n in bmt.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image and ('diff' in n.image.filepath or 'albedo' in n.image.filepath): img=bpy.path.abspath(n.image.filepath)
            for n in bmt.node_tree.nodes:
                if img is None and n.type=='TEX_IMAGE' and n.image: img=bpy.path.abspath(n.image.filepath)
            nm='p_'+os.path.basename(img or bmt.name).split('.')[0].replace('_diff_1k','')
            PROPIMG[nm]=img
            loops=T[mi==i].reshape(-1); key=np.stack([lv[loops].astype(np.float64),np.round(UV[loops,0]*4096),np.round(UV[loops,1]*4096)],-1)
            u,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
            res.append((nm,V[lv[loops[ix]]],inv.reshape(-1,3),UV[loops[ix]]))
        ev.to_mesh_clear()
    for o in obs: bpy.data.objects.remove(o)
    allv=np.concatenate([r[1] for r in res]); c=np.array([(allv[:,0].min()+allv[:,0].max())/2,(allv[:,1].min()+allv[:,1].max())/2,allv[:,2].min()])
    res=[(a,b-c,d,e) for a,b,d,e in res]
    print('PROP',asset,ratio,'tris',sum(len(r[2]) for r in res),'dim',np.round(allv.max(0)-allv.min(0),2),[r[0] for r in res]); _props[k]=res; return res

def mkmesh(mod,g):
    parts=mod.G[g]
    if not parts: return None
    V=[];F=[];UV=[];MI=[];SM=[];names=[];n=0
    for m,v,f,uv,sm in parts:
        if m not in names: names.append(m)
        i=names.index(m); V.append(v); UV.append(uv)
        ff=[tuple(int(q)+n for q in p) for p in f]; F+=ff; MI+=[i]*len(ff); SM+=[sm]*len(ff); n+=len(v)
    V=np.concatenate(V); UV=np.concatenate(UV); me=bpy.data.meshes.new(mod.name+'_'+g); me.from_pydata(V.tolist(),[],F)
    for nm in names: me.materials.append(bakemat(nm))
    me.polygons.foreach_set('material_index',MI); me.polygons.foreach_set('use_smooth',SM)
    l=me.uv_layers.new(name='UV0'); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',UV[vi].astype(np.float32).ravel()); me.update()
    o=bpy.data.objects.new(mod.name+'_'+g,me); bpy.context.scene.collection.objects.link(o); return o
def addlights(mod,dy):
    for L in mod.lights:
        d=bpy.data.lights.new('l',{'area':'AREA','spot':'SPOT','point':'POINT','sun':'SUN'}[L['kind']]); d.energy=L['energy']; d.color=L['color']
        if L['kind']=='area':
            d.size=L['size']
            if L['size_y']: d.shape='RECTANGLE'; d.size_y=L['size_y']
        elif L['kind']=='sun': d.angle=L['size']
        else: d.shadow_soft_size=L['size']
        if L['kind']=='spot': d.spot_size=math.radians(L['spot']); d.spot_blend=L['blend']
        o=bpy.data.objects.new('l',d); p=Vector(L['loc'])+Vector((0,dy,0)); o.location=p
        if L['target'] is not None: o.rotation_euler=(Vector(L['target'])+Vector((0,dy,0))-p).to_track_quat('-Z','Y').to_euler()
        elif L['rot']: o.rotation_euler=L['rot']
        bpy.context.scene.collection.objects.link(o)
def denoise(im,res):
    a=np.empty(res*res*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(res,res,4)
    sc=bpy.data.scenes.new('dn'); sc.use_nodes=True; nt=sc.node_tree; nt.nodes.clear(); sc.render.resolution_x=sc.render.resolution_y=res; sc.render.resolution_percentage=100
    i=nt.nodes.new('CompositorNodeImage'); i.image=im; d=nt.nodes.new('CompositorNodeDenoise'); d.use_hdr=True; o=nt.nodes.new('CompositorNodeOutputFile'); p=f'/tmp/dn_{os.getpid()}_'; o.base_path=os.path.dirname(p); o.file_slots[0].path=os.path.basename(p); o.format.file_format='OPEN_EXR'; o.format.color_depth='32'
    nt.links.new(i.outputs[0],d.inputs[0]); nt.links.new(d.outputs[0],o.inputs[0]); c=nt.nodes.new('CompositorNodeComposite'); nt.links.new(d.outputs[0],c.inputs[0])
    if not sc.camera: cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
    sc.render.engine='CYCLES'; sc.cycles.samples=1
    bpy.ops.render.render(scene='dn'); f=sorted(glob.glob(p+'*.exr'))[-1]; r=bpy.data.images.load(f); b=np.empty(res*res*4,np.float32); r.pixels.foreach_get(b); bpy.data.images.remove(r); os.remove(f); bpy.data.scenes.remove(sc); return b.reshape(res,res,4)[:,:,:3],a[:,:,3]
def pack(o,wname,part,lmax,vcol=None):
    me=o.data; me.calc_loop_triangles(); nl=len(me.loops)
    def g(n,k,c,t=np.float32): a=np.empty(n*c,t); k(a); return a.reshape(-1,c) if c>1 else a
    vi=g(nl,lambda a:me.loops.foreach_get('vertex_index',a),1,np.int32); co=g(len(me.vertices),lambda a:me.vertices.foreach_get('co',a),3)[vi]
    no=g(nl,lambda a:me.corner_normals.foreach_get('vector',a),3); u0=g(nl,lambda a:me.uv_layers['UV0'].data.foreach_get('uv',a),2)
    u1=g(nl,lambda a:me.uv_layers['UV1'].data.foreach_get('uv',a),2) if 'UV1' in me.uv_layers else np.zeros((nl,2),np.float32)
    T=g(len(me.loop_triangles),lambda a:me.loop_triangles.foreach_get('loops',a),3,np.int32); mi=g(len(me.loop_triangles),lambda a:me.loop_triangles.foreach_get('material_index',a),1,np.int32)
    vc=np.zeros((nl,3),np.float32) if vcol is None else vcol
    # y-up
    co=np.stack([co[:,0],co[:,2],-co[:,1]],-1); no=np.stack([no[:,0],no[:,2],-no[:,1]],-1)
    lo=co.min(0); sc=np.maximum(co.max(0)-lo,1e-5); ul=u0.min(0); us=np.maximum(u0.max(0)-ul,1e-5)
    Q=np.concatenate([np.round((co-lo)/sc*65535),np.round((u0-ul)/us*65535),np.round(np.clip(u1,0,1)*65535)],1).astype(np.uint16)
    N=np.round(no*127).astype(np.int8); C=np.round(np.sqrt(np.clip(vc/lmax,0,1))*255).astype(np.uint8)
    rec=np.concatenate([Q.view(np.uint8).reshape(nl,-1),N.view(np.uint8),C],1); u,ix,inv=np.unique(rec,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
    order=np.argsort(mi,kind='stable'); T=inv[T[order]]; mi=mi[order]; groups=[]
    for i in np.unique(mi): w=np.where(mi==i)[0]; groups.append([me.materials[i].name,int(w[0]*3),int(len(w)*3)])
    # réordonner les sommets par ordre d'usage (meilleure compression)
    _,first=np.unique(T.ravel(),return_index=True); o2=np.argsort(first); rm=np.empty(len(u),int); rm[o2]=np.arange(len(u)); T=rm[T]; ix=ix[o2]
    dd=np.diff(T.ravel(),prepend=0).astype(np.int32)
    Qd=np.diff(Q[ix].astype(np.int32),axis=0,prepend=0).astype(np.uint16)
    blob=Qd.T.tobytes()+N[ix].T.tobytes()+(C[ix].T.tobytes() if part=='p' else b'')+dd.tobytes()
    return dict(part=part,nv=len(ix),ni=int(T.size),lo=lo.tolist(),sc=sc.tolist(),ul=ul.tolist(),us=us.tolist(),groups=groups),blob

def run(wname,mods,sky=None,res=1024,spp=192,cap_res=None,bay=0,info=None,shots=(),nb=3,expo=1.0,bounces=5,hide=()):
    """mods: dict S,B,N (galerie) ou H (hub)"""
    t0=time.time(); q=os.environ.get('Q','full'); 
    if q=='full': spp=64; cap_res=2048 if not bay else 768
    if q=='draft': res//=2; spp=48; cap_res=(cap_res or res*2)//2
    sc=bpy.context.scene
    for o in list(sc.collection.objects): bpy.data.objects.remove(o)
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=False; c.max_bounces=bounces; c.diffuse_bounces=bounces; c.sample_clamp_indirect=6; c.caustics_reflective=c.caustics_refractive=False; c.use_denoising=False; sc.render.threads_mode='AUTO'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
    if sky and 'hdr' in sky:
        e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{ROOT}/assets/hdr/{sky["hdr"]}.hdr'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,sky.get('rot',0)); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],e.inputs[0])
        cl=nt.nodes.new('ShaderNodeMix'); cl.data_type='RGBA'; cl.blend_type='DARKEN'; cl.inputs[0].default_value=1; k=sky.get('clamp',50); cl.inputs[7].default_value=(k,k,k,1); nt.links.new(e.outputs[0],cl.inputs[6]); nt.links.new(cl.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=sky.get('k',1)
    else: k=(sky or {}).get('col',(0,0,0)); bg.inputs[0].default_value=(*k,1); bg.inputs[1].default_value=1
    if sky and 'sun' in sky:
        S=sky['sun']; d=bpy.data.lights.new('sun','SUN'); d.energy=S['e']; d.color=S.get('c',(1,1,1)); d.angle=S.get('a',.01); o=bpy.data.objects.new('sun',d); o.rotation_euler=(-Vector(S['dir'])).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    objs={}
    for k,m in mods.items():
        if m.G['b']:
            for i in (range(nb) if k=='B' else [nb if k=='N' else 0]): o=mkmesh(m,'b'); o.location.y=i*bay
        for g in 'apf':
            o=mkmesh(m,g)
            if o: objs[k,g]=o
    if bay:
        for g in 'ap':
            if ('B',g) in objs:
                for i in range(nb):
                    if i!=nb//2: d=objs['B',g].copy(); d.location.y=i*bay; sc.collection.objects.link(d)
                objs['B',g].location.y=(nb//2)*bay
            if ('N',g) in objs: objs['N',g].location.y=nb*bay
        for i in range(nb): addlights(mods['B'],i*bay)
        addlights(mods['S'],0); addlights(mods['N'],nb*bay)
    else: addlights(mods['H'],0)
    for (k,g),o in objs.items():
        if k not in 'SBNH': o.location.z=500
    for (k,g),o in objs.items():
        if g=='f':
            o.hide_render=True
    # panneaux « photo » pendant la cuisson : renvoient une lumière neutre et portent ombre
    tris={f'{k}{g}':len(o.data.polygons) for (k,g),o in objs.items()}; print(wname,'polys',tris,flush=True)
    if shots and os.environ.get('SHOT'):
        cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=20; sc.render.resolution_x=960; sc.render.resolution_y=540; c.samples=24; c.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=math.log2(expo)
        for i,(p,t) in enumerate(shots):
            cam.location=p; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{ROOT}/out/s_{wname}_{i}.jpg'; sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
        c.use_denoising=False; c.samples=spp
        if os.environ.get('SHOT')=='only': return
    blobs=[];metas=[];lms={}
    vl=bpy.context.view_layer; raw={}
    for (k,g),o in objs.items():
        for x in vl.objects: x.select_set(False)
        o.select_set(True); vl.objects.active=o
        me=o.data
        try: me.set_sharp_from_angle(angle=math.radians(40))
        except Exception as e: print(e)
        if g=='a':
            u=me.uv_layers.new(name='UV1'); me.uv_layers.active=u; u.active_render=True
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); R=(cap_res or res) if k!='B' else res
            bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=2.5/R,area_weight=0,margin_method='FRACTION'); bpy.ops.object.mode_set(mode='OBJECT')
            im=bpy.data.images.new(f'lm{k}',R,R,float_buffer=True,alpha=True)
            for ms in me.materials: n=ms.node_tree.nodes['BAKE']; n.image=im; ms.node_tree.nodes.active=n
            t=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,use_clear=True); 
            rgb,_=denoise(im,R); raw[k]=rgb; print('  bake',k,R,round(time.time()-t),'s max',np.percentile(rgb,99.7).round(2),'med',np.median(rgb).round(3),flush=True)
        elif g=='p':
            ca=me.color_attributes.new('L','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=ca; t=time.time(); c.samples=128 if q=='full' else 48; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS'); c.samples=spp
            a=np.empty(len(me.loops)*4,np.float32); ca.data.foreach_get('color',a); a=a.reshape(-1,4)[:,:3]
            vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); acc=np.zeros((len(me.vertices),3)); cnt=np.bincount(vi,minlength=len(me.vertices))[:,None]
            for i in range(3): acc[:,i]=np.bincount(vi,a[:,i],minlength=len(me.vertices))
            raw[k,'p']=(acc/np.maximum(cnt,1))[vi].astype(np.float32); print('  vbake',k,round(time.time()-t),'s',flush=True)
    vals=np.concatenate([v.reshape(-1,3)[::17] for v in raw.values()]); lmax=float(max(np.percentile(vals,99.8),.05)); import cv2
    os.makedirs(f'{ROOT}/out/w',exist_ok=True)
    for (k,g),o in objs.items():
        md,b=pack(o,wname,g,lmax,raw.get((k,'p')) if g=='p' else None); md['mod']=k; md['off']=sum(map(len,blobs)); md['len']=len(b); metas.append(md); blobs.append(b)
        if g=='a':
            e=np.sqrt(np.clip(raw[k]/lmax,0,1)); im=(e*255+np.random.RandomState(1).uniform(-.45,.45,e.shape)).round().clip(0,255).astype(np.uint8)[::-1,:,::-1]; cv2.imwrite(f'{ROOT}/out/w/{wname}_{k}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,90])
    used=sorted({x[0] for m in metas for x in m['groups']})
    J=dict(name=wname,bay=bay,lmax=lmax,meshes=metas,mods={k:dict(anchors=m.anchors,obst=m.obst) for k,m in mods.items()},mats={u:(MATS[u] if u in MATS else dict(prop=os.path.relpath(PROPIMG[u],ROOT))) for u in used},info=info or {},sky=sky)
    json.dump(J,open(f'{ROOT}/out/w/{wname}.json','w')); z=zlib.compress(b''.join(blobs),9); open(f'{ROOT}/out/w/{wname}.bin','wb').write(z)
    print(wname,'OK lmax',round(lmax,2),'bin',len(z)//1024,'Ko total',round(time.time()-t0),'s',flush=True)
