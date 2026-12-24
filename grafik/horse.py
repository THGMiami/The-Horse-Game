import sys
from playwright.sync_api import sync_playwright

# Seitenansicht, Blick nach links, 1200x900. Alle Ebenen teilen dieselbe Leinwand.
BODY='''M 300 152
C 345 158 392 192 432 240 C 468 283 500 315 540 326
C 578 343 625 356 672 348 C 715 338 748 316 792 320
C 842 325 885 358 898 408 C 910 455 900 500 872 535
C 835 570 790 560 748 548 C 700 566 640 582 580 580
C 530 580 490 572 462 560 C 420 566 380 545 362 505
C 345 470 345 440 352 418 C 358 370 345 310 318 268
C 305 250 290 248 272 258 C 245 275 222 300 205 318
C 192 332 168 334 156 320 C 144 305 148 288 160 272
C 185 240 215 212 232 188 C 245 168 270 150 300 152 Z'''
FORE='''M 380 455 C 385 510 405 545 412 590 C 418 625 415 638 412 652
C 406 668 412 678 418 688 C 422 715 420 740 416 752 C 408 768 412 778 414 784 L 396 808
L 434 812 C 436 798 444 790 448 782 C 456 772 452 758 446 750
C 444 725 446 700 448 686 C 456 672 456 662 452 650 C 456 615 468 575 488 540 C 505 505 500 460 470 440 Z'''
HIND='''M 752 420 C 722 470 728 520 760 560 C 790 595 815 615 826 648
C 830 668 838 680 842 690 C 842 718 838 740 836 752 C 828 768 832 778 832 784 L 814 808
L 854 812 C 856 798 866 792 870 782 C 878 772 874 760 868 750
C 870 725 874 700 876 688 C 890 668 894 650 888 636 C 876 610 880 580 892 535
C 915 480 905 390 850 355 Z'''
HOOF_F='M 396 806 L 436 810 L 444 838 L 380 838 Z'
HOOF_H='M 814 806 L 856 810 L 866 838 L 798 838 Z'
FAR_F='translate(62,-12) rotate(-4 445 500)'
FAR_H='translate(-72,-12) rotate(3 820 470)'
TAIL='''M 868 352 C 925 362 955 420 962 500 C 968 580 985 650 1010 710
C 975 722 950 700 940 672 C 942 700 935 720 920 730 C 885 660 882 590 884 520 C 884 455 872 400 850 370 Z'''
MANE='''M 297 150 C 352 146 408 188 450 240 C 486 283 516 312 556 328
C 532 340 508 342 490 334 C 486 352 470 362 452 362 C 456 346 450 336 440 332 C 432 352 418 360 402 362
C 414 340 412 322 402 310 C 396 322 386 328 374 328 C 388 300 384 270 368 244 C 350 214 328 188 298 170 Z'''
STRANDS='M 318 162 C 370 182 405 240 408 300 M 340 160 C 400 200 432 270 440 330 M 372 176 C 430 230 455 290 492 330 M 878 372 C 925 430 915 540 945 640 M 872 385 C 892 460 888 580 920 680'
FORELOCK='M 292 152 C 265 155 240 175 232 215 C 250 205 258 196 266 192 C 262 205 262 215 266 222 C 280 195 300 180 306 165 Z'
EAR='M 283 160 C 278 130 282 108 296 92 C 312 112 316 138 310 164 Z'
EAR_FAR='M 303 160 C 308 132 320 114 338 103 C 342 128 335 152 322 172 Z'

COATS={ # Fell, ferne Beine, Schatten, Beine unten, Mähne/Schweif, Maul
 'fuchs':  ('#a4572a','#7a3f1f','#4a1f0c',None,'#8a4220','#5a3224'),
 'brauner':('#7a4528','#4a2a19','#2a1207','#1d1715','#1b1615','#2e221d'),
 'rappe':  ('#2b2725','#1b1817','#000000',None,'#131110','#1a1716'),
}

