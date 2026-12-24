import sys
from playwright.sync_api import sync_playwright

# Seitenansicht, Blick nach links, 1200x900. Alle Ebenen teilen dieselbe Leinwand.
BODY='''M 300 152
C 345 158 392 192 432 240 C 468 283 500 315 540 326
C 578 343 625 356 672 348 C 715 338 748 316 792 320
C 842 325 885 358 898 408 C 910 455 900 500 872 535
C 835 570 790 552 748 532 C 700 548 650 584 576 584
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
 <filter id="b1" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="1"/></filter><filter id="b3" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3"/></filter><filter id="b5" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="5"/></filter><filter id="b8" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="8"/></filter><filter id="b14" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="14"/></filter>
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
  <path d="M 340 505 C 420 545 480 535 560 556 C 640 565 700 535 750 520 L 780 620 L 340 620 Z" fill="{dark}" opacity="0.55" filter="url(#b14)"/>
  <path d="M 885 370 C 915 440 905 510 860 570 L 940 580 L 940 370 Z" fill="{dark}" opacity="0.5" filter="url(#b14)"/>
  <path d="M 300 255 C 355 300 380 380 372 450 L 335 440 C 345 370 325 300 285 260 Z" fill="{dark}" opacity="0.45" filter="url(#b8)"/>
  <path d="M 290 225 C 345 270 385 345 400 430" fill="none" stroke="{dark}" stroke-width="12" stroke-linecap="round" opacity="0.32" filter="url(#b8)"/>
  <path d="M 330 200 C 400 230 455 300 500 345 C 470 370 440 370 420 340 C 400 290 370 245 320 220 Z" fill="#ffd9b0" opacity="0.22" filter="url(#b14)"/>
  <path d="M 318 262 C 352 305 372 365 372 415" fill="none" stroke="#ffd9b0" stroke-width="10" stroke-linecap="round" opacity="0.2" filter="url(#b5)"/>
  <path d="M 522 336 C 500 385 455 455 392 488" fill="none" stroke="{dark}" stroke-width="14" stroke-linecap="round" opacity="0.38" filter="url(#b8)"/>
  <path d="M 512 355 C 530 395 510 450 450 492 C 425 500 405 488 420 470 C 460 430 485 385 512 355 Z" fill="#ffd9b0" opacity="0.22" filter="url(#b14)"/>
  <path d="M 535 350 C 560 410 545 470 505 510" fill="none" stroke="{dark}" stroke-width="13" stroke-linecap="round" opacity="0.22" filter="url(#b8)"/>
  <path d="M 512 340 C 540 332 560 338 575 345" fill="none" stroke="#ffd9b0" stroke-width="9" stroke-linecap="round" opacity="0.25" filter="url(#b5)"/>
  <path d="M 362 440 C 385 425 405 440 400 470 C 390 495 365 490 358 472 Z" fill="#ffd9b0" opacity="0.19" filter="url(#b14)"/>
  <path d="M 392 492 C 380 515 385 540 398 560" fill="none" stroke="{dark}" stroke-width="11" stroke-linecap="round" opacity="0.26" filter="url(#b5)"/>
  <path d="M 440 490 C 470 470 505 480 500 515 C 485 540 455 545 442 530 Z" fill="#ffd9b0" opacity="0.17" filter="url(#b14)"/>
  <path d="M 505 505 C 488 535 465 548 430 545" fill="none" stroke="{dark}" stroke-width="12" stroke-linecap="round" opacity="0.38" filter="url(#b8)"/>
  <path d="M 420 548 C 440 550 440 590 428 625 C 415 615 408 570 420 548 Z" fill="#ffd9b0" opacity="0.24" filter="url(#b5)"/>
  <path d="M 455 552 C 448 585 440 610 438 640" fill="none" stroke="{dark}" stroke-width="10" stroke-linecap="round" opacity="0.30" filter="url(#b5)"/>
  <path d="M 540 420 C 600 390 690 400 710 450 C 700 505 620 530 565 505 C 530 480 525 445 540 420 Z" fill="#ffd9b0" opacity="0.17" filter="url(#b14)"/>
  <path d="M 520 520 C 540 545 560 558 590 566" fill="none" stroke="{dark}" stroke-width="10" stroke-linecap="round" opacity="0.22" filter="url(#b5)"/>
  <path d="M 712 395 C 745 420 750 480 728 540 C 705 500 700 440 712 395 Z" fill="{dark}" opacity="0.42" filter="url(#b8)"/>
  <path d="M 700 430 C 670 470 640 500 600 520" fill="none" stroke="#ffd9b0" stroke-width="10" stroke-linecap="round" opacity="0.12" filter="url(#b5)"/>
  <path d="M 690 362 C 710 378 715 395 712 410" fill="none" stroke="{dark}" stroke-width="10" stroke-linecap="round" opacity="0.19" filter="url(#b5)"/>
  <path d="M 580 362 C 640 374 690 355 740 340" fill="none" stroke="#ffd9b0" stroke-width="12" stroke-linecap="round" opacity="0.2" filter="url(#b8)"/>
  <path d="M 752 345 C 800 320 860 345 875 390 C 845 420 790 420 765 400 C 745 385 740 362 752 345 Z" fill="#ffd9b0" opacity="0.22" filter="url(#b14)"/>
  <path d="M 738 352 C 750 395 735 445 745 490 C 755 525 780 550 810 560" fill="none" stroke="{dark}" stroke-width="14" stroke-linecap="round" opacity="0.34" filter="url(#b8)"/>
  <path d="M 775 440 C 815 420 855 450 850 505 C 835 545 800 545 782 520 C 762 495 760 465 775 440 Z" fill="#ffd9b0" opacity="0.18" filter="url(#b14)"/>
  <path d="M 878 392 C 862 450 870 505 850 555 C 838 585 845 610 858 628" fill="none" stroke="{dark}" stroke-width="12" stroke-linecap="round" opacity="0.36" filter="url(#b8)"/>
  <path d="M 896 430 C 898 475 885 520 868 545" fill="none" stroke="#ffd9b0" stroke-width="9" stroke-linecap="round" opacity="0.2" filter="url(#b5)"/>
  <path d="M 748 520 C 780 560 820 580 850 570" fill="none" stroke="{dark}" stroke-width="12" stroke-linecap="round" opacity="0.30" filter="url(#b8)"/>
  <path d="M 800 580 C 835 585 860 605 855 635 C 835 645 815 610 800 580 Z" fill="#ffd9b0" opacity="0.2" filter="url(#b5)"/>
  <path d="M 870 600 C 866 625 872 640 884 650" fill="none" stroke="{dark}" stroke-width="8" stroke-linecap="round" opacity="0.38" filter="url(#b5)"/>
  <path d="M 440 662 C 436 700 438 725 437 750" fill="none" stroke="{dark}" stroke-width="3" stroke-linecap="round" opacity="0.6" filter="url(#b1)"/>
  <path d="M 440 662 C 436 700 438 725 437 750" fill="none" stroke="#ffd9b0" stroke-width="2" stroke-linecap="round" opacity="0.12" filter="url(#b1)"/>
  <path d="M 866 682 C 858 710 854 735 854 756" fill="none" stroke="{dark}" stroke-width="3" stroke-linecap="round" opacity="0.6" filter="url(#b1)"/>
  <path d="M 866 682 C 858 710 854 735 854 756" fill="none" stroke="#ffd9b0" stroke-width="2" stroke-linecap="round" opacity="0.12" filter="url(#b1)"/>
</g>
<g id="kopf">
 <path d="M 278 190 C 292 225 282 255 250 262 C 232 262 226 245 232 232" fill="none" stroke="{dark}" stroke-width="6" opacity=".4" filter="url(#b3)"/>
 <path d="M 248 214 C 228 240 200 262 180 285" fill="none" stroke="#ffd9b0" stroke-width="7" opacity=".22" filter="url(#b3)"/>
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
