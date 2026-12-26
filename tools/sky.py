import os; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cv2,numpy as np
rs=np.random.RandomState(1)
for n,mx in(('belfast_sunset_puresky',14),('kloofendal_43d_clear_puresky',10)):
    i=cv2.imread(f'assets/hdr/{n}.hdr',-1); i=cv2.resize(i,(3072,1536),interpolation=cv2.INTER_AREA); s_=.35/max(np.percentile(i[:768],50),1e-3); e=np.sqrt(np.clip(i*s_/mx,0,1)); e[900:]=cv2.GaussianBlur(e,(0,0),12)[900:]; cv2.imwrite(f'out/x/sky_{n.split("_")[0]}.webp',(e*255+rs.uniform(-.5,.5,e.shape)).round().clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,97])
