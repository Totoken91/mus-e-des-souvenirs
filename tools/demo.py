import os; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# vraies photos de démonstration : cadrages dans des panoramas CC0 (Poly Haven)
import cv2,numpy as np,os,math
os.makedirs('out/demo',exist_ok=True)
V={ # nom:[(yaw,pitch,fov,portrait)]
'mer':[('ivy_beach_dunes',200,-3,75),('witsand_beach',180,-2,70),('blouberg_sunrise_1',180,2,75),('cape_recife_beach',30,2,80),('simons_town_rocks',40,-8,75),('simons_town_rocks',330,-6,60),('small_harbor_01',330,-4,70),('ingwe_beach_sunny',170,2,75),('ingwe_beach_sunny',340,3,80),('venice_sunset',40,-2,70),('lakeside_sunrise',20,-3,80),('the_sky_is_on_fire',0,2,75)],
'ville':[('piazza_san_marco',90,8,75),('piazza_san_marco',330,4,65),('st_peters_square_night',45,4,60),('st_peters_square_night',330,3,55),('quattro_canti',330,10,80),('quattro_canti',90,12,75),('shanghai_bund',40,8,80),('shanghai_bund',210,8,70),('teatro_massimo',30,4,65),('teatro_massimo',120,6,60),('golden_bay',20,3,60),('spree_bank',290,2,65),('little_paris_eiffel_tower',190,8,80),('stadium_01',90,-2,70)],
'montagne':[('snow_field',30,1,70),('passendorf_snow',35,-2,70),('winter_lake_01',20,2,75),('fouriesburg_mountain_cloudy',90,-6,75),('champagne_castle_1',330,-3,70),('table_mountain_1',100,-6,75),('table_mountain_1',0,-4,80),('harties',330,-8,75),('harties',60,-4,65),('rosendal_park_sunset',300,2,60)],
'famille':[('christmas_photo_studio_01',45,-6,62),('christmas_photo_studio_01',340,-6,58),('christmas_photo_studio_04',330,-4,55),('christmas_photo_studio_04',30,-4,50),('fireplace',40,-8,70),('warm_restaurant_night',330,-4,65),('warm_restaurant_night',60,-6,65),('autumn_park',300,2,55),('sunflowers',290,2,75),('sunflowers',30,4,75),('sunny_rose_garden',320,0,70),('forest_grove',60,6,70),('dikhololo_sunset',330,3,60),('beach_parking',60,0,60)]}
n=0;tot=0;idx=[]
for th,L in V.items():
    for j,(h,yaw,pit,fov) in enumerate(L):
        p=f'assets/hdr/{h}.hdr'; im=np.clip(cv2.imread(p,-1),0,400)
        por=(j%4==2); W,H=(660,880) if por else (960,720)
        f=.5*max(W,H)/math.tan(math.radians(fov)/2); x,y=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H)-H/2+.5); d=np.stack([x,-y,np.full_like(x,f)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True)
        a=math.radians(pit); dy=d[...,1]*math.cos(a)+d[...,2]*math.sin(a); dz=-d[...,1]*math.sin(a)+d[...,2]*math.cos(a); dx=d[...,0]; lon=np.arctan2(dx,dz)+math.radians(yaw)
        u=((lon/(2*math.pi)+.5)%1)*im.shape[1]; v=(.5-np.arcsin(np.clip(dy,-1,1))/math.pi)*im.shape[0]
        o=cv2.remap(im,u.astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP); o=np.maximum(o,0)
        l=o@np.array([.11,.59,.3]); o=o*(.30/np.exp(np.log(l+1e-4).mean())); o=o*(1+o/16)/(1+o); o=np.clip(o*1.12,0,1)**(1/2.2)
        g=o@np.array([.11,.59,.3]); o=g[...,None]+(o-g[...,None])*1.22; o=np.clip(o,0,1); o=o*o*(3-2*o)*.45+o*.55
        rs=np.random.RandomState(n); o+=rs.normal(0,.012,o.shape[:2])[...,None]; o*=np.array([.97,1.0,1.04])
        c=f'out/demo/{th}{j}.jpg'; cv2.imwrite(c,(np.clip(o,0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,76]); tot+=os.path.getsize(c); idx.append(c); n+=1
print(n,tot//1024,'Ko')
t=[cv2.resize(cv2.imread(c),(200,150)) for c in idx]
while len(t)%8: t.append(t[0]*0)
cv2.imwrite('out/demo_sheet.jpg',np.vstack([np.hstack(t[i:i+8]) for i in range(0,len(t),8)]))
