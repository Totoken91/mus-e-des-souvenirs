# Fabrique les dossiers de test : /tmp/petits (cas tordus) et /tmp/gros/Disque (environ 60 000 fichiers, liens physiques donc léger)
import os,shutil,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); src=sorted(glob.glob(R+'/out/demo/*.jpg'))
for d in ('/tmp/petits','/tmp/gros'): shutil.rmtree(d,ignore_errors=True)
pool=[]; os.makedirs('/tmp/gros/.src')
for i,s in enumerate(src): q=f'/tmp/gros/.src/{i}.jpg'; shutil.copy(s,q); pool.append(q)
def put(p,i=0,link=True): os.makedirs(os.path.dirname(p),exist_ok=True); (os.link if link else shutil.copy)(pool[i%len(pool)],p)
P='/tmp/petits/'
for i in range(7):
    for d in ('plat','mixte','mixte/sous','mixte/deux','unique/a/b','liens','verrou'): put(f'{P}{d}/p{i}.jpg',i,False)
put(P+'verrou/interdit/i.jpg',0,False)
for i in range(30): put(f'{P}ecran/Capture {i}.png',i,False)
os.symlink('/nexiste/pas.jpg',P+'liens/casse.jpg'); os.symlink('/nexiste/dossier',P+'liens/cassed')
n=0
for a in range(2003,2025):
    for m in range(1,13):
        for i in range(190): put(f'/tmp/gros/Disque/Photos/{a}/{m:02d} mois/IMG_{n:05d}.jpg',n); n+=1
for i in range(5000): put(f'/tmp/gros/Disque/À trier/DSC_{i:05d}.jpg',i); n+=1
for i in range(5000): put(f'/tmp/gros/Disque/DCIM/100CANON/IMG_{i:05d}.jpg',i); n+=1
print(n,'fichiers')
