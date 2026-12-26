import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *; import mats
W={}
def world(f): W[f.__name__]=f; return f

def endwall(m,mt,y,sgn,hw,H,dw,dh,th=.5,z0=0,arch=False,below=None):
    """mur de fond percé d'une porte. sgn=+1 : regarde vers +y (sud), -1 : vers -y (nord)"""
    yy=y-sgn*th/2; f='Y' if sgn>0 else 'y'
    m.box(mt,(-(hw+dw/2)/2,yy,(H+z0)/2),(hw-dw/2,th,H-z0),faces=f+'X'); m.box(mt,((hw+dw/2)/2,yy,(H+z0)/2),(hw-dw/2,th,H-z0),faces=f+'x')
    m.box(mt,(0,yy,(H+dh)/2),(dw,th,H-dh),faces=f+'z')
def doorframe(m,mt,y,sgn,dw,dh,b=.28,d=.16,sill='marble',th=.5):
    for s in (-1,1): m.box(mt,(s*(dw/2+b/2-.02),y+sgn*d/2,dh/2+.05),(b,d,dh+.1)); m.box(mt,(s*(dw/2+b/2-.02),y+sgn*d/2,.18),(b+.08,d+.08,.36))
    m.box(mt,(0,y+sgn*d/2,dh+b/2),(dw+2*b,d,b)); m.box(mt,(0,y+sgn*(d/2+.05),dh+b+.06),(dw+2*b+.24,d+.14,.12))
    m.box(sill,(0,y-sgn*th/2,.0),(dw,th,.02),faces='Z')
def portal(m,y,sgn,dw,dh,kind,th=.45,z=0,x=0): backdoor(m,x,y-sgn*(th+.05),z+dh/2,dw,dh,sgn); m.anchor('door',(x,y-sgn*th,z+dh/2),(0,sgn,0),w=dw,h=dh,kind=kind)

@world
def palais():
    mat('damas',tex='quatrefoil_jacquard_fabric',tint=(.62,.5,.5),tile=1.1,rough=.75)
    mat('plafond',tex='white_stucco',tint=(.98,.95,.88),tile=3,rough=.85)
    mat('verriere',emit=(4.2,5.0,6.2),fx=None,bk=1.5)
    mat('lampe',emit=(9,6.2,3.2),bk=.6)
    hw=5.5; L=8.0; Hc=6.0
    ell=[(5.05*math.cos(a)*1.0 if False else 1.9+(5.05-1.9)*math.cos(a),6.75+2.3*math.sin(a)) for a in np.linspace(0,pi/2,13)]
    def section(m,y0,y1,ribs=True):
        m.ext('marble',[(-hw,0),(-hw+.75,0)],y0,y1); m.ext('marble',[(hw-.75,0),(hw,0)],y0,y1); m.ext('parquet',[(-hw+.75,0),(hw-.75,0)],y0,y1)
        for s in (-1,1):
            def E(mt,pr,**k): pr=[(s*x,z) for x,z in pr]; m.ext(mt,pr if s>0 else pr[::-1],y0,y1,**k)
            E('panel',[(hw,.22),(hw,1.05)]); E('walnut',[(hw-.09,0),(hw-.09,.2),(hw,.24)]); E('goldpaint',[(hw,1.04),(hw-.07,1.05),(hw-.09,1.09),(hw-.07,1.13),(hw,1.15)])
            E('damas',[(hw,1.15),(hw,Hc-.35)]); E('goldpaint',[(hw,Hc-.36),(hw-.05,Hc-.34),(hw-.05,Hc-.28),(hw,Hc-.26)]); E('plafond',[(hw,Hc-.26),(hw,Hc)])
            E('goldpaint',[(hw,Hc),(hw-.12,Hc+.04),(hw-.14,Hc+.12)]); E('plafond',[(hw-.14,Hc+.12),(hw-.2,Hc+.28),(hw-.38,Hc+.42),(hw-.55,Hc+.46),(hw-.55,Hc+.6)],smooth=False); E('goldpaint',[(hw-.55,Hc+.6),(hw-.6,Hc+.64),(hw-.55,Hc+.7),(hw-.45,Hc+.75)])
            E('plafond',ell,smooth=True); E('goldpaint',[(1.9,9.05),(1.86,9.1),(1.8,9.05),(1.74,9.12)]); E('plafond',[(1.74,9.12),(1.74,9.9)])
        # denticules
        n=int((y1-y0)/.32)
        for i in range(n):
            y=y0+(i+.5)*(y1-y0)/n
            for s in (-1,1): m.box('plafond',(s*(hw-.27),y,Hc+.2),(.16,.15,.15),faces=('x' if s>0 else 'X')+'yYz')
        m.quad('verriere',[(1.74,y0,9.9),(-1.74,y0,9.9),(-1.74,y1,9.9),(1.74,y1,9.9)])
        k=int(round((y1-y0)/1.0))
        for i in range(k+1): m.box('iron',(0,y0+i*(y1-y0)/k,9.82),(3.48,.05,.12),faces='yYz')
        for x in (-.87,0,.87): m.box('iron',(x,(y0+y1)/2,9.82),(.05,y1-y0,.12),faces='xXz')
    def rib(m,y):
        w=.55
        for s in (-1,1):
            x=s*(hw-.13); f='x' if s>0 else 'X'
            m.box('marble',(x,y,3.0),(.28,w,5.0),faces=f+'yY'); m.box('marble',(s*(hw-.16),y,.3),(.36,w+.12,.6),faces=f+'yYZ'); 
            for k in (-.15,0,.15): m.box('goldpaint',(s*(hw-.275),y+k,3.05),(.02,.035,3.6),faces=f+'yYzZ')
            for q,(e,h) in enumerate([(.06,.1),(.12,.16),(.2,.12)]): m.box('goldpaint',(s*(hw-.14-e/2),y,5.3+sum([.1,.16,.12][:q])+h/2),(.3+e,w+e,h),faces=f+'yYzZ')
            pr=[(s*(x-.12),z-.12) for x,z in ell]; P=pr if s>0 else pr[::-1]
            m.ext('plafond',P,y-.24,y+.24,smooth=True); 
            for e in (-1,1):
                A=[(x*s,z) for x,z in ell]; 
                pts=np.array([[(a[0],y+e*.24,a[1]) for a in A],[(b[0],y+e*.24,b[1]) for b in pr]]); fl=(e*s>0)
                m.patch('goldpaint',pts,[[(i*.3,0) for i in range(len(A))],[(i*.3,.12) for i in range(len(A))]],False,flip=not fl)
    def lamps(m,x,s,y,w,z):
        # applique de tableau laiton
        m.tube('brass',[(s*hw,y,z),(s*(hw-.2),y,z+.12),(s*(hw-.42),y,z+.1)],.012,6,grp='p'); m.tube('brass',[(s*(hw-.42),y-w*.3,z+.08),(s*(hw-.42),y+w*.3,z+.08)],.035,10,grp='p')
        m.light('area',(s*(hw-.42),y,z+.03),34*w/2,(1,.72,.42),w*.55,.06,target=(s*(hw+.05),y,z-1.7))
    B=Mod('B'); section(B,0,L); rib(B,0)
    for s in (-1,1):
        o=1 if s<0 else -1; big=4.0-o*.95+0; sm=4.0+o*2.35
        B.photo(s*hw,big,3.35,(-s,0,0),4.0,3.0,'or'); lamps(B,0,s,big,3.2,5.25)
        B.photo(s*hw,sm,4.32,(-s,0,0),1.75,1.45,'or'); B.photo(s*hw,sm,2.35,(-s,0,0),1.75,1.55,'or'); lamps(B,0,s,sm,1.4,5.35)
        B.anchor('rope',(s*(hw-1.05),L/2,0),(-s,0,0),w=L-1.2)
        B.prop('marble_bust_01' if s>0 else 'horse_statue_01',(s*(hw-.62),0,1.12),rot=(-pi/2 if s>0 else pi/2),scale=1.75 if s>0 else 4.2,ratio=.35); B.box('greymarble',(s*(hw-.62),0,.56),(.5,.5,1.12),bev=.02); B.block(s*(hw-.62)-.35,s*(hw-.62)+.35,-.35,.35)
        B.light('spot',(s*(hw-2.6),0,5.8),90,(1,.85,.65),.05,target=(s*(hw-.62),0,1.5),spot=22)
    for r in (.55,): B.lathe('velours',0,L/2,[(1.05,.12),(1.12,.2),(1.12,.42),(1.05,.5),(.5,.5),(.42,.56),(.38,1.0),(.3,1.06),(0,1.06)],40); B.lathe('walnut',0,L/2,[(1.0,0),(1.0,.12)],40)
    mat('velours',tex='velour_velvet',tint=(.5,.42,.5),tile=.8,rough=.9)
    B.prop('potted_plant_04',(0,L/2,1.06),scale=1.6); B.block(-1.15,1.15,L/2-1.15,L/2+1.15)
    S=Mod('S'); N=Mod('N'); D=3.6
    for m,y0,y1,yw,sg in ((S,-D,0,-D,1),(N,0,D,D,-1)):
        section(m,y0,y1)
        endwall(m,'damas',yw,sg,hw,Hc-.36,2.4,3.7); doorframe(m,'marble',yw,sg,2.4,3.7,.34,.22)
        yy=yw+sg*.0
        def flat(mt,z0,z1,o=0):
            for a,b in ((-hw,-1.55),(1.55,hw)): m.quad(mt,[(b,yy+sg*(.012+o),z0),(a,yy+sg*(.012+o),z0),(a,yy+sg*(.012+o),z1),(b,yy+sg*(.012+o),z1)][::1 if sg>0 else -1])
        flat('panel',.22,1.05); flat('walnut',0,.22,.05); flat('goldpaint',1.05,1.14,.05)
        # tympan
        top=[(-hw,Hc-.36)]+[(-x,z) for x,z in ell]+[(x,z) for x,z in ell[::-1]]+[(hw,Hc-.36)]
        c=(0,yy,Hc-.2); V=[c]+[(x,yy,z) for x,z in top]; F=[(0,i+1,i+2) if sg<0 else (0,i+2,i+1) for i in range(len(top)-1)]; 
        F=[f[::-1] for f in F]; m._add('plafond',V,F,[(v[0],v[2]) for v in V],False)
        m.quad('plafond',[(1.74,yy,9),(-1.74,yy,9),(-1.74,yy,9.9),(1.74,yy,9.9)][::1 if sg>0 else -1])
        m.box('goldpaint',(0,yy+sg*.08,Hc-.3),(2*hw,.16,.14)); portal(m,yw,sg,2.4,3.7,'back' if sg>0 else 'next')
        m.anchor('plaque',(0,yw+sg*.03,4.75),(0,sg,0),w=3.6,h=.8,style='or')
        m.light('area',(0,yw+sg*1.6,6.6),60,(1,.8,.55),1.2,target=(0,yw,2.5))
        for s in (-1,1):
            m.prop('gothic_statue' if False else 'pachira_aquatica_01',(s*4.3,yw+sg*1.1,.0),scale=1.25,ratio=.2,rot=s,keep='_a$'); m.box('greymarble',(s*4.3,yw+sg*1.1,.22),(.62,.62,.44),bev=.03); m.block(s*4.3-.5,s*4.3+.5,yw+sg*1.1-.5,yw+sg*1.1+.5)
    rib(N,0)
    S.anchor('lift',(-hw+.02,-D/2+.1,0),(1,0,0)); S.anchor('texte',(hw-.01,-D/2+.1,2.8),(-1,0,0),w=2.6,h=1.8,style='or')
    run('palais',dict(S=S,B=B,N=N),dict(col=(.0,.0,.0)),res=1024,spp=160,bay=L,info=dict(walk=[-5.0,5.0],capS=3.6,capN=3.6,occ=1.5),shots=[((0,-2.4,1.7),(0,20,2.6)),((-3.6,6,1.7),(5,12,3.2)),((2,14,1.7),(-4,8,4))],expo=.9)

def wallquad(m,mt,x,y0,y1,z0,z1,s):  # mur latéral plan ; s=-1 ouest (regarde +x), +1 est
    m.quad(mt,[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)][::1 if s<0 else -1])
def fbm(x,y,z,seed=0,oc=4):
    from mathutils import noise
    return sum(noise.noise(Vector((x*2**o+seed,y*2**o,z*2**o)))*.5**o for o in range(oc))

