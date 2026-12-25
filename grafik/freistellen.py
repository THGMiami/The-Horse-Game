# Stellt die vier Vorlagen (heller Hintergrund, gleiche Pose) frei und bringt sie auf 800x600.
import cv2, numpy as np, sys
from scipy.ndimage import binary_fill_holes
from PIL import Image
src=dict(zip(['schimmel','fuchs','brauner','rappe'],sys.argv[1:5]))
imgs={k:cv2.imread(v) for k,v in src.items()}
H,W=578,1024
imgs={k:v[:H,:W] for k,v in imgs.items()}
def biggest(m):
    n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8))
    return l==1+np.argmax(st[1:,4])
def farbmaske(im):
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    return binary_fill_holes(biggest((hsv[:,:,1]>60)|(hsv[:,:,2]<120)))
base=farbmaske(imgs['fuchs']).astype(np.uint8)
k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
# Lücke zwischen den Vorderbeinen: weißer Hintergrund, den das Lochfüllen geschlossen hat
luecke=(imgs['fuchs'].min(axis=2)>215)&(np.arange(H)[:,None]>330)&(base>0)
luecke=cv2.dilate(luecke.astype(np.uint8),k(3))>0
out={}
for name,im in imgs.items():
    if name=='schimmel':
        m=np.full((H,W),cv2.GC_BGD,np.uint8)
        m[cv2.dilate(base,k(11))>0]=cv2.GC_PR_BGD
        m[base>0]=cv2.GC_PR_FGD
        m[cv2.erode(base,k(9))>0]=cv2.GC_FGD
        cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
        a=binary_fill_holes(biggest((m==cv2.GC_FGD)|(m==cv2.GC_PR_FGD)))
    else:
        a=farbmaske(im)
    a=a&~luecke
    if name!="schimmel": a=a&~((im.min(axis=2)>(75 if name=="rappe" else 150))&(cv2.dilate(luecke.astype(np.uint8),k(21 if name=="rappe" else 11))>0))
    a=cv2.GaussianBlur(cv2.erode(a.astype(np.uint8)*255,k(3)),(3,3),0)
    out[name]=(im,a)
ys,xs=np.where(np.maximum.reduce([a for _,a in out.values()])>20)
x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
s=min(760/(x1-x0),560/(y1-y0))
for name,(im,a) in out.items():
    rgba=Image.fromarray(np.dstack([cv2.cvtColor(im,cv2.COLOR_BGR2RGB),a])[y0:y1+1,x0:x1+1])
    rgba=rgba.resize((round(rgba.width*s),round(rgba.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',(800,600),(0,0,0,0))
    sh=np.zeros((600,800),np.uint8);bottom=(600-rgba.height)//2+rgba.height
    cv2.ellipse(sh,(400,bottom-12),(int(rgba.width*.42),11),0,0,360,45,-1)
    z=Image.new('RGBA',(800,600),(0,0,0,0));z.putalpha(Image.fromarray(cv2.GaussianBlur(sh,(31,31),0)))
    c.alpha_composite(z);c.alpha_composite(rgba,((800-rgba.width)//2,(600-rgba.height)//2))
    c.save(f'hannoveraner-{name}.png',optimize=True)
w=Image.new('RGB',(1600,1200),(246,244,239))
for i,n in enumerate(src):
    im=Image.open(f'hannoveraner-{n}.png');w.paste(im,(i%2*800,i//2*600),im)
w.save('uebersicht.png')
d=Image.new('RGB',(1600,1200),(40,70,55))
for i,n in enumerate(src):
    im=Image.open(f'hannoveraner-{n}.png');d.paste(im,(i%2*800,i//2*600),im)
d.save('dunkel.png')