def svg(coat):
    fell,far,dark,points,hair,maul=COATS[coat]
    leg=lambda d,hoof,tf,c: f'<g transform="{tf}"><path d="{d}" fill="{c}"/><path d="{hoof}" fill="#25201d"/></g>'
    pts=lambda i: f'<rect x="300" y="600" width="650" height="220" fill="url(#pt)" clip-path="url(#{i})"/>' if points else ''
    far_layer=''.join(f'<g transform="{tf}"><clipPath id="c{n}"><path d="{d}"/></clipPath><path d="{d}" fill="{far}"/>{pts("c"+n)}<path d="{h}" fill="#1c1816"/></g>' for n,d,h,tf in (('ff',FORE,HOOF_F,FAR_F),('fh',HIND,HOOF_H,FAR_H)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 900" width="1200" height="900">
<defs>
 <linearGradient id="pt" gradientUnits="userSpaceOnUse" x1="0" y1="605" x2="0" y2="690"><stop offset="0" stop-color="{points or fell}" stop-opacity="0"/><stop offset="1" stop-color="{points or fell}"/></linearGradient>
 <clipPath id="all"><path d="{BODY}"/><path d="{FORE}"/><path d="{HIND}"/></clipPath>
 <filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
 <filter id="s" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>
</defs>
<g id="bodenschatten"><ellipse cx="620" cy="840" rx="330" ry="13" fill="#000" opacity=".13" filter="url(#s)"/></g>
<g id="ferne-beine">{far_layer}<path d="{EAR_FAR}" fill="{far}"/></g>
<g id="schweif"><path d="{TAIL}" fill="{hair}"/></g>
<g id="fell"><path d="{BODY}" fill="{fell}"/><path d="{FORE}" fill="{fell}"/><path d="{HIND}" fill="{fell}"/><path d="{EAR}" fill="{fell}"/></g>
<g id="beine-dunkel">{pts("all")}</g>
<g id="hufe" fill="#2a2320"><path d="{HOOF_F}"/><path d="{HOOF_H}"/></g>
<g id="abzeichen"></g>
<g id="schatten" clip-path="url(#all)">
 <g filter="url(#b)" fill="{dark}" opacity=".38">
  <path d="M 340 500 C 450 590 640 610 760 545 L 770 600 L 340 600 Z"/>
  <path d="M 362 260 C 385 340 380 400 350 440 L 330 420 L 330 260 Z"/>
  <path d="M 752 430 C 715 490 735 545 790 580 C 760 520 760 480 780 440 Z"/>
  <path d="M 880 380 C 920 450 900 540 855 580 L 930 580 L 930 380 Z"/>
 </g>
 <g filter="url(#b)" fill="#ffe2c4" opacity=".16">
  <ellipse cx="815" cy="395" rx="62" ry="40"/><ellipse cx="465" cy="420" rx="40" ry="70" transform="rotate(20 465 420)"/>
  <ellipse cx="620" cy="420" rx="110" ry="42"/><path d="M 320 190 C 380 220 440 300 500 340 L 470 350 C 420 310 370 240 315 215 Z"/>
 </g>
 <g fill="none" stroke="{dark}" stroke-width="5" stroke-linecap="round" opacity=".35" filter="url(#s)">
  <path d="M 505 350 C 480 420 440 480 385 505"/><path d="M 480 460 C 490 500 478 540 462 565"/>
  <path d="M 768 440 C 748 500 790 555 850 575"/><path d="M 268 190 C 280 225 270 250 245 268"/>
  <path d="M 862 615 C 866 640 878 650 884 645"/>
 </g>
</g>
<g id="kopf">
 <clipPath id="body"><path d="{BODY}"/></clipPath><g clip-path="url(#body)">
 <path d="M 205 318 C 192 332 168 334 156 320 C 144 305 148 288 160 272 C 170 258 180 248 190 240 C 200 265 212 292 222 302 Z" fill="{maul}" opacity=".7" filter="url(#s)"/></g>
 <ellipse cx="170" cy="297" rx="6" ry="10" transform="rotate(38 170 297)" fill="#0d0a09"/>
 <path d="M 157 318 Q 180 318 197 307" fill="none" stroke="#0d0a09" stroke-width="2.5" opacity=".6"/>
 <path d="M 244 205 Q 258 194 272 204 Q 260 216 244 205 Z" fill="#140e0b"/><circle cx="255" cy="203" r="2.5" fill="#fff"/>
 <path d="M 241 199 Q 258 186 276 200" fill="none" stroke="{dark}" stroke-width="3" opacity=".7"/>
 <path d="M 290 150 C 288 130 290 115 297 104 C 305 118 307 134 304 150 Z" fill="#1a100c" opacity=".55"/>
</g>
<g id="maehne"><path d="{MANE}" fill="{hair}"/><path d="{FORELOCK}" fill="{hair}"/></g>
<g id="haar-glanz" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".10"><path d="{STRANDS}"/></g>
<g id="ausruestung"></g>
</svg>'''

with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900})
    for c in COATS:
        s=svg(c);open(f'hannoveraner-{c}.svg','w').write(s)
        pg.set_content(f'<style>body{{margin:0}}</style>{s}')
        pg.screenshot(path=f'hannoveraner-{c}.png',omit_background=True)
    b.close()