@world
def rotonde():
    mat('stuc',tex='white_stucco',tint=(.98,.93,.84),tile=3,rough=.75); mat('colonne',tex='marble_01',tint=(1.1,.86,.70),tile=6,rough=.2,nrm=.2); mat('sol1',tex='marble_01',tint=(1.2,1.12,1.0),tile=4,rough=.16,nrm=.3); mat('sol2',tex='marble_01',tint=(.30,.12,.09),tile=4,rough=.12,nrm=.3); mat('sol3',tex='marble_01',tint=(.13,.16,.15),tile=4,rough=.12,nrm=.3)
    mat('lumi',emit=(9,5.5,2.4),bk=.8); mat('ciel',emit=(3.0,4.4,7.0),bk=.0)
    m=Mod('H'); RR=11.; hf=RR*math.tan(pi/12)
    for i in range(12):
        m.R=-i*pi/6; y=-RR
        endwall(m,'stuc',y,1,hf,6.3,2.2,3.5,th=.6); doorframe(m,'marble',y,1,2.2,3.5,.26,.2,th=.6); portal(m,y,1,2.2,3.5,'back' if i==0 else 'child',th=.55); m.anchors[-1]['i']=i-1
        m.quad('marble',[(hf,y+.02,0),(-hf,y+.02,0),(-hf,y+.02,.0),(hf,y+.02,.0)])
        for a,b in ((-hf,-1.4),(1.4,hf)): m.box('marble',((a+b)/2,y+.03,.45),(b-a,.06,.9),faces='YZ')
        m.anchor('cover',(0,y+.02,5.38),(0,1,0),w=2.4,h=1.36,i=i-1)
        for s in (-1,1): m.tube('brass',[(s*1.9,y,2.6),(s*1.9,y+.2,2.5),(s*1.9,y+.25,2.7)],.018,6,grp='p'); m.lathe('lumi',s*1.9,y+.25,[(.0,2.7),(.05,2.72),(.09,2.95),(.07,2.98)],10); m.light('point',(s*1.9,y+.32,2.9),26,(1,.66,.34),.09)
        # colonne d'angle
        cx,cy=hf*.0,0; A=pi/12; rc=RR/math.cos(A)-1.0; px,py=rc*math.sin(A),-rc*math.cos(A)
        prof=[(.62,0),(.62,.16),(.56,.2),(.58,.3),(.5,.36),(.47,.42),(.44,.5)]+[(.44-.06*(t**1.6),.5+4.9*t) for t in np.linspace(0,1,8)][1:]; m.lathe('colonne',px,py,prof,28); m.box('sol3',(px,py,.05),(1.35,1.35,.1),rz=A)
        m.lathe('gold',px,py,[(.38,5.4),(.43,5.44),(.40,5.5),(.42,5.56),(.5,5.72),(.62,5.92),(.66,5.96)],28); m.box('marble',(px,py,6.05),(1.36,1.36,.18),rz=A)
    m.R=None
    def ring(mt,prof,seg=72,sm=False):
        A=np.linspace(0,2*pi,seg+1)
        for j in range(len(prof)-1) if not sm else [None]:
            pr=prof if sm else prof[j:j+2]; pr=np.array(pr); arc=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))])
            m.patch(mt,[[(r*math.sin(a),-r*math.cos(a),z) for a in A] for r,z in pr],[[(a*10,t) for a in A] for t in arc],True,flip=False)
    # entablement circulaire (profil parcouru de bas en haut, vu de l'intérieur)
    ring('stuc',[(11.6,6.14),(9.75,6.14)][::1]); ring('stuc',[(9.75,6.14),(9.75,6.5),(9.7,6.52),(9.7,6.8)]); ring('goldpaint',[(9.7,6.8),(9.62,6.83),(9.62,6.9)]); ring('stuc',[(9.62,6.9),(9.3,7.15),(9.2,7.2),(9.2,7.4)]); ring('goldpaint',[(9.2,7.4),(9.1,7.44),(9.2,7.5)]); ring('stuc',[(9.2,7.5),(9.9,7.5)][::1])
    for k in range(120):
        a=k*2*pi/120; m.box('stuc',(9.5*math.sin(a),-9.5*math.cos(a),7.0),(.2,.3,.16),rz=a,faces='xXYz')
    # texte gravé, coupole à caissons
    RD=9.9; z0=7.5; hz=8.6; nc=28; phi=np.linspace(math.radians(3),math.radians(74),7)
    def dome(a,p,r): return (r*math.cos(p)*math.sin(a),-r*math.cos(p)*math.cos(a),z0+(r/RD)*hz*math.sin(p))
    def dq(mt,c,uv=(1,1)):  m.quad(mt,c[::-1],np.array([(0,0),(uv[0],0),(uv[0],uv[1]),(0,uv[1])]),grp='p')
    ring('stuc',[(9.9,7.5),(RD*math.cos(phi[0]),z0+hz*math.sin(phi[0]))])
    for r in range(6):
        p0,p1=phi[r],phi[r+1]
        for k in range(nc):
            a0,a1=k*2*pi/nc,(k+1)*2*pi/nc; fa=.13*(a1-a0); fp=.13*(p1-p0); da=.12*(a1-a0); dp=.12*(p1-p0)
            O=[(a0,p0),(a1,p0),(a1,p1),(a0,p1)]; I=[(a0+fa,p0+fp),(a1-fa,p0+fp),(a1-fa,p1-fp),(a0+fa,p1-fp)]; J=[(a0+fa+da,p0+fp+dp*1.6),(a1-fa-da,p0+fp+dp*1.6),(a1-fa-da,p1-fp-dp*.4),(a0+fa+da,p1-fp-dp*.4)]
            Oo=[dome(*q,RD) for q in O]; Ii=[dome(*q,RD) for q in I]; I2=[dome(*q,RD+.18) for q in I]; J1=[dome(*q,RD+.18) for q in J]; J2=[dome(*q,RD+.36) for q in J]
            for e in range(4):
                f=(e+1)%4; dq('stuc',[Oo[e],Oo[f],Ii[f],Ii[e]]); dq('stuc',[Ii[e],Ii[f],I2[f],I2[e]]); dq('goldpaint' if e==0 else 'stuc',[I2[e],I2[f],J1[f],J1[e]]); dq('stuc',[J1[e],J1[f],J2[f],J2[e]])
            dq('stuc',J2)
            if r<5: a=(a0+a1)/2; p=(p0+p1)/2; c=np.array(dome(a,p,RD+.33)); 
            if r<5: n=-np.array([math.cos(p)*math.sin(a),-math.cos(p)*math.cos(a),math.sin(p)]); m.box('gold',tuple(c),(.24,.24,.06),rz=a,rx=-(pi/2-p),faces='xXyYzZ',grp='p')
    pt=phi[-1]; ro=RD*math.cos(pt); zo=z0+hz*math.sin(pt); ring('stuc',[(ro,zo),(ro-.25,zo+.05)]); ring('goldpaint',[(ro-.25,zo+.05),(ro-.33,zo+.0),(ro-.38,zo+.1)]); ring('stuc',[(ro-.38,zo+.1),(ro-.38,zo+1.3)])
    A=np.linspace(0,2*pi,49)
    # sol : rosace
    rr=[1.7,3.2,3.5,6.2,6.6,9.2,9.6]
    def sect(mt,r0,r1,a0,a1,n=4):
        B=np.linspace(a0,a1,n+1); m.patch(mt,[[(r*math.sin(a),-r*math.cos(a),0) for a in B] for r in (r0,r1)],[[(r*math.sin(a),-r*math.cos(a)) for a in B] for r in (r0,r1)],False,flip=False)
    for k in range(24):
        a0,a1=k*2*pi/24,(k+1)*2*pi/24
        sect('sol1',0.01,rr[0],a0,a1); sect('sol2' if k%2 else 'sol1',rr[0],rr[1],a0,a1); sect('sol3',rr[1],rr[2],a0,a1); sect('sol1' if k%2 else 'sol3',rr[2],(rr[2]+rr[3])/2,a0,a1); sect('sol2' if k%2 else 'sol1',(rr[2]+rr[3])/2,rr[3],a0,a1); sect('sol3',rr[3],rr[4],a0,a1); sect('sol1' if k%2 else 'sol2',rr[4],rr[5],a0,a1); sect('sol3',rr[5],rr[6],a0,a1); sect('sol1',rr[6],11.35,a0,a1)
    for i in range(12): m.R=-i*pi/6; m.quad('sol3',[(-1.1,-11.62,.004),(1.1,-11.62,.004),(1.1,-10.9,.004),(-1.1,-10.9,.004)])
    for i in range(12): m.R=-(i+.5)*pi/6; m.light('area',(0,-9.45,7.62),75,(1,.80,.55),2.6,.12,target=(0,-6.5,14))
    m.R=None; m.light('point',(0,0,9.5),1500,(1,.91,.80),1.6); m.anchor('tour',(0,0,0),r=1.45,h=zo+1.2)
    sd=(.30,.36,1.0)
    backdoor(m,0,-900,0,1,1,1); m.lathe('_noir',0,0,[(12.6,-.3),(12.6,8.5),(11.3,12.5),(8,16),(ro+.3,zo+1.5),(ro-.37,zo+1.31)][::-1],48,grp='b'); m.quad('_noir',[(-13,-13,-.3),(13,-13,-.3),(13,13,-.3),(-13,13,-.3)],grp='b')
    run('rotonde',dict(H=m),dict(col=(2.6,3.3,4.4),sun=dict(e=120,c=(1,.88,.72),dir=sd,a=.012)),res=2048,cap_res=2048,spp=128,info=dict(radius=10.4,doors=11,occ=1.4,sun=sd,zo=zo,ro=ro),shots=[((0,-8,1.7),(0,4,6)),((0,6,1.7),(-6,-6,5))],expo=1,bounces=6)

@world
def nuages():
    mat('craie',tex='marble_01',tint=(1.22,1.16,1.12),tile=5,rough=.35,nrm=.4); mat('craie2',tex='white_stucco',tint=(1,.97,.95),tile=3,rough=.6); mat('or2',col=(.86,.62,.28),rough=.22,metal=1); mat('roche',tex='rock_wall_10',tint=(1.5,1.35,1.3),tile=5,rough=.9); mat('eau',fx='eau')
    m=Mod('H'); RR=10.4
    def sect(mt,r0,r1,a0,a1,z=0,n=3,flip=False):
        B=np.linspace(a0,a1,n+1); m.patch(mt,[[(r*math.sin(a),-r*math.cos(a),z) for a in B] for r in (r0,r1)],[[(r*math.sin(a),-r*math.cos(a)) for a in B] for r in (r0,r1)],False,flip=flip)
    for k in range(36):
        a0,a1=k*pi/18,(k+1)*pi/18; sect('craie',2.9,8.2,a0,a1); sect('or2',8.2,8.26,a0,a1,.002); sect('craie',8.2,12.4,a0,a1); sect('craie',.01,1.6,a0,a1,.0)
    def cy(r,z0,z1,mt,inn=False): m.lathe(mt,0,0,[(r,z1),(r,z0)] if inn else [(r,z0),(r,z1)],72,smooth=True)
    cy(12.4,-.25,0,'craie2'); m.lathe('craie2',0,0,[(12.4,-.25),(12.9,-.25)][::-1],72); cy(12.9,-.5,-.25,'craie2'); m.lathe('craie2',0,0,[(12.9,-.5),(13.4,-.5)][::-1],72); cy(13.4,-.9,-.5,'craie2')
    cy(2.9,-.35,0,'craie2',True); cy(1.6,-.35,0,'craie2'); 
    # rocher sous l'île
    A=np.linspace(0,2*pi,61); zz=np.linspace(0,1,14); P=[]
    for t in zz[::-1]:
        row=[]
        for a in A:
            r=13.2*(1-t)**.62*(1+.28*fbm(math.cos(a)*1.6,math.sin(a)*1.6,t*2.5,3)); row.append((r*math.cos(a),r*math.sin(a),-.9-15*t+1.6*fbm(math.cos(a)*2,math.sin(a)*2,t*3,9)*(t>0)))
        P.append(row)
    m.patch('roche',P,[[(a*8,t*14) for a in A] for t in zz[::-1]],False)
    for i in range(12):
        m.R=-i*pi/6; y=-RR; dw,dh=2.2,3.6
        # porte isolée : pilastres, arc, dos fermé
        for s in (-1,1):
            m.box('craie2',(s*(dw/2+.26),y-.25,dh/2),(.52,.75,dh)); m.box('craie',(s*(dw/2+.26),y-.25,.14),(.66,.9,.28)); m.box('or2',(s*(dw/2+.26),y-.25,dh-.02),(.6,.83,.07))
        th=np.linspace(0,pi,19); ri,re=dw/2,dw/2+.52
        m.patch('craie2',[[(r*math.cos(a),y+.125,dh+r*math.sin(a)) for a in th] for r in (ri,re)],[[(a*1.2,r) for a in th] for r in (ri,re)],False,flip=True); m.patch('craie2',[[(r*math.cos(a),y-.625,dh+r*math.sin(a)) for a in th] for r in (ri,re)],[[(a*1.2,r) for a in th] for r in (ri,re)],False)
        m.patch('craie2',[[(re*math.cos(a),yy,dh+re*math.sin(a)) for a in th] for yy in (y-.625,y+.125)],[[(a*1.6,yy) for a in th] for yy in (0,.75)],True,flip=True); m.patch('craie2',[[(ri*math.cos(a),yy,dh+ri*math.sin(a)) for a in th] for yy in (y-.625,y+.125)],[[(a*1.1,yy) for a in th] for yy in (0,.75)],True)
        m.patch('or2',[[(r*math.cos(a),y+.14,dh+r*math.sin(a)) for a in th] for r in (ri,ri+.06)],[[(a,r) for a in th] for r in (0,.06)],False,flip=True)
        AR=[(-dw/2,0)]+[(-ri*math.cos(a),dh+ri*math.sin(a)) for a in th]+[(dw/2,0)]; V=[(0,y-.6,1)]+[(x,y-.6,z) for x,z in AR]; m._add('craie2',V,[(0,i+1,i+2) for i in range(len(AR)-1)]+[(0,len(AR),1)],[(v[0],v[2]) for v in V],False)
        portal(m,y,1,dw,dh+dw/2,'back' if i==0 else 'child',th=.3); m.anchors[-1].update(i=i-1,arc=True)
        m.R=-(i+.5)*pi/6; m.lathe('craie',0,-11.6,[(.34,0),(.34,.1),(.28,.14),(.25,.25),(.21,3.0),(.27,3.05),(.33,3.2),(.33,3.3),(0,3.3)],20); m.lathe('or2',0,-11.6,[(.0,3.3),(.12,3.34),(.36,3.62),(.38,3.66),(.33,3.66),(.0,3.45)],24); m.anchor('flamme',(0,-11.6,3.6),(0,1,0)); m.light('point',(0,-11.6,4.1),60,(1,.55,.2),.2)
    m.R=None; m.quad('eau',[(-2.9,-2.9,-.1),(2.9,-2.9,-.1),(2.9,2.9,-.1),(-2.9,2.9,-.1)]); m.anchor('tour',(0,0,0),r=1.3,h=5.4)
    sd=(.93,.30,.22)
    run('nuages',dict(H=m),dict(col=(.62,.52,.66),sun=dict(e=5.5,c=(1,.62,.36),dir=sd,a=.02)),res=1024,cap_res=2048,spp=128,info=dict(radius=9.9,doors=11,occ=1.2,sun=sd),shots=[((0,-8,1.7),(0,6,3))],expo=1)

