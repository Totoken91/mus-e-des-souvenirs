import os; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sys,glob
from PIL import Image
fs=sys.argv[2:]; w,h=int(sys.argv[1].split('x')[0]),int(sys.argv[1].split('x')[1]); c=2 if len(fs)>1 else 1
o=Image.new('RGB',(w*c,h*((len(fs)+c-1)//c)))
for i,f in enumerate(fs): o.paste(Image.open(f).convert('RGB').resize((w,h)),((i%c)*w,(i//c)*h))
o.save('out/sheet.jpg',quality=88)
