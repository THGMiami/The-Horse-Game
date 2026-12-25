# Bringt freigestellte PNGs auf eine einheitliche Leinwand (840x630). Die Ränder der Vorlage bleiben unverändert.
# Aufruf im Ordner pferde/: python3 ../grafik/zuschneiden.py ../grafik/original
import sys
from PIL import Image
for n in ['schimmel','fuchs','brauner','rappe']:
    im=Image.open(f'{sys.argv[1]}/{n}.png').convert('RGBA')
    im=im.crop(im.getchannel('A').point(lambda a:255 if a>24 else 0).getbbox())
    im=im.resize((round(im.width*606/im.height),606),Image.LANCZOS)
    c=Image.new('RGBA',(840,630),(0,0,0,0));c.alpha_composite(im,((840-im.width)//2,12))
    c.save(f'hannoveraner-{n}.png',optimize=True)
    print(n,im.size)