@world
def patio():
    mat('rose',tex='painted_plaster_wall',tint=(1.45,.33,.55),tile=5,rough=.9); mat('ocre',tex='painted_plaster_wall',tint=(1.55,.72,.18),tile=5,rough=.9); mat('indigo',tex='painted_plaster_wall',tint=(.36,.26,.85),tile=5,rough=.9); mat('blancs',tex='painted_plaster_wall',tint=(1.45,1.42,1.4),tile=5,rough=.9)
    mat('dalle',tex='white_sandstone_blocks_02' if False else 'marble_01',tint=(1.05,.98,.88),tile=5,rough=.6); mat('bassin',tex='floor_tiles_06' if False else 'square_tiled_wall' if False else 'terrazzo_tiles',tint=(.16,.42,.5),tile=2,rough=.4); mat('eaup',fx='eau')
    L=9.
    def base(m,y0,y1):
        m.quad('dalle',[(-5.5,y0,0),(3.2,y0,0),(3.2,y1,0),(-5.5,y1,0)]); m.box('dalle',(3.2,(y0+y1)/2,-.2),(.02,y1-y0,.4),faces='X'); m.quad('bassin',[(3.2,y0,-.4),(6.4,y0,-.4),(6.4,y1,-.4),(3.2,y1,-.4)]); m.quad('eaup',[(3.2,y0,-.06),(6.4,y0,-.06),(6.4,y1,-.06),(3.2,y1,-.06)])
        m.box('rose',(-5.8,(y0+y1)/2,2.7),(.6,y1-y0,5.4),faces='XZx'); m.box('ocre',(6.7,(y0+y1)/2,1.7),(.6,y1-y0,4.2),faces='xZ')
    def cross(m,y,mt='indigo',t=.55,H=4.7):
        x0,x1,o0,o1,h=-5.5,3.2,-2.4,1.5,3.35
        m.box(mt,((x0+o0)/2,y,H/2),(o0-x0,t,H),faces='XyYZ'); m.box(mt,((x1+o1)/2,y,H/2),(x1-o1,t,H),faces='xXyYZ'); m.box(mt,((o0+o1)/2,y,(H+h)/2),(o1-o0,t,H-h),faces='zyYZ'); m.block(x0,o0,y-t/2,y+t/2); m.block(o1,x1+.1,y-t/2,y+t/2)
    B=Mod('B'); base(B,0,L); cross(B,0)
    B.photo(-5.5,2.55,2.35,(1,0,0),3.3,2.5,'dibond'); B.photo(-5.5,6.6,2.35,(1,0,0),3.3,2.5,'dibond'); B.photo(6.4,4.5,1.95,(-1,0,0),4.8,2.9,'dibond')
    B.anchor('chute',(6.4,.0,2.4),(-1,0,0),w=1.5); B.box('ocre',(6.15,0,2.5),(.7,1.7,.22)); 
    B.box('blancs',(-4.75,4.58,.32),(1.1,1.1,.64),bev=.02); B.prop('pachira_aquatica_01',(-4.75,4.58,.6),scale=1.9,ratio=.22,keep='_b$'); B.block(-5.4,-4.1,3.9,5.25)
    B.box('blancs',(-.4,5.6,.23),(.6,2.6,.46),bev=.03); B.block(-.75,-.05,4.25,6.95)
    S=Mod('S'); N=Mod('N'); D=5.
    for m,y0,y1,yw,sg in ((S,-D,0,-D,1),(N,0,D,D,-1)):
        base(m,y0,y1); mt='blancs' if sg>0 else 'indigo'; endwall(m,mt,yw,sg,6.7,5.4,2.6,3.6,th=.6); m.box(mt,(0,yw-sg*.3,5.42),(13.4,.6,.06),faces='Z'); portal(m,yw,sg,2.6,3.6,'back' if sg>0 else 'next',th=.5); m.box(mt,(4.8,yw-sg*.3,-.2),(3.2,.6,.42),faces='Yy')
    cross(N,0); S.anchor('lift',(-5.48,-2.6,0),(1,0,0)); S.anchor('texte',(6.38,-2.2,2.1),(-1,0,0),w=3.6,h=2.2)
    sd=(.62,-.42,.66)
    run('patio',dict(S=S,B=B,N=N),dict(col=(.36,.55,.95),sun=dict(e=9,c=(1,.88,.70),dir=sd,a=.009)),res=1024,spp=160,bay=L,info=dict(walk=[-5.0,2.8],capS=D,capN=D,occ=.6,sun=sd),shots=[((-.6,-3.6,1.7),(-.4,20,1.9))])

@world
def bambou():
    mat('tige',col=(.16,.30,.09),rough=.35); mat('noeud',col=(.42,.46,.26),rough=.6); mat('vermillon',col=(.62,.075,.022),rough=.42); mat('laque',col=(.02,.018,.018),rough=.3); mat('foret',tex='forest_leaves_02',tint=(.55,.6,.42),tile=3,rough=.95); mat('pierre',tex='japanese_stone_wall',tint=(.95,1,1.02),tile=3.4,rough=.5); mat('bordure',tex='mossy_cobblestone',tint=(.6,.75,.5),tile=1.2,rough=.9)
    mat('feuille',fx='feuille'); mat('papier',emit=(5.5,3.1,1.25),bk=.9); mat('cloture',tex='bamboo_wall',tint=(.8,.75,.5),tile=1,rough=.7)
    L=6.; rs=np.random.RandomState(7)
    def ground(m,y0,y1):
        m.quad('pierre',[(-1.7,y0,0),(1.7,y0,0),(1.7,y1,0),(-1.7,y1,0)])
        for s in (-1,1):
            m.box('bordure',(s*1.82,(y0+y1)/2,.02),(.24,y1-y0,.16),faces='xXZ')
            X=np.linspace(1.94,13,12); n=int(max(3,(y1-y0)/.6)); Y=np.linspace(0,1,n+1)
            P=[[(s*x,y0+(y1-y0)*t,(.05 if j else -.02)+.10*min(j,3)/3*0+ .055*max(0,x-3)+.12*math.sin(2*pi*t+x)*(j>0)) for t in Y] for j,x in enumerate(X)]; m.patch('foret',P,[[(p[0],p[1]) for p in r] for r in P],True,flip=s<0)
    def stalks(m,y0,y1,n,xmin=3.5,xmax=11.8):
        for s in (-1,1):
            for k in range(n):
                x=xmin+(xmax-xmin)*((k+rs.uniform(0,1))/n)**.85; y=rs.uniform(y0+.1,y1-.1); r=rs.uniform(.045,.085); H=rs.uniform(11,16); lx,ly=rs.normal(0,.5),rs.normal(0,.35); near=x<6.5
                pts=[(s*x+lx*t*t,y+ly*t*t,.0+.055*max(0,x-3)-.05+H*t) for t in np.linspace(0,1,5)]; m.tube('tige',pts,[r,r*.97,r*.9,r*.75,r*.4],7 if near else 5,grp='p')
                if near:
                    z=rs.uniform(.2,.5)
                    while z<5.2: t=z/H; m.lathe('noeud',s*x+lx*t*t,y+ly*t*t,[(r*1.0,z+.05*(x-3)),(r*1.13,z+.012+.05*(x-3)),(r*1.0,z+.03+.05*(x-3))],7,grp='p'); z+=rs.uniform(.38,.5)
                for q in range(3 if near else 2):
                    t=rs.uniform(.38,1); c=np.array([s*x+lx*t*t,y+ly*t*t,H*t]); sz=rs.uniform(1.5,2.6); a=rs.uniform(0,pi); u=np.array([math.cos(a),math.sin(a),rs.uniform(-.25,.25)])*sz/2; v=np.array([rs.uniform(-.3,.3),rs.uniform(-.3,.3),-1])*sz/2
                    m.quad('feuille',[c-u-v*.0+v*2,c+u+v*2,c+u,c-u],np.array([(0,0),(1,0),(1,1),(0,1)]))
    def torii(m,y,W=2.35,H=4.5,r=.2,dbl=True):
        for s in (-1,1): m.lathe('vermillon',s*W,y,[(r*1.08,.55),(r,3.0),(r*.95,H)],22); m.lathe('laque',s*W,y,[(r*1.25,0),(r*1.22,.52),(r*1.08,.58)],22); m.lathe('pierre',s*W,y,[(r*2,-.05),(r*1.9,.1),(r*1.2,.14)],16); m.block(s*W-.25,s*W+.25,y-.25,y+.25)
        m.box('vermillon',(0,y,H-.62),(2*W+1.3,.2,.26),bev=.01); m.box('vermillon',(0,y,H-.28),(.34,.12,.42))
        for (z,h,w,mt,d) in ((H+.05,.24,W+.75,'vermillon',.34),(H+.27,.16,W+1.0,'laque',.46)):
            X=np.linspace(-w,w,15); c=lambda x:.24*(abs(x)/w)**2.4
            m.patch(mt,[[(x,y+d/2*k,z+c(x)+h/2*j) for k,j in ((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))] for x in X],[[(x,j*.3) for j in range(5)] for x in X],False,flip=False)
            for e in (-1,1): x=e*w; q=[(x,y-d/2,z+c(x)-h/2),(x,y+d/2,z+c(x)-h/2),(x,y+d/2,z+c(x)+h/2),(x,y-d/2,z+c(x)+h/2)]; m.quad(mt,q if e>0 else q[::-1])
    def lant(m,x,y):
        m.lathe('pierre',x,y,[(.3,0),(.3,.12),(.12,.2),(.1,.75),(.2,.85),(.26,.9)],8); m.box('papier',(x,y,1.05),(.26,.26,.3),faces='xXyY'); 
        for a in (-1,1):
            for b in (-1,1): m.box('pierre',(x+a*.15,y+b*.15,1.05),(.06,.06,.32))
        m.lathe('pierre',x,y,[(.26,.9),(.0,.9)][::-1] if False else [(.44,1.2),(.4,1.27),(.14,1.45),(.09,1.5),(.0,1.62)],4,a0=pi/4,a1=2*pi+pi/4,smooth=False); m.lathe('pierre',x,y,[(0,1.2),(.44,1.2)],4,a0=pi/4,a1=2*pi+pi/4,smooth=False); m.light('point',(x,y,1.05+.55),14,(1,.6,.25),.12); m.light('point',(x-.4*np.sign(x),y,1.0),10,(1,.6,.25),.1)
    def andon(m,s,y,w=3.0,h=2.25,z=1.62):
        x=s*2.45
        for e in (-1,1): m.box('laque',(x,y+e*(w/2+.09),z+.02),(.1,.09,h+.9+.0),faces='xXyYZ'); 
        for zz in (z-h/2-.05,z+h/2+.05): m.box('laque',(x,y,zz),(.1,w+.5,.09))
        m.box('laque',(x+s*.03,y,z),(.02,w+.1,h+.1),faces='xX'); m.box('vermillon',(x,y,z+h/2+.2),(.5,w+.9,.05),ry=s*.12); m.photo(x-s*.0,y,z,(-s,0,0),w,h,'andon'); m.light('area',(x-s*.12,y,z),46,(1,.80,.56),w*.8,h*.8,target=(0,y,z-.5)); m.block(x-.1,x+.1,y-w/2-.1,y+w/2+.1)
    B=Mod('B'); ground(B,0,L); stalks(B,0,L,46); torii(B,0); 
    for s in (-1,1): andon(B,s,L/2)
    lant(B,2.25,1.0); lant(B,-2.25,L-1.0)
    S=Mod('S'); N=Mod('N'); D=5.5
    for m,y0,y1,yw,sg in ((S,-D,0,-D+.6,1),(N,0,D,D-.6,-1)):
        ground(m,y0-(3 if sg>0 else 0),y1+(3 if sg<0 else 0)); stalks(m,y0-2,y1+2,70)
        for k in range(30): 
            x=rs.uniform(-5,5); yy=yw-sg*rs.uniform(1.0,4); r=rs.uniform(.05,.08); m.tube('tige',[(x,yy,-.1),(x+rs.normal(0,.2),yy,7),(x+rs.normal(0,.6),yy,14)],[r,r*.9,r*.5],6,grp='p')
        torii(m,yw,1.55,3.9,.17); m.box('laque',(0,yw-sg*.16,1.6),(2.75,.06,3.24)); portal(m,yw+sg*.02,sg,2.7,3.2,'back' if sg>0 else 'next',th=.12)
    torii(N,0); lant(S,2.2,-1.2); lant(N,-2.2,1.6); S.anchor('lift',(-2.55,-2.6,0),(1,0,0),free=True); S.anchor('texte',(2.4,-2.9,1.6),(-1,0,0),w=2.6,h=1.7)
    run('bambou',dict(S=S,B=B,N=N),dict(col=(.055,.10,.15),sun=dict(e=.35,c=(.55,.75,1),dir=(-.3,.4,.8),a=.12)),res=1024,spp=128,bay=L,info=dict(walk=[-1.75,1.75],capS=D-.4,capN=D-.4,occ=3.0),shots=[((0,-3,1.7),(0,20,2.2))],expo=2.2)

