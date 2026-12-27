# Bringt freigestellte PNGs auf eine einheitliche Leinwand (840x630). Farben und Bildinhalt bleiben unverändert.
# Aufruf im Ordner pferde/: python3 ../grafik/zuschneiden.py ../grafik/original
# Vorlagen: <rasse>-<farbe>.png (Höhe 606) und fohlen-<farbe>.png (Höhe 461, für alle Großpferde).
# Ponys stehen kleiner auf demselben Boden: shetland-<farbe> (500) und fohlen-shetland-<farbe> (390).
import sys, glob, os
from PIL import Image
for f in sorted(glob.glob(f'{sys.argv[1]}/*.png')):
    n=os.path.basename(f)[:-4]
    if n.startswith('fohlen-') and n.endswith('schecke'): continue  # vorerst nicht im Spiel
    h=461 if n.startswith('fohlen-') else 606
    if 'shetland' in n: h=390 if n.startswith('fohlen-') else 500
    y=618-h  # Hufe immer auf derselben Linie
    im=Image.open(f).convert('RGBA')
    im=im.crop(im.getchannel('A').point(lambda a:255 if a>24 else 0).getbbox())
    im=im.resize((round(im.width*h/im.height),h),Image.LANCZOS)
    c=Image.new('RGBA',(840,630),(0,0,0,0));c.alpha_composite(im,((840-im.width)//2,y))
    c.save(f'{n}.png',optimize=True)
    print(n,im.size)