@world
def tokyo():
    mat('beton2',tex='concrete_wall_008',tint=(.62,.62,.64),tile=3,rough=.8); mat('tole',tex='corrugated_iron',tint=(.42,.47,.52),tile=1.6,rough=.5,metal=.3); mat('carreau',tex='metrotile',tint=(.34,.42,.44),tile=1.2,rough=.35); mat('bois3',tex='dark_wood',tint=(.55,.4,.34),tile=1.4,rough=.6); mat('asph',tex='asphalt_02',tint=(.42,.43,.46),tile=3.5,rough=.55); mat('alu2',col=(.45,.46,.48),rough=.4,metal=.8); mat('caisson',col=(.06,.06,.065),rough=.45,metal=.4); mat('plast',col=(.55,.56,.55),rough=.5)
    mat('n_rose',emit=(12,1.1,5.2),bk=.9); mat('n_cyan',emit=(.8,7.5,11),bk=.9); mat('n_ambre',emit=(12,5.2,1.0),bk=.8); mat('fen1',emit=(3.2,2.0,.9)); mat('fen2',emit=(.7,1.3,1.6)); mat('fen0',col=(.02,.025,.035),rough=.08); mat('chochin',emit=(5.5,.85,.28),bk=.9)
    L=8.; hw=3.0; H=10.5
    def bld(m,s,y0,y1,ds,mt,rs):
        x=s*(hw+ds); q=y1-y0; yc=(y0+y1)/2; f='x' if s>0 else 'X'
        m.box(mt,(x+s*.5,yc,H/2+.1),(1,q,H),faces=f+'yY'); X=lambda d: x-s*d
        for fl in range(1,4):
            z=2.9+fl*2.35-1.2+.6; n=max(1,int(q/1.55))
            for k in range(n):
                yy=y0+(k+.5)*q/n; r=rs.uniform(); g='fen1' if r<.4 else 'fen2' if r<.55 else 'fen0'; w,h=.95,1.25
                m.box(g,(X(.01),yy,z),(.02,w,h),faces=f); 
                for e in (-1,1): m.box('alu2',(X(.03),yy+e*w/2,z),(.07,.05,h+.05),faces=f+'yY'); m.box('alu2',(X(.03),yy,z+e*h/2),(.07,w+.05,.05),faces=f+'zZ')
                m.box('alu2',(X(.03),yy,z),(.05,.03,h),faces=f+'yY')
                if rs.uniform()<.5: m.prop('exterior_aircon_unit',(X(.28),yy+rs.uniform(-.2,.2),z-h/2-.72),rot=s*-pi/2 if s>0 else pi/2,ratio=.10,scale=.9)
                elif rs.uniform()<.4:
                    for t in np.linspace(-.5,.5,7): m.box('caisson',(X(.36),yy+t*w*1.1,z-h/2+.32),(.02,.02,.62),faces=f+'yY')
                    m.box('caisson',(X(.36),yy,z-h/2+.63),(.03,w*1.2,.03)); m.box('caisson',(X(.18),yy,z-h/2),(.38,w*1.2,.05))
        for yy in (y0+.12,y1-.18): m.tube('alu2',[(X(.09),yy,0),(X(.09),yy,H)],.05,7,grp='p')
        m.box('caisson',(X(.12),yc,3.02),(.24,q,.12),faces=f+'zZ')
    def neon(m,mt,pts,r=.022): m.tube(mt,pts,r,6)
    def shop(m,s,y,w,kind):
        x=s*hw; f='x' if s>0 else 'X'
        if kind=='izakaya':
            m.box('bois3',(x+s*.05,y,1.45),(.1,w,2.9),faces=f); m.box('fen1',(x-s*.01,y,1.55),(.02,w-.5,1.5),faces=f)
            for k in range(int(w/.32)+1): m.box('bois3',(x-s*.04,y-w/2+.2+k*.32,1.55),(.06,.05,1.6),faces=f+'yY')
            for k in range(4): m.box('noren',(x-s*.12,y-.72+k*.48,2.02),(.015,.44,.62),faces='xX')
            for e in (-1,1): m.lathe('chochin',x-s*.38,y+e*(w/2-.3),[(.09,2.02),(.17,2.1),(.21,2.3),(.21,2.42),(.17,2.62),(.09,2.7)],16); m.lathe('caisson',x-s*.38,y+e*(w/2-.3),[(0,1.98),(.1,1.98),(.1,2.03)],12); m.lathe('caisson',x-s*.38,y+e*(w/2-.3),[(.1,2.69),(.1,2.76),(0,2.76)],12); m.light('point',(x-s*.75,y+e*(w/2-.3),2.3),16,(1,.2,.07),.15)
            m.light('area',(x-s*.1,y,1.6),24,(1,.66,.32),w-.8,1.2,target=(0,y,1.2))
        else: m.box('tole',(x+s*.05,y,1.45),(.1,w,2.9),faces=f)
    mat('noren',col=(.03,.06,.22),rough=.9)
    B=Mod('B'); rs=np.random.RandomState(5)
    def street(m,y0,y1): m.quad('asph',[(-hw-1.2,y0,0),(hw+1.2,y0,0),(hw+1.2,y1,0),(-hw-1.2,y1,0)])
    street(B,0,L); 
    for s,cut,ms in ((-1,(0,4.6,8),('beton2','carreau')),(1,(0,3.4,8),('carreau','beton2'))):
        for i in range(2): bld(B,s,cut[i],cut[i+1],.12+.3*((i+(s>0))%2),ms[i],rs)
    def caisson(m,s,y,z,w,h,mt,tilt=0,k=1):
        x=s*(hw-.12); m.box('caisson',(x+s*.1,y,z),(.24,w+.24,h+.24),ry=-s*tilt); m.photo(x-s*.03,y,z,(-s,0,0),w,h,'neon',col=mt,tilt=tilt); 
        hh,ww=h/2+.17,w/2+.17; xx=x-s*.1; neon(m,mt,[(xx,y-ww,z-hh),(xx,y+ww,z-hh),(xx,y+ww,z+hh),(xx,y-ww,z+hh),(xx,y-ww,z-hh)]) if not tilt else None
        c={'n_rose':(1,.1,.45),'n_cyan':(.1,.7,1),'n_ambre':(1,.45,.1)}[mt]; m.light('area',(x-s*.2,y,z),70*k,(.95,.97,1),w*.8,h*.8,target=(0,y,z-.6)); 
        for e in (-1,1): m.light('area',(x-s*.25,y,z+e*hh),34*k,c,w,.08,target=(x-s*2,y,z+e*hh-.2*e))
    caisson(B,-1,2.3,2.15,3.4,2.5,'n_rose'); caisson(B,1,5.7,2.15,3.4,2.5,'n_cyan'); shop(B,-1,6.3,2.9,'izakaya'); shop(B,1,1.7,2.9,'izakaya'); caisson(B,-1,6.2,4.95,2.6,1.9,'n_ambre',0,.6); caisson(B,1,1.8,4.95,2.6,1.9,'n_rose',0,.6)
    B.block(-3.0,-2.7,.4,4.2); B.block(2.7,3.0,3.8,7.6)
    for s,y,z,mt in ((-1,4.45,5.6,'n_cyan'),(1,3.7,5.9,'n_ambre'),(1,7.75,7.4,'n_rose'),(-1,.25,7.6,'n_ambre')): B.box('caisson',(s*(hw-.62),y,z),(.86,.16,2.7)); B.anchor('enseigne',(s*(hw-.62),y-.09,z),(0,-1,0),w=.8,h=2.62,c=mt); B.anchor('enseigne',(s*(hw-.62),y+.09,z),(0,1,0),w=.8,h=2.62,c=mt); c={'n_rose':(1,.1,.45),'n_cyan':(.1,.7,1),'n_ambre':(1,.45,.1)}[mt]; B.light('point',(s*(hw-1.3),y,z-.6),26,c,.4)
    for k in range(5): y0_=rs.uniform(0,L); z=rs.uniform(6.2,9); B.tube('caisson',[(-hw-.1+6.2*t,y0_+rs.uniform(-.2,.2)*0+1.2*t,z-.5*math.sin(pi*t)) for t in np.linspace(0,1,9)],.014,4,grp='p')
    for k in range(3): B.tube('caisson',[((-2.75+.05*k),L*t,8.6+.13*k-.35*math.sin(pi*t)) for t in np.linspace(0,1,9)],.012,4,grp='p')
    B.anchor('distri',(2.62,.35,0),(-1,0,0)); B.box('plast',(2.75,.45,.95),(.6,.0001+.8,1.9),faces='yYZ') if False else None
    S=Mod('S'); N=Mod('N'); D=4.5
    for m,y0,y1,yw,sg in ((S,-D,0,-D,1),(N,0,D,D,-1)):
        street(m,y0-1,y1+1); bld(m,-1,y0,y1,.2,'beton2',rs); bld(m,1,y0,y1,.35,'carreau',rs); endwall(m,'beton2',yw,sg,hw+1,H,2.3,3.1); portal(m,yw,sg,2.3,3.1,'back' if sg>0 else 'next'); mt='n_cyan' if sg>0 else 'n_rose'; y=yw+sg*.08
        neon(m,mt,[(-1.3,y,0),(-1.3,y,3.25),(1.3,y,3.25),(1.3,y,0)],.03); neon(m,'n_ambre' if sg>0 else 'n_cyan',[(-1.45,y,0),(-1.45,y,3.4),(1.45,y,3.4),(1.45,y,0)],.02); m.light('area',(0,yw+sg*.4,3.3),60,(.1,.7,1) if sg>0 else (1,.1,.45),2.6,.1,target=(0,yw+sg*2,1)); shop(m,1,yw+sg*2.3,2.9,'izakaya')
        for k in range(3): m.box('fen1' if k%2 else 'fen2',((k-1)*1.9,yw+sg*.01,6.6),(1.1,.02,1.3),faces='Y' if sg>0 else 'y')
    S.anchor('lift',(-hw-.18,-D/2,0),(1,0,0)); S.anchor('enseigneT',(0,-D+.12,4.3),(0,1,0),w=4.4,h=1.1); S.anchor('nom',(hw-.05,-1.0,4.6),(-1,0,0),w=3.4,h=1.7)
    run('tokyo',dict(S=S,B=B,N=N),dict(col=(.012,.014,.03)),res=1024,spp=192,bay=L,info=dict(walk=[-2.55,2.55],capS=D,capN=D,occ=2.4),shots=[((0,-3,1.7),(0,20,2.6))],expo=1.6)

@world
def metro():
    mat('faience',tex='metrotile',tint=(1,1,1),tile=.6,rough=.4,envI=1.2); mat('faience2',tex='metrotile',tint=(.05,.20,.42),tile=.6,rough=.35); mat('quai',tex='asphalt_02',tint=(.72,.70,.68),tile=2.4,rough=.5); mat('nez',tex='white_stucco',tint=(.85,.82,.72),tile=2,rough=.6); mat('podo',col=(.8,.62,.1),rough=.6); mat('ballast',tex='gravel_ground_01',tint=(.32,.29,.26),tile=1.2,rough=1); mat('rail',col=(.5,.48,.46),rough=.25,metal=1); mat('trav',tex='dark_wood',tint=(.4,.32,.28),tile=1,rough=.9); mat('tube',emit=(7.2,7.4,7.0),bk=9); mat('coque',col=(.78,.22,.03),rough=.28); mat('noirt',col=(.012,.012,.014),rough=.9); mat('email',col=(.02,.09,.30),rough=.12)
    L=10.; cx,a,cz,b=1.,5.,1.1,4.0; q=0.3; pit=-1.05
    T=np.linspace(math.radians(-13),math.radians(193),41); el=[(cx+a*math.cos(t),cz+b*math.sin(t)) for t in T]
    def tube(m,y0,y1):
        # voûte (parcours est -> ouest)
        lo=[p for p in el]; m.ext('faience',lo,y0,y1,smooth=True,ny=1)
        xe,ze=el[0]; xw,zw=el[-1]; m.ext('faience',[(xe,0),(xe,ze)],y0,y1); m.ext('faience2',[(xw,zw),(xw,pit)],y0,y1)
        m.ext('quai',[(q+.55,0),(xe,0)],y0,y1); m.ext('nez',[(q,0),(q+.4,0)],y0,y1); m.ext('podo',[(q+.4,.004),(q+.55,.004)],y0,y1); m.ext('nez',[(q-.06,-.14),(q-.06,0),(q,0)][::1],y0,y1); m.ext('faience2',[(q,pit),(q,-.1)],y0,y1); m.ext('ballast',[(xw,pit),(q,pit)],y0,y1)
        n=int(round((y1-y0)/.62))
        for k in range(n): m.box('trav',(-1.75,y0+(k+.5)*(y1-y0)/n,pit+.05),(2.4,.24,.1),faces='yYZ')
        for x in (-2.47,-1.03): m.box('rail',(x,(y0+y1)/2,pit+.17),(.07,y1-y0,.14),faces='xXZ')
        for x in (2.9,-.9): 
            k=int((y1-y0)//2.5)
            for j in range(k): y=y0+(j+.5)*(y1-y0)/k; m.box('tube',(x,y,4.32),(.09,1.9,.05)); m.box('noirt',(x,y,4.39),(.2,2.0,.08),faces='xXyYZ'); m.tube('noirt',[(x,y,4.42),(x,y,5.2)],.012,5,grp='p')
    def cadre(m,x,s,y,z,w,h):
        t=.17
        for e in (-1,1): m.box('faience2',(x,y+e*(w/2+t/2),z),(.16,t,h+2*t),bev=.02); m.box('faience2',(x,y,z+e*(h/2+t/2)),(.16,w,t),bev=.02)
        m.box('noirt',(x+s*.05,y,z),(.02,w,h),faces='xX'); m.photo(x+s*.03,y,z,(-s,0,0),w,h,'affiche')
    B=Mod('B'); tube(B,0,L)
    for y in (2.6,7.4): cadre(B,5.72,1,y,2.02,3.9,2.75); cadre(B,-3.68,-1,y,2.0,3.9,2.75)
    B.anchor('station',(5.62,0.0,3.05),(-1,0,0),w=.1,h=.1); B.box('email',(5.70,0,2.35),(.06,.78,1.9),bev=.01); B.anchor('plan',(5.66,0,2.35),(-1,0,0),w=.68,h=1.8)
    for k in range(4):
        y=L/2-1.02+k*.68; x=5.28
        B.bbox('coque',(x-.12,y,.46),(.5,.56,.07),0,0,.06,.03); B.bbox('coque',(x+.17,y,.76),(.07,.56,.62),0,0,.14,.03); B.box('noirt',(x+.05,y,.22),(.08,.08,.44))
    B.box('noirt',(5.36,L/2,.4),(.08,2.9,.08)); B.block(4.9,5.8,L/2-1.45,L/2+1.45); 
    S=Mod('S'); N=Mod('N'); D=4.
    for m,y0,y1,yw,sg in ((S,-D,0,-D,1),(N,0,D,D,-1)):
        tube(m,y0,y1); 
        # tympan : éventail au-dessus de z=3.1 + côtés, trou de porte (x 1.9..4.3) et tunnel (x -3.4..0.1)
        x0,x1,dh=1.95,4.35,3.1; tx0,tx1,th=-3.45,.12,2.9
        P=[(x,z) for x,z in el if z>=th+.35]; c=(1.,th+.35); n0=[(P[0][0],th+.35)] if P[0][1]>th+.35 else []; V=[(c[0],yw,c[1])]+[(x,yw,z) for x,z in P]; F=[(0,i+2,i+1) if sg>0 else (0,i+1,i+2) for i in range(len(P)-1)]; F=[f[::-1] for f in F]; m._add('faience',V,F,[(v[0],v[2]) for v in V],False)
        xa,xb=min(p[0] for p in P),max(p[0] for p in P); f='Y' if sg>0 else 'y'; Z=th+.35
        def pan(mt,xl,xr,zl,zh): m.box(mt,((xl+xr)/2,yw-sg*.3,(zl+zh)/2),(xr-xl,.6,zh-zl),faces=f+'xXzZ')
        pan('faience',x1,6.1,0,Z); pan('faience',x0,x1,dh,Z); pan('faience',tx1,x0,pit,Z); pan('faience',tx0,tx1,th,Z); pan('faience',-4.3,tx0,pit,Z)
        doorT=[(x0-.16,x0),(x1,x1+.16)]; 
        for l,r in doorT: m.box('faience2',((l+r)/2,yw+sg*.03,dh/2),(r-l,.12,dh+.16*0+.0)); 
        m.box('faience2',((x0+x1)/2,yw+sg*.03,dh+.08),(x1-x0+.32,.12,.16)); m.quad('quai',[(x0,yw-.6,.002),(x1,yw-.6,.002),(x1,yw+.6,.002),(x0,yw+.6,.002)]); portal(m,yw,sg,x1-x0,dh,'back' if sg>0 else 'next',x=(x0+x1)/2)
        # tunnel
        ln=60; ya,yb=(yw-ln,yw-.0) if sg>0 else (yw,yw+ln); m.ext('noirt',[(tx0,pit),(tx1,pit),(tx1,th),(tx0,th),(tx0,pit)],ya,yb)
        for x in (-2.47,-1.03): m.box('rail',(x,(ya+yb)/2,pit+.17),(.07,ln,.14),faces='xXZ')
        for k in range(6): m.box('tube',(tx0+.1,yw-sg*(5+k*9),2.1),(.05,.5,.05))
    S.anchor('lift',(5.86,-D/2,0),(-1,0,0)); S.anchor('train',(-1.75,0,pit),(0,1,0)); N.anchor('hublot',(1.2,D-.02,4.2),(0,-1,0),w=3.2,h=.9)
    run('metro',dict(S=S,B=B,N=N),dict(col=(0,0,0)),res=1024,spp=192,bay=L,info=dict(walk=[.75,5.0],capS=D,capN=D,occ=.9,cx=3.15),shots=[((3.2,-2.6,1.7),(1.6,24,2.2))],expo=1)

@world
def ocean():
    mat('acier',col=(.32,.36,.38),rough=.32,metal=.9); mat('passerelle',tex='metal_plate' if False else 'smooth_concrete_floor',tint=(.35,.55,.68),tile=3,rough=.25); mat('sable',tex='coast_sand_01',tint=(1.0,1.06,.92),tile=2.6,rough=1); mat('verre',fx='verre'); mat('led',emit=(.6,3.4,5.2),bk=1.2)
    CO=[('corail1',(.88,.10,.16)),('corail2',(.88,.34,.05)),('corail3',(.62,.12,.75)),('corail4',(.88,.66,.22)),('corail5',(.08,.62,.55))]
    for n,c in CO: mat(n,col=c,rough=.8)
    mat('rochem',tex='rock_wall_10',tint=(.75,.95,.95),tile=3,rough=1)
    L=6.; rs=np.random.RandomState(3); R_=2.75; zc=.55
    arc=np.linspace(math.radians(-11.5),math.radians(191.5),33)
    def tunnel(m,y0,y1):
        m.ext('passerelle',[(-2.05,0),(2.05,0)],y0,y1)
        for s in (-1,1): p=[(s*2.05,0),(s*2.05,.12),(s*2.2,.14),(s*2.62,.14),(s*2.72,.0),(s*2.75,-1.3)]; m.ext('acier',p if s>0 else p[::-1],y0,y1); m.box('led',(s*2.045,(y0+y1)/2,.09),(.012,y1-y0,.025),faces='x' if s>0 else 'X')
        P=[(R_*math.cos(t),zc+R_*math.sin(t)) for t in arc]; m.ext('verre',P,y0,y1,smooth=True)
    def rib(m,y,w=.13):
        for r0,r1,fl in ((R_-.09,R_+.13,False),):
            for mt,ra,rb,ya,yb,f in (('acier',r0,r0,y-w,y+w,False),('acier',r1,r1,y-w,y+w,True)): m.patch(mt,[[(ra*math.cos(t),yy,zc+ra*math.sin(t)) for yy in (ya,yb)] for t in arc],[[(t*2,yy) for yy in (ya,yb)] for t in arc],True,flip=f)
            for yy,f in ((y-w,False),(y+w,True)): m.patch('acier',[[(r*math.cos(t),yy,zc+r*math.sin(t)) for r in (r0,r1)] for t in arc],[[(t*2,r) for r in (r0,r1)] for t in arc],False,flip=not f)
        for t in arc[2:-2:3]:
            for e in (-1,1): m.box('acier',((r0-.01)*math.cos(t),y+e*.09,zc+(r0-.01)*math.sin(t)),(.03,.03,.03),ry=-t)
    def bed(m,y0,y1,per=True):
        X=np.concatenate([np.linspace(2.7,9,12),np.linspace(10.5,26,8)]); n=max(6,int((y1-y0)/.5)); Y=np.linspace(0,1,n+1)
        for s in (-1,1):
            P=[]
            for j,x in enumerate(X):
                row=[]
                for t in Y:
                    ang=2*pi*t; h=-1.25+.16*(x-2.7)**.75+.55*min(1,(x-2.7)/2)*fbm(math.cos(ang)*.5+s*5,math.sin(ang)*.5,x*.4,2); row.append((s*x,y0+(y1-y0)*t,h))
                P.append(row)
            m.patch('sable',P,[[(p[0],p[1]) for p in r] for r in P],True,flip=s<0)
    def rock(m,x,y,z,r,seed):
        U=np.linspace(0,2*pi,17); Vv=np.linspace(-pi/2+.01,pi/2-.01,10); P=[]
        for v in Vv: P.append([(x+rr*math.cos(v)*math.cos(u),y+rr*math.cos(v)*math.sin(u),z+rr*.75*math.sin(v)) for u in U for rr in [r*(1+.55*fbm(math.cos(v)*math.cos(u)*1.3,math.cos(v)*math.sin(u)*1.3,math.sin(v)*1.3,seed))]])
        m.patch('rochem',P,[[(u*r,v*r) for u in U] for v in Vv],True,flip=True,grp='p')
    def coral(m,x,y,z,k,c):
        if k==0:
            def br(p,d,l,r,n):
                q=p+d*l; m.tube(c,[p,(p+q)/2+rs.normal(0,.02,3),q],[r,r*.85,r*.7],5,grp='p')
                if n:
                    for _ in range(3): e=d+rs.normal(0,.55,3); e[2]=abs(e[2])+.25; e/=np.linalg.norm(e); br(q,e,l*.72,r*.68,n-1)
            br(np.array([x,y,z]),np.array([0,0,1.]),rs.uniform(.25,.42),.055,3)
        elif k==1:
            for j in range(7): a=rs.uniform(0,6.3); d=rs.uniform(0,.3); h=rs.uniform(.3,.9); r=rs.uniform(.05,.1); m.lathe(c,x+d*math.cos(a),y+d*math.sin(a),[(r*.7,z-.1),(r,z+h*.5),(r*1.25,z+h),(r*.8,z+h+.02),(r*.6,z+h-.15)],9,grp='p')
        else:
            U=np.linspace(-1,1,13); V_=np.linspace(0,1,7); a=rs.uniform(0,3.1); sc=rs.uniform(.6,1.1); P=[[(x+math.cos(a)*u*v*sc*.7,y+math.sin(a)*u*v*sc*.7+.05*math.sin(u*9)*v,z-.05+v*sc*(1-.35*u*u)) for u in U] for v in V_]; m.patch(c,P,[[(u,v) for u in U] for v in V_],True,grp='p'); m.patch(c,P,[[(u,v) for u in U] for v in V_],True,flip=True,grp='p')
    def reef(m,y0,y1,n):
        for s in (-1,1):
            for k in range(n):
                x=rs.uniform(3.4,8.5); y=rs.uniform(y0+.4,y1-.4); z=-1.25+.16*(x-2.7)**.75
                if rs.uniform()<.3: r=rs.uniform(.35,.95); rock(m,s*x,y,z,r,rs.randint(99)); z+=r*.55
                for _ in range(2): coral(m,s*x+rs.normal(0,.3),y+rs.normal(0,.3),z,rs.randint(3),CO[rs.randint(5)][0])
    B=Mod('B'); tunnel(B,0,L); rib(B,0); rib(B,L/2); bed(B,0,L); reef(B,0,L,15)
    for s in (-1,1): B.photo(s*3.75,L/4 if s<0 else 3*L/4,1.72,(-s,0,0),3.1,2.3,'verre',tilt=0); B.photo(s*3.75,3*L/4 if s<0 else L/4,1.72,(-s,0,0),2.4,1.8,'verre') if False else None
    S=Mod('S'); N=Mod('N'); D=3.6
    for m,y0,y1,yw,sg in ((S,-D,0,-D,1),(N,0,D,D,-1)):
        tunnel(m,y0,y1); bed(m,y0-(16 if sg>0 else 0),y1+(16 if sg<0 else 0)); reef(m,min(y0,yw-sg*8),max(y1,yw-sg*8),16); 
        P=[(R_*math.cos(t),zc+R_*math.sin(t)) for t in arc if math.sin(t)>=.0]; f='Y' if sg>0 else 'y'
        dw,dh=1.9,2.55; c=(0,dh+.12); V=[(c[0],yw,c[1])]+[(x,yw,z) for x,z in P if z>=dh+.0]; F=[(0,i+1,i+2) for i in range(len(V)-2)]; F=F if sg<0 else [q[::-1] for q in F]; m._add('acier',V,F[::1],[(v[0],v[2]) for v in V],False)
        for s in (-1,1): m.box('acier',(s*(dw/2+2.75)/2,yw-sg*.25,(dh+.12)/2),(2.75-dw/2,.5,dh+.12),faces=f+('x' if s>0 else 'X'))
        m.box('acier',(0,yw-sg*.25,dh+.06),(dw,.5,.12),faces=f+'z'); 
        for s in (-1,1): m.box('led',(s*(dw/2+.05),yw+sg*.01,dh/2),(.03,.03,dh))
        m.box('led',(0,yw+sg*.01,dh+.06),(dw+.13,.03,.03)); portal(m,yw,sg,dw,dh,'back' if sg>0 else 'next'); m.light('area',(0,yw+sg*.6,2.7),18,(.5,.85,1),1.6,.2,target=(0,yw+sg*1.2,0))
        rib(m,yw+sg*.13)
    rib(N,0) ; S.anchor('lift',(-1.95,-D/2,0),(1,0,0))
    for s in (-1,1):
        for y in (1.5,4.5): B.light('area',(s*4.6,y,3.4),30,(1,.86,.70),1.6,1.6,target=(s*5.0,y,-1.2))
    for m,y in ((B,1.5),(B,4.5)): m.light('area',(0,y,9),620,(.30,.72,1),16,6.,target=(0,y,0))
    for m,y in ((S,-6),(N,6)): m.light('area',(0,y,9),1500,(.30,.72,1),16,14.,target=(0,y,0))
    ex={}
    for k,a,sc,r in (('baleine','bronze_whale_statue',1,.7),('requin','bronze_shark_statue',1,.6),('raie','bronze_ray_statue',1,.6)): z=Mod(k); z.prop(a,(0,0,0),ratio=r); ex[k]=z
    run('ocean',dict(S=S,B=B,N=N,**ex),dict(col=(.03,.12,.20)),res=1024,spp=160,bay=L,info=dict(walk=[-1.75,1.75],capS=D,capN=D,occ=1.6),shots=[((0,-2.4,1.7),(0,20,1.9))],expo=1)

@world
def glace():
    mat('ice',tex='glace',tint=(.50,.74,.82),tile=4.5,rough=.22,nrm=1.3,minL=.0,envI=1.4); mat('neige',tex='snow_02',tint=(.95,1.02,1.05),tile=4,rough=.9); mat('solg',tex='glace',tint=(.20,.38,.46),tile=6,rough=.08,nrm=.35); mat('veine',emit=(.35,2.6,4.6),bk=2.2); mat('glacon',fx='glacon')
    L=9.
    def rad(t,y,seed=0):
        a=2*pi*y/L; q=1.15; n=fbm(math.cos(t)*1.5+7,math.sin(t)*1.5+q*math.cos(a)*.8,q*math.sin(a)*.8,3,5)
        return 1+.30*n+.06*math.sin(5*t+math.sin(a))
    def cave(m,y0,y1,shut=None):
        nt=80; n=max(8,int((y1-y0)/.25)); Y=np.linspace(y0,y1,n+1); Pt=np.zeros((nt+1,n+1,3)); i0,i1=16,26
        def op(y): return math.radians(93+11*math.sin(2*pi*y/L)+4*math.sin(6*pi*y/L+1)), math.radians(1.2+13*max(0,.5-.5*math.cos(2*pi*y/L+.6))**1.3+1.6*math.sin(8*pi*y/L)**2)
        TT=np.zeros((nt+1,n+1))
        for j,y in enumerate(Y):
            if shut is None: c,wd=op(y); TT[:,j]=np.interp(np.arange(nt+1),[0,i0,i1,nt],[0,c-wd,c+wd,2*pi])
            else: TT[:,j]=np.linspace(0,2*pi,nt+1)
            for i in range(nt+1):
                t=TT[i,j]; k=1.
                if shut is not None: k=min(1,.52+.48*(abs(y-shut)/3.4)**.6)
                r=rad(t,y); Pt[i,j]=(4.7*k*r*math.cos(t),y,max(1.5+3.6*k*r*math.sin(t),-.02))
        idx=np.arange((nt+1)*(n+1)).reshape(nt+1,n+1); F=[]
        for i in range(nt):
            for j in range(n):
                if max(Pt[i,j,2],Pt[i+1,j,2],Pt[i+1,j+1,2],Pt[i,j+1,2])<0: continue
                if shut is None and i0<=i<i1: continue
                F.append((idx[i,j],idx[i+1,j],idx[i+1,j+1],idx[i,j+1]))
        arc=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Pt[:,0],axis=0),axis=1))]); UV=np.array([[(Y[j],arc[i]) for j in range(n+1)] for i in range(nt+1)]).reshape(-1,2)
        m._add('ice',Pt.reshape(-1,3),F,UV,True)
        if shut is None:
            for ii,s in ((i0,1),(i1,-1)):
                P=[]
                for h in (0,.25,.7,1.5):
                    P.append([(Pt[ii,j,0]+s*(.10*h+.16*h*fbm(math.cos(2*pi*Y[j]/L)*2,math.sin(2*pi*Y[j]/L)*2,h*2,4)),Y[j],Pt[ii,j,2]+h) for j in range(n+1)])
                m.patch('ice' ,P,[[(p[1],p[2]) for p in r] for r in P],True,flip=s<0)
        m.quad('solg',[(-3.1,y0,0),(3.1,y0,0),(3.1,y1,0),(-3.1,y1,0)])
        for s in (-1,1):
            X=np.linspace(2.5,6.2,8); P=[[(s*x,y,-.02+.42*((x-2.5)/2.4)**1.6+.10*(x>2.6)*fbm(x,math.cos(2*pi*y/L)*2,math.sin(2*pi*y/L)*2,5)) for y in Y] for x in X]; m.patch('neige',P,[[(p[0],p[1]) for p in r] for r in P],True,flip=s<0)
    rs=np.random.RandomState(9)
    def stalac(m,y0,y1,n):
        for k in range(n):
            t=math.radians(rs.choice([rs.uniform(25,62),rs.uniform(122,155)])); y=rs.uniform(y0,y1); r=rad(t,y); x=4.7*r*math.cos(t); z=1.5+3.6*r*math.sin(t); h=rs.uniform(.4,1.5); w=h*.11; m.lathe('ice',x,y,[(.005,z-h),(w*.35,z-h*.7),(w*.7,z-h*.3),(w*1.3,z+.12),(w*2,z+.3)],8,grp='p')
    def bloc(m,s,y,w=3.3,h=2.5):
        x=s*2.95; z=h/2+.25; m.quad('neige',[(x-.6,y-w/2-.3,.06),(x+.6,y-w/2-.3,.06),(x+.6,y+w/2+.3,.06),(x-.6,y+w/2+.3,.06)]) if False else None
        m.photo(x-s*.12,y,z+.02,(-s,0,0),w-.35,h-.3,'glace'); m.anchor('glacon',(x,y,z),(-s,0,0),w=w,h=h,d=.62); m.light('area',(x-s*.7,y,z),30,(.9,.97,1),w*.7,h*.7,target=(0,y,z-.7)); m.light('area',(x+s*.75,y,z),14,(.45,.95,1),w*.8,h*.8,target=(x+s*3,y,z+.4)); m.block(x-.42,x+.42,y-w/2-.1,y+w/2+.1)
    B=Mod('B'); cave(B,0,L); stalac(B,0,L,26); bloc(B,-1,2.4); bloc(B,1,2.4+.0); bloc(B,-1,6.9); bloc(B,1,6.9)
    for s in (-1,1): B.light('point',(s*3.9,4.65,.7),9,(.35,.9,1),.3)
    B.light('area',(0,0,8.),420,(.45,1,.78),3,4,target=(0,0,0)); B.light('area',(0,L/2,9.),700,(.80,.96,1),3,4,target=(0,L/2,0))
    S=Mod('S'); N=Mod('N'); D=6.
    for m,y0,y1,yw,sg in ((S,-D,0,-D,1),(N,0,D,D,-1)):
        cave(m,y0,y1,shut=yw); f='Y' if sg>0 else 'y'; dw,dh=2.1,3.0; yy=yw+sg*.4
        for s in (-1,1): m.box('ice',(s*(dw/2+2.2),yy-sg*.2,2.4),(4.4,.4,5.4),faces=f+('x' if s>0 else 'X'))
        m.box('ice',(0,yy-sg*.2,(dh+5.1)/2),(dw,.4,5.1-dh),faces=f+'z'); 
        for s in (-1,1): m.box('veine',(s*(dw/2+.06),yy+sg*.02,dh/2),(.05,.05,dh)); 
        m.box('veine',(0,yy+sg*.02,dh+.05),(dw+.17,.05,.05)); portal(m,yy,sg,dw,dh,'back' if sg>0 else 'next',th=.38); m.light('area',(0,yy+sg*.8,3.2),40,(.45,.88,1),2,.3,target=(0,yy+sg*1.5,0)); m.light('point',(0,yw+sg*3.4,2.9),36,(.6,.93,1),.5)
    S.anchor('lift',(-2.4,-2.4,0),(1,0,0),free=True)
    run('glace',dict(S=S,B=B,N=N),dict(col=(.05,.16,.15)),res=1024,spp=160,bay=L,info=dict(walk=[-2.7,2.7],capS=D-.6,capN=D-.6,occ=1.3),shots=[((0,-3.6,1.7),(0,20,2.0))],expo=1,bounces=6)

@world
def orbite():
    mat('coqueb',tex='white_stucco',tint=(.92,.95,1.0),tile=4,rough=.38,nrm=.25); mat('joint',col=(.05,.055,.06),rough=.5); mat('solo',col=(.03,.034,.04),rough=.14); mat('grille',tex='metal_plate',tint=(.35,.4,.45),tile=1,rough=.4,metal=.6); mat('ledb',emit=(6.5,7.6,9),bk=1.4); mat('ledo',emit=(10,3.6,.8),bk=.9); mat('titane',col=(.42,.44,.47),rough=.3,metal=1); mat('vitre',fx='vitre')
    L=7.
    # section (x,z), sens anti-horaire : sol, mur droit, plafond, puis baie vitrée à gauche
    R1=[(3.0,0),(3.25,.12),(3.45,.5)]; R2=[(3.45,.5),(3.62,1.2),(3.68,2.0),(3.62,2.8),(3.42,3.5)]; R3=[(3.42,3.5),(3.05,4.0),(2.5,4.35),(1.7,4.55),(.6,4.62)]; C=[(.0,4.62),(-1.4,4.55),(-2.2,4.4)]; G0,G1=(-2.2,4.4),(-3.7,.55); G2=[(-3.7,.55),(-3.62,.2),(-3.3,.0)]
    def hull(m,y0,y1):
        m.ext('solo',[(-2.9,0),(-1.2,0)],y0,y1); m.ext('solo',[(-1.2,0),(1.2,0)],y0,y1); m.ext('solo',[(1.2,0),(3.0,0)],y0,y1); m.ext('grille',[(-3.3,0),(-2.9,0)],y0,y1); m.ext('coqueb',R1,y0,y1,smooth=True); m.ext('coqueb',R2,y0,y1,smooth=True); m.ext('coqueb',R3,y0,y1,smooth=True); m.ext('ledb',[(.6,4.62),(.0,4.62)],y0,y1); m.ext('coqueb',C,y0,y1,smooth=True); m.ext('coqueb',G2,y0,y1,smooth=True)
        m.ext('vitre',[G0,(-3.05,3.5),(-3.55,2.4),(-3.75,1.4),G1],y0,y1,smooth=True); m.box('ledo',(3.03,(y0+y1)/2,.03),(.02,y1-y0,.03),faces='xXZ'); m.box('ledb',(-3.3,(y0+y1)/2,.03),(.02,y1-y0,.03),faces='xXZ')
        for x in (-1.2,1.2): m.box('titane',(x,(y0+y1)/2,.002),(.03,y1-y0,.006),faces='Z')
    sec=[(3.0,0)]+R1[1:]+R2[1:]+R3[1:]+C+[(-3.05,3.5),(-3.55,2.4),(-3.75,1.4)]+G2
    def rib(m,y,w=.26,d=.2):
        S_=np.array(sec); c=np.array([0,2.2]); I=c+(S_-c)*(1-d/3.6); O=c+(S_-c)*1.03
        m.patch('coqueb',[[(p[0],yy,p[1]) for yy in (y-w,y+w)] for p in I],[[(i*.6,yy) for yy in (y-w,y+w)] for i in range(len(I))],True)
        for e in (-1,1): m.patch('joint',[[(q[0],y+e*w,q[1]) for q in (p,o)] for p,o in zip(I,O)],[[(i*.6,j) for j in (0,.2)] for i in range(len(I))],False,flip=(e>0))
        J=c+(S_-c)*(1-(d+.012)/3.6); m.patch('ledb',[[(p[0],yy,p[1]) for yy in (y-.03,y+.03)] for p in J[3:13]],[[(i*.6,yy) for yy in (0,.06)] for i in range(10)],True)
    B=Mod('B'); hull(B,0,L); rib(B,0)
    for y in (2.05,5.0): B.box('joint',(3.60,y,2.02),(.10,2.86,2.12),bev=.02); B.photo(3.53,y,2.02,(-1,0,0),2.7,1.98,'ecran'); B.light('area',(3.3,y,2.0),26,(.95,.97,1),2.3,1.6,target=(0,y,1.2))
    B.photo(-2.2,3.5,1.75,(1,0,0),2.5,1.85,'holo'); B.lathe('titane',-2.2,3.5,[(.55,0),(.55,.1),(.5,.16),(.3,.18),(0,.18)],32); B.lathe('ledb',-2.2,3.5,[(.36,.185),(.0,.187)][::1],32); B.block(-2.75,-1.65,2.95,4.05)
    B.light('area',(-4.4,L/2,2.2),420,(.45,.68,1),L,3.4,target=(0,L/2,1.8)) 
    for y in (0,): B.light('area',(-4.6,L/2,-.5),160,(.35,.62,1),L,2,target=(0,L/2,3.5))
    S=Mod('S'); N=Mod('N'); D=3.8
    for m,y0,y1,yw,sg in ((S,-D,0,-D,1),(N,0,D,D,-1)):
        hull(m,y0,y1); dw,dh=2.0,2.8; f='Y' if sg>0 else 'y'
        V=[(0,yw,dh+.15)]+[(x,yw,z) for x,z in sec if z>dh+.1]; F=[(0,i+1,i+2) for i in range(len(V)-2)]; F=F if sg<0 else [q[::-1] for q in F]; m._add('coqueb',V,F,[(v[0],v[2]) for v in V],False)
        for s in (-1,1): m.box('coqueb',(s*(dw/2+3.75)/2,yw-sg*.3,(dh+.35)/2),(3.75-dw/2,.6,dh+.35),faces=f+('x' if s>0 else 'X'))
        m.box('coqueb',(0,yw-sg*.3,dh+.18),(dw,.6,.36),faces=f+'z'); m.quad('solo',[(-1,yw-.6,.0),(1,yw-.6,.0),(1,yw+.6,.0),(-1,yw+.6,.0)])
        pts=[(-dw/2-.1,0),(-dw/2-.1,dh-.35),(-dw/2+.35,dh+.1),(dw/2-.35,dh+.1),(dw/2+.1,dh-.35),(dw/2+.1,0)]; m.tube('ledo',[(x,yw+sg*.03,z) for x,z in pts],.022,6); portal(m,yw,sg,dw,dh,'back' if sg>0 else 'next'); m.light('area',(0,yw+sg*1,4.2),50,(.9,.95,1),2,.4,target=(0,yw+sg*1,0)); m.light('area',(-4.4,(y0+y1)/2,2.2),200,(.45,.68,1),D,3.4,target=(0,(y0+y1)/2,1.8))
    rib(N,0); S.anchor('lift',(3.42,-D/2,0),(-1,0,0))
    run('orbite',dict(S=S,B=B,N=N),dict(col=(.004,.006,.012)),res=1024,spp=160,bay=L,info=dict(walk=[-2.9,2.8],capS=D,capN=D,occ=1.6),shots=[((.4,-2.6,1.7),(-.6,20,2.0))],expo=.8)

@world
def maison():
    mat('papierp',tex='floral_jacquard',tint=(1.0,1.75,1.25),tile=1.6,rough=.85); mat('boiserie',tex='white_stucco',tint=(.80,.76,.66),tile=2,rough=.5,nrm=.3); mat('plaf',tex='white_stucco',tint=(.92,.88,.80),tile=3,rough=.9); mat('parq',tex='herringbone_parquet',tint=(.72,.52,.38),tile=2.6,rough=.36); mat('poutre',tex='dark_wood',tint=(.7,.55,.45),tile=1.5,rough=.7); mat('rideau',tex='velour_velvet',tint=(.42,.10,.12),tile=1,rough=.95); mat('abat',emit=(4.6,2.7,1.15),bk=.8); mat('nuitf',emit=(.10,.17,.34),bk=1); mat('tapis',tex='persan',tint=(1.15,1.1,1.05),tile=1,rough=1); mat('tapisb',col=(.55,.40,.22),rough=1); mat('brique',tex='worn_brick',col=(.32,.12,.08),rough=.9) if False else mat('brique',col=(.23,.085,.06),rough=.9); mat('suie',col=(.015,.012,.01),rough=1); mat('manteau',tex='marble_01',tint=(1.1,1.05,1),tile=2,rough=.3)
    L=7.2; hw=3.3; H=3.15
    def room(m,y0,y1,win=False):
        m.ext('parq',[(-hw,0),(hw,0)],y0,y1); m.ext('plaf',[(hw,H),(-hw,H)],y0,y1)
        for s in (-1,1):
            def E(mt,pr,a=y0,b=y1): pr=[(s*x,z) for x,z in pr]; m.ext(mt,pr if s>0 else pr[::-1],a,b)
            E('boiserie',[(hw-.035,0),(hw-.035,.16),(hw-.015,.18),(hw-.015,.86),(hw-.05,.88),(hw-.05,.93),(hw,.95)]); 
            segs=[(y0,y1,.95,H-.12)]
            if win and s>0: a,b=y0+1.0,y0+2.6; segs=[(y0,a,.95,H-.12),(b,y1,.95,H-.12),(a,b,2.55,H-.12)]
            for a,b,c,d in segs: wallquad(m,'papierp',s*hw,a,b,c,d,s)
            E('boiserie',[(hw,H-.12),(hw-.06,H-.06),(hw-.12,H)])
            n=int((y1-y0)/.8)
            for k in range(n): yc=y0+(k+.5)*(y1-y0)/n; w=(y1-y0)/n*.72; m.box('boiserie',(s*(hw-.022),yc,.52),(.022,w,.44),bev=.008)
        for k in range(int(round((y1-y0)/1.2))): m.box('poutre',(0,y0+.6+k*1.2,H-.09),(2*hw-.2,.17,.2),faces='yYz')
    def cadreb(m,s,y,z,w,h): m.photo(s*hw,y,z,(-s,0,0),w,h,'bois')
    def lampe(m,x,y,z0,h=.0,e=60): m.lathe('brass',x,y,[(.11,z0),(.11,z0+.03),(.03,z0+.06),(.05,z0+.18),(.02,z0+.3),(.015,z0+.42)],16,grp='p'); m.lathe('abat',x,y,[(.21,z0+.36),(.13,z0+.62)],24); m.light('point',(x,y,z0+.72),e,(1,.80,.58),.09); m.light('point',(x,y,z0+.25),e*.5,(1,.80,.58),.07)
    B=Mod('B'); room(B,0,L,True)
    a,b=1.0,2.6; y=(a+b)/2; B.quad('nuitf',[(hw+.22,a,.95),(hw+.22,b,.95),(hw+.22,b,2.55),(hw+.22,a,2.55)][::-1]); B.anchor('fenetre',(hw+.2,y,1.75),(-1,0,0),w=1.6,h=1.6)
    for yy in (a,b): B.box('boiserie',(hw+.1,yy,1.75),(.24,.05,1.65)); 
    for zz in (.95,2.55): B.box('boiserie',(hw+.09,y,zz),(.34,1.75,.06))
    B.box('boiserie',(hw+.1,y,1.75),(.05,.045,1.6)); B.box('boiserie',(hw+.1,y,1.95),(.05,1.6,.04))
    for e in (-1,1):
        X=np.linspace(-.27,.27,15); m_=B; P=[[(hw-.13+.035*math.sin(i*1.9),y+e*1.02+t,z) for z in (.05,2.78)] for i,t in enumerate(X)]; B.patch('rideau',P,[[(t,z) for z in (0,2.7)] for t in X],True,flip=False); B.patch('rideau',P,[[(t,z) for z in (0,2.7)] for t in X],True,flip=True)
    B.tube('brass',[(hw-.13,y-1.45,2.82),(hw-.13,y+1.45,2.82)],.018,8,grp='p')
    cadreb(B,-1,1.75,1.83,2.35,1.6); cadreb(B,-1,4.05,2.2,1.05,.8); cadreb(B,-1,4.05,1.35,1.05,.72); cadreb(B,-1,6.0,1.83,1.95,1.6); cadreb(B,1,4.55,1.83,1.75,1.5); cadreb(B,1,6.15,1.83,1.0,1.3)
    B.quad('tapisb',[(-1.35,1.0,.006),(1.35,1.0,.006),(1.35,6.0,.006),(-1.35,6.0,.006)]); B.quad('tapis',[(-1.2,1.15,.012),(1.2,1.15,.012),(1.2,5.85,.012),(-1.2,5.85,.012)],np.array([(0,0),(1,0),(1,1),(0,1)]))
    B.prop('sofa_03',(-hw+.62,1.75,0),rot=pi/2,ratio=.8); B.block(-hw,-hw+1.05,.7,2.85); B.prop('side_table_01',(-hw+.42,3.35,0),ratio=1); lampe(B,-hw+.42,3.35,.56); B.block(-hw,-hw+.75,3.0,3.7)
    B.prop('ArmChair_01',(hw-.62,3.75,0),rot=-pi/2-.35); B.block(hw-1.1,hw,3.2,4.35); B.prop('vintage_grandfather_clock_01',(hw-.25,.45,0),rot=-pi/2,ratio=.35); B.block(hw-.55,hw,.1,.8); B.prop('potted_plant_04',(hw-.4,5.35,.62),scale=1.5) ; B.prop('side_table_01',(hw-.38,5.35,0),scale=1.1); B.block(hw-.7,hw,5.0,5.7)
    B.prop('Chandelier_03',(0,3.6,H-.95),ratio=.22,scale=.8); B.light('point',(0,3.6,2.05),150,(1,.80,.58),.22); B.light('spot',(-1.2,6.0,H-.2),120,(1,.84,.64),.05,target=(-hw,6.0,1.8),spot=70); B.light('spot',(1.2,5.2,H-.2),120,(1,.84,.64),.05,target=(hw,5.2,1.8),spot=80); B.light('spot',(-1.2,1.75,H-.2),120,(1,.84,.64),.05,target=(-hw,1.75,1.9),spot=70)
    B.anchor('guirlande',(-hw+.02,0,2.86),(1,0,0),w=L); B.anchor('guirlande',(hw-.02,0,2.98),(-1,0,0),w=L) if False else None
    S=Mod('S'); N=Mod('N'); D=4.6
    for m,y0,y1,yw,sg in ((S,-D,0,-D,1),(N,0,D,D,-1)):
        room(m,y0,y1); dw,dh=1.5,2.35; endwall(m,'papierp',yw,sg,hw,H,dw,dh,th=.4); doorframe(m,'boiserie',yw,sg,dw,dh,.13,.05,'parq',th=.4); portal(m,yw,sg,dw,dh,'back' if sg>0 else 'next',th=.3)
        for a_,b_ in ((-hw,-.92),(.92,hw)): m.box('boiserie',((a_+b_)/2,yw+sg*.01,.47),(b_-a_,.03,.94),faces='YyZ')
        m.light('point',(0,(y0+y1)/2,2.3),130,(1,.80,.58),.2)
    # cheminée (cap nord, mur ouest) et sapin
    x=-hw; y=2.1
    N.box('brique',(x+.18,y,2.3),(.36,1.9,1.7),faces='XyY'); 
    for e in (-1,1): N.box('manteau',(x+.24,y+e*.82,.58),(.48,.3,1.16),bev=.02)
    N.box('manteau',(x+.24,y,1.1),(.48,1.94,.26),bev=.02); N.box('manteau',(x+.3,y,1.3),(.64,2.2,.09),bev=.02); N.box('suie',(x+.02,y,.5),(.02,1.36,1.0),faces='X'); N.box('manteau',(x+.55,y,.03),(1.1,2.1,.06),bev=.015)
    for e in (-1,1): N.box('suie',(x+.22,y+e*.665,.5),(.42,.02,1.0),faces='yY')
    N.anchor('feu',(x+.28,y,.08),(1,0,0)); N.light('point',(x+.75,y,.55),120,(1,.50,.18),.18); N.block(x,x+.7,y-1.1,y+1.1); N.photo(x+.36,y,2.22,(1,0,0),1.6,1.2,'bois'); N.prop('mantel_clock_01',(x+.32,y+.85,1.345),rot=pi/2,ratio=.2); N.prop('brass_vase_02' if False else 'potted_plant_04',(x+.32,y-.85,1.345),scale=.9)
    N.prop('GreenChair_01',(x+1.75,y+1.15,0),rot=pi/2+.5+pi*0); N.block(x+1.35,x+2.15,y+.75,y+1.6)
    S.anchor('sapin',(hw-1.15,-1.5,0),(0,1,0)); S.block(hw-1.8,hw,-2.2,-.8); S.light('point',(hw-1.7,-1.4,1.3),22,(1,.72,.4),.3); S.anchor('lift',(-hw+.05,-D/2+.2,0),(1,0,0)); S.anchor('texte',(1.95,-D+.04,1.95),(0,1,0),w=1.9,h=1.5) 
    run('maison',dict(S=S,B=B,N=N),dict(col=(.0,.0,.0)),res=1024,spp=192,bay=L,info=dict(walk=[-2.9,2.9],capS=D,capN=D,occ=2.6),shots=[((0,-3.4,1.65),(-.4,20,1.5)),((1.5,3*7.2-1,1.6),(-2.5,3*7.2+3,1.2))],expo=1.4)

@world
def cinema():
    mat('velr',tex='velour_velvet',tint=(.62,.09,.13),tile=1.2,rough=.95); mat('moq',tex='deco',tint=(1,.95,.9),tile=2.4,rough=1); mat('noyer',tex='black_walnut_veneer_01',tint=(.32,.16,.10),tile=1.6,rough=.3); mat('plafn',col=(.02,.012,.02),rough=.9); mat('ledc',emit=(9,5.8,2.9),bk=1.3); mat('siege',tex='velour_velvet',tint=(.55,.06,.08),tile=.7,rough=.9)
    L=6.6; hw=5.5; H=6.8
    def drape(m,mt,x,y0,y1,z0,z1,s,amp=.07,p=.33):
        n=max(4,int(round((y1-y0)/p))*8); Y=np.linspace(y0,y1,n+1); f=lambda y: amp*abs(math.sin(pi*(y-y0)/p))**.7
        P=[[(x-s*f(y),y,z) for y in Y] for z in (z0,z1)]; m.patch(mt,P,[[(y*1.4,z) for y in Y] for z in (z0,z1)],True,flip=s<0)
    def hall(m,y0,y1):
        m.ext('moq',[(-hw,0),(hw,0)],y0,y1); m.ext('plafn',[(hw-1.4,H+.5),(-hw+1.4,H+.5)],y0,y1)
        for s in (-1,1):
            def E(mt,pr,**k): pr=[(s*x,z) for x,z in pr]; m.ext(mt,pr if s>0 else pr[::-1],y0,y1,**k)
            E('noyer',[(hw-.06,0),(hw-.06,.75),(hw,.78)]); E('gold',[(hw-.06,.73),(hw-.09,.75),(hw-.06,.78)]); drape(m,'velr',s*hw,y0,y1,.78,H-.9,s)
            E('goldpaint',[(hw,H-.9),(hw-.25,H-.85),(hw-.3,H-.7)]); E('noyer',[(hw-.3,H-.7),(hw-.7,H-.35),(hw-1.0,H-.25)]); E('goldpaint',[(hw-1.0,H-.25),(hw-1.05,H-.2),(hw-1.0,H-.12)]); m.box('ledc',(s*(hw-1.15),(y0+y1)/2,H-.02),(.06,y1-y0,.03),faces='xXzZ'); E('plafn',[(hw-1.0,H-.12),(hw-1.4,H+.5)])
    def fin(m,y,w=.42):
        for s in (-1,1):
            f='x' if s>0 else 'X'
            for k,(d,ww,h) in enumerate(((.18,w,H-1.0),(.3,w*.62,H-1.35),(.4,w*.28,H-1.7))): m.box('noyer' if k==0 else 'goldpaint',(s*(hw-d/2),y,h/2),(d,ww,h),faces=f+'yYZ')
            for e in (-1,1): m.box('ledc',(s*(hw-.1),y+e*(w/2+.02),2.9),(.05,.02,4.4),faces='xXyY'); m.light('area',(s*(hw-.2),y+e*(w/2+.12),2.9),26,(1,.74,.46),.05,4.2,target=(s*(hw-.25),y+e*2,2.9))
            m.lathe('gold',s*(hw-.62),y,[(.02,3.3),(.12,3.42),(.3,3.72),(.31,3.75),(.0,3.62)],24); m.light('spot',(s*(hw-.62),y,3.8),110,(1,.80,.55),.06,target=(s*(hw-.55),y,8),spot=95)
    def marquee(m,s,y,z,w,h,k=1):
        x=s*(hw-.16); m.box('goldpaint',(x,y,z),(.2,w+.5,h+.5),bev=.03); m.photo(x-s*.11,y,z,(-s,0,0),w,h,'ampoules'); m.light('area',(x-s*.3,y,z),44*k,(1,.86,.68),w*.8,h*.8,target=(0,y,z-.8))
    B=Mod('B'); hall(B,0,L); fin(B,0)
    for s in (-1,1): marquee(B,s,L/2,2.15,3.5,2.35); marquee(B,s,L/2,4.75,2.2,1.5,.5)
    B.lathe('gold',0,L/2,[(1.0,H+.42),(1.05,H+.3),(.9,H+.12),(.6,H+.02),(.0,H-.02)][::-1],48); B.lathe('ledc',0,L/2,[(1.06,H+.33),(1.12,H+.4)],48); B.light('point',(0,L/2,H-.4),90,(1,.82,.6),.5)
    B.prop('Ottoman_01',(0,L/2,0),scale=1.15) if False else B.lathe('siege',0,L/2,[(.0,.46),(.62,.46),(.7,.4),(.7,.14),(.62,.08)][::-1],40); B.lathe('gold',0,L/2,[(.6,0),(.6,.09)],32); B.block(-.7,.7,L/2-.7,L/2+.7)
    S=Mod('S'); N=Mod('N'); D=4.; DN=13.
    hall(S,-D,0); endwall(S,'noyer',-D,1,hw,H+.5,2.4,3.3); doorframe(S,'goldpaint',-D,1,2.4,3.3,.2,.14,'moq'); portal(S,-D,1,2.4,3.3,'back'); S.anchor('lift',(-hw+.12,-D/2,0),(1,0,0)); S.light('area',(0,-D+1.4,H-.3),70,(1,.85,.65),2,.6,target=(0,-D+1.4,0)); S.anchor('fronton',(0,-D+.1,4.75),(0,1,0),w=6.4,h=1.5)
    hall(N,0,DN); fin(N,0); fin(N,6.6); y=DN; f='y'
    N.box('noyer',(-1.75,y+.2,(H+.5)/2),(7.5,.4,H+.5),faces='y'); N.box('noyer',(4.95,y+.2,(H+.5)/2),(1.1,.4,H+.5),faces='xy'); N.box('noyer',(3.2,y+.2,1.5),(2.4,.4,3.1),faces='') ; x0,x1=2.75,4.35
    N.box('noyer',(2.4,y+.2,(H+.5)/2),(.7,.4,H+.5),faces='Xy'); N.box('noyer',((x0+x1)/2,y+.2,(2.9+H+.5)/2),(x1-x0,.4,H+.5-2.9),faces='zy'); portal(N,y,-1,x1-x0,2.9,'next',x=(x0+x1)/2)
    for xx in (x0-.08,x1+.08): N.box('goldpaint',(xx,y-.05,1.5),(.16,.1,3.0))
    N.box('goldpaint',((x0+x1)/2,y-.05,3.0),(x1-x0+.32,.1,.16))
    sx=-1.55; sw,sh,sz=7.2,4.05,3.35; N.anchor('grandecran',(sx,y-.35,sz),(0,-1,0),w=sw,h=sh); N.box('plafn',(sx,y-.3,sz),(sw+.2,.06,sh+.2)); N.box('noyer',(sx,y-.75,.45),(sw+.6,1.5,.9),faces='xXyZ'); N.box('gold',(sx,y-1.5,.9),(sw+.62,.04,.05)); N.block(sx-sw/2-.4,sx+sw/2+.4,y-1.6,y)
    for e in (-1,1):
        X=np.linspace(-.42,.42,25); c=sx+e*(sw/2+.28); P=[[(c+t,y-.5-.07*math.sin(i*1.6),z) for z in (.9,H-.2)] for i,t in enumerate(X)]; N.patch('velr',P,[[(t,z) for z in (0,5)] for t in X],True)
    X=np.linspace(-sw/2-.7,sw/2+.7,90); P=[[(sx+t,y-.62-.05*math.sin(i*1.3),z-(.16*abs(math.sin((t+20)*1.9)) if z<6 else 0)) for z in (H-.95,H-.1)] for i,t in enumerate(X)]; N.patch('velr',P,[[(t,z) for z in (0,1)] for t in X],True)
    N.light('area',(sx,y-.8,sz),180,(.75,.85,1),sw*.9,sh*.9,target=(sx,y-6,1))
    for r in range(4):
        for k in range(9):
            xx=sx-3.3+k*.74+(.0); yy=y-4.4-r*1.15
            N.bbox('siege',(xx,yy,.45),(.56,.5,.15),0,0,0,.05); N.bbox('siege',(xx,yy-.27,.78),(.56,.15,.72),0,-.12,0,.05); N.box('noyer',(xx+.33,yy-.05,.42),(.07,.5,.5),bev=.02)
        N.block(sx-3.7,sx+3.1,yy-.42,yy+.32)
    N.anchor('projo',(sx,-.2,H-.6),(0,1,0))
    run('cinema',dict(S=S,B=B,N=N),dict(col=(.0,.0,.0)),res=1024,cap_res=1024,spp=192,bay=L,info=dict(walk=[-4.9,4.9],capS=D,capN=DN,occ=2.6),shots=[((0,-2.8,1.7),(0,20,2.6)),((1,3*6.6+2.2,1.7),(-1,3*6.6+13,3))],expo=1.4)

if __name__=='__main__':
    for n in sys.argv[1].split(','):
        if len(sys.argv[1].split(','))>1: print('=====',n)
        W[n]()
