import sys
from playwright.sync_api import sync_playwright

# Seitenansicht, Blick nach links, 1200x900. Alle Ebenen teilen dieselbe Leinwand.
BODY='''M 322 92 C 372 98 412 150 442 210 C 466 258 486 290 512 300 C 545 316 578 332 625 328
C 672 322 702 294 750 292 C 802 292 842 318 858 355 C 878 398 872 442 848 472 C 818 502 758 500 718 478
C 658 488 600 524 512 528 C 458 532 422 512 395 480 C 366 458 350 434 362 402 C 380 356 382 300 368 248
C 360 214 348 190 332 188 C 320 200 310 220 292 226 C 272 242 256 264 242 280 C 228 296 204 300 194 286
C 184 272 191 256 204 240 C 226 206 254 170 274 134 C 288 108 300 94 322 92 Z'''
FORE='''M 398 410 C 396 478 418 520 428 565 C 435 610 434 638 431 652 C 422 662 423 680 434 691
C 439 720 439 748 437 771 C 427 781 429 794 434 801 L 419 826 L 451 829 C 455 815 462 808 466 801
C 473 790 469 778 460 772 C 457 745 457 715 458 690 C 467 679 466 662 460 652 C 463 612 478 565 498 528
C 525 490 525 430 470 390 Z'''
HIND='''M 760 370 C 712 418 704 472 728 508 C 755 545 790 590 807 646 C 809 665 815 681 820 693
C 823 720 822 750 820 774 C 811 784 812 795 817 802 L 801 826 L 835 829 C 839 815 846 808 850 801
C 857 790 853 779 844 773 C 842 748 843 716 846 693 C 860 678 873 655 866 638 C 856 610 854 572 866 532
C 882 475 892 410 852 350 Z'''
HOOF_F='M 420 822 L 452 825 L 463 850 L 399 850 Z'
HOOF_H='M 802 822 L 836 825 L 847 850 L 781 850 Z'
FAR_F='translate(58,-9)'
FAR_H='translate(-74,-9)'
TAIL='''M 832 318 C 902 325 934 395 938 478 C 942 562 955 645 992 712 C 968 718 950 703 940 684
C 940 715 928 742 906 757 C 892 692 864 620 864 540 C 866 470 858 400 828 356 Z'''
MANE='''M 316 92 C 376 86 426 138 456 204 C 478 250 506 284 548 306 C 526 314 506 310 492 300 C 496 320 482 334 464 340 C 466 322 458 310 448 306 C 446 326 430 340 410 340 C 424 318 420 296 410 282 C 402 296 392 302 380 300 C 396 270 394 242 384 214 C 368 172 344 136 316 110 Z'''
STRANDS='M 340 102 C 396 132 432 210 444 292 M 362 112 C 420 165 458 260 490 312 M 352 135 C 386 180 406 240 402 290 M 860 350 C 915 420 900 540 935 660 M 850 355 C 885 450 878 590 908 710'
FORELOCK='M 318 94 C 290 94 264 120 253 164 C 270 152 280 140 290 136 C 284 150 285 164 290 172 C 300 142 318 122 332 104 Z'
EAR='M 304 106 C 295 76 299 52 312 32 C 330 54 337 82 330 108 Z'
EAR_FAR='M 324 102 C 328 74 343 54 363 45 C 367 72 358 98 342 116 Z'

COATS={ # Fell, ferne Beine, Schatten, Beine unten, Mähne/Schweif, Maul
 'fuchs':  ('#a4572a','#7a3f1f','#4a1f0c',None,'#8a4220','#5a3224'),
 'brauner':('#7a4528','#4a2a19','#2a1207','#1d1715','#1b1615','#2e221d'),
 'rappe':  ('#2b2725','#1b1817','#000000',None,'#131110','#1a1716'),
}

def svg(coat):
    fell,far,dark,points,hair,maul=COATS[coat]
    leg=lambda d,hoof,tf,c: f'<g transform="{tf}"><path d="{d}" fill="{c}"/><path d="{hoof}" fill="#25201d"/></g>'
    pts=lambda i: f'<rect x="300" y="585" width="650" height="270" fill="url(#pt)" clip-path="url(#{i})"/>' if points else ''
    far_layer=''.join(f'<g transform="{tf}"><clipPath id="c{n}"><path d="{d}"/></clipPath><path d="{d}" fill="{far}"/>{pts("c"+n)}<path d="{h}" fill="#1c1816"/></g>' for n,d,h,tf in (('ff',FORE,HOOF_F,FAR_F),('fh',HIND,HOOF_H,FAR_H)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 900" width="1200" height="900">
<defs>
 <linearGradient id="pt" gradientUnits="userSpaceOnUse" x1="0" y1="590" x2="0" y2="680"><stop offset="0" stop-color="{points or fell}" stop-opacity="0"/><stop offset="1" stop-color="{points or fell}"/></linearGradient>
 <clipPath id="all"><path d="{BODY}"/><path d="{FORE}"/><path d="{HIND}"/></clipPath>
 <filter id="b1" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="1"/></filter><filter id="b3" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3"/></filter><filter id="b5" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="5"/></filter><filter id="b8" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="8"/></filter><filter id="b14" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="14"/></filter>
 <filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
 <filter id="s" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>
</defs>
<g id="pferd" transform="translate(1200,0) scale(-1,1)">
<g id="bodenschatten"><ellipse cx="630" cy="850" rx="290" ry="13" fill="#000" opacity=".13" filter="url(#s)"/></g>
<g id="ferne-beine">{far_layer}<path d="{EAR_FAR}" fill="{far}"/></g>
<g id="schweif"><path d="{TAIL}" fill="{hair}"/></g>
<g id="fell"><path d="{BODY}" fill="{fell}"/><path d="{FORE}" fill="{fell}"/><path d="{HIND}" fill="{fell}"/><path d="{EAR}" fill="{fell}"/></g>
<g id="beine-dunkel">{pts("all")}</g>
<g id="hufe" fill="#2a2320"><path d="{HOOF_F}"/><path d="{HOOF_H}"/></g>
<g id="abzeichen"></g>
<g id="schatten" clip-path="url(#all)">
<path d="M 340 455 C 420 510 500 505 580 500 C 660 485 700 450 730 460 L 760 570 L 340 570 Z" fill="{dark}" opacity="0.6" filter="url(#b14)"/>
<path d="M 862 340 C 900 420 880 470 830 500 L 920 520 L 920 340 Z" fill="{dark}" opacity="0.55" filter="url(#b14)"/>
<path d="M 342 185 C 385 260 395 330 365 415 L 330 380 L 330 200 Z" fill="{dark}" opacity="0.55" filter="url(#b8)"/>
<path d="M 320 172 C 362 235 392 320 412 405" fill="none" stroke="{dark}" stroke-width="15" stroke-linecap="round" opacity="0.45" filter="url(#b5)"/>
<path d="M 352 140 C 408 172 462 258 500 305 C 470 325 452 310 430 280 C 408 222 382 180 345 158 Z" fill="#ffd6a8" opacity="0.14" filter="url(#b8)"/>
<path d="M 340 205 C 368 260 378 325 372 380" fill="none" stroke="#ffd6a8" stroke-width="9" stroke-linecap="round" opacity="0.21" filter="url(#b5)"/>
<path d="M 508 310 C 488 362 452 412 388 438" fill="none" stroke="{dark}" stroke-width="17" stroke-linecap="round" opacity="0.55" filter="url(#b5)"/>
<path d="M 505 322 C 532 362 510 430 448 462 C 425 470 408 452 425 438 C 465 405 482 360 505 322 Z" fill="#ffd6a8" opacity="0.24" filter="url(#b5)"/>
<path d="M 525 322 C 560 385 545 450 498 498" fill="none" stroke="{dark}" stroke-width="17" stroke-linecap="round" opacity="0.38" filter="url(#b8)"/>
<path d="M 436 468 C 466 440 505 452 498 492 C 486 520 454 522 440 505 Z" fill="#ffd6a8" opacity="0.21" filter="url(#b5)"/>
<path d="M 500 488 C 482 515 455 525 420 515" fill="none" stroke="{dark}" stroke-width="12" stroke-linecap="round" opacity="0.55" filter="url(#b5)"/>
<path d="M 368 408 C 390 390 412 402 408 430 C 398 455 372 450 364 434 Z" fill="#ffd6a8" opacity="0.21" filter="url(#b5)"/>
<path d="M 398 448 C 388 470 392 495 408 515" fill="none" stroke="{dark}" stroke-width="9" stroke-linecap="round" opacity="0.4" filter="url(#b3)"/>
<path d="M 545 390 C 600 355 690 360 708 405 C 700 465 620 490 565 470 C 530 450 528 415 545 390 Z" fill="#ffd6a8" opacity="0.14" filter="url(#b14)"/>
<path d="M 585 472 C 625 455 665 425 690 390" fill="none" stroke="#ffd6a8" stroke-width="9" stroke-linecap="round" opacity="0.10" filter="url(#b8)"/>
<path d="M 520 485 C 545 510 570 515 600 510" fill="none" stroke="{dark}" stroke-width="10" stroke-linecap="round" opacity="0.35" filter="url(#b5)"/>
<path d="M 706 362 C 742 388 752 440 726 492 C 700 455 692 405 706 362 Z" fill="{dark}" opacity="0.5" filter="url(#b8)"/>
<path d="M 570 340 C 630 350 690 322 742 310" fill="none" stroke="#ffd6a8" stroke-width="12" stroke-linecap="round" opacity="0.15" filter="url(#b8)"/>
<path d="M 748 308 C 800 285 852 325 858 372 C 828 405 772 398 748 372 C 730 345 732 325 748 308 Z" fill="#ffd6a8" opacity="0.24" filter="url(#b8)"/>
<path d="M 732 320 C 752 370 730 420 742 465 C 752 500 782 525 815 532" fill="none" stroke="{dark}" stroke-width="17" stroke-linecap="round" opacity="0.52" filter="url(#b5)"/>
<path d="M 770 410 C 812 390 850 430 842 482 C 826 522 790 520 775 495 C 755 465 752 432 770 410 Z" fill="#ffd6a8" opacity="0.21" filter="url(#b8)"/>
<path d="M 862 368 C 838 430 852 480 832 535 C 820 570 832 610 848 635" fill="none" stroke="{dark}" stroke-width="13" stroke-linecap="round" opacity="0.55" filter="url(#b5)"/>
<path d="M 870 415 C 872 465 862 505 846 535" fill="none" stroke="#ffd6a8" stroke-width="10" stroke-linecap="round" opacity="0.17" filter="url(#b5)"/>
<path d="M 778 540 C 810 545 845 580 850 625 C 828 632 798 585 778 540 Z" fill="#ffd6a8" opacity="0.18" filter="url(#b5)"/>
<path d="M 852 605 C 845 628 846 645 856 658" fill="none" stroke="{dark}" stroke-width="5" stroke-linecap="round" opacity="0.55" filter="url(#b1)"/>
<path d="M 414 520 C 440 525 448 570 434 615 C 420 600 408 550 414 520 Z" fill="#ffd6a8" opacity="0.21" filter="url(#b3)"/>
<path d="M 466 525 C 452 565 444 605 444 645" fill="none" stroke="{dark}" stroke-width="8" stroke-linecap="round" opacity="0.45" filter="url(#b3)"/>
<path d="M 448 698 C 445 725 447 750 448 772" fill="none" stroke="{dark}" stroke-width="3" stroke-linecap="round" opacity="0.65" filter="url(#b1)"/>
<path d="M 448 698 C 445 725 447 750 448 772" fill="none" stroke="{dark}" stroke-width="2" stroke-linecap="round" opacity="0.0" filter="url(#b1)"/>
<path d="M 833 702 C 830 728 831 752 832 772" fill="none" stroke="{dark}" stroke-width="3" stroke-linecap="round" opacity="0.65" filter="url(#b1)"/>
<path d="M 833 702 C 830 728 831 752 832 772" fill="none" stroke="{dark}" stroke-width="2" stroke-linecap="round" opacity="0.0" filter="url(#b1)"/>
<path d="M 437 660 C 434 668 435 678 440 684" fill="none" stroke="#ffd6a8" stroke-width="6" stroke-linecap="round" opacity="0.17" filter="url(#b1)"/>
<path d="M 854 645 C 860 655 856 668 848 676" fill="none" stroke="#ffd6a8" stroke-width="6" stroke-linecap="round" opacity="0.17" filter="url(#b1)"/>
</g>
<g id="kopf">
 <clipPath id="body"><path d="{BODY}"/></clipPath><g clip-path="url(#body)">
  <path d="M 242 280 C 228 296 204 300 194 286 C 184 272 191 256 204 240 C 212 228 222 220 232 214 C 240 235 244 260 242 280 Z" fill="{maul}" opacity=".75" filter="url(#s)"/></g>
 <path d="M 316 140 C 345 162 342 208 305 220 C 282 222 272 200 278 182" fill="none" stroke="{dark}" stroke-width="7" opacity=".45" filter="url(#b3)"/>
 <path d="M 300 185 C 310 190 318 186 320 176" fill="none" stroke="#ffd6a8" stroke-width="10" opacity=".22" filter="url(#b5)"/>
 <path d="M 288 162 C 268 185 240 215 218 245" fill="none" stroke="#ffd6a8" stroke-width="7" opacity=".25" filter="url(#b3)"/>
 <path d="M 268 150 Q 281 137 296 144 Q 286 160 268 150 Z" fill="#150e0a"/><circle cx="279" cy="147" r="2.4" fill="#fff"/>
 <path d="M 265 146 Q 280 129 301 141" fill="none" stroke="{dark}" stroke-width="3.5" opacity=".8"/>
 <path d="M 214 253 C 222 250 222 262 212 270 C 204 274 203 262 214 253 Z" fill="#0d0a09"/>
 <path d="M 196 286 Q 214 285 232 270" fill="none" stroke="#0d0a09" stroke-width="2.5" opacity=".65"/>
 <path d="M 312 98 C 308 78 309 62 313 48 C 322 62 326 82 323 100 Z" fill="#1a100c" opacity=".55"/>
</g>
<g id="maehne"><path d="{MANE}" fill="{hair}"/><path d="{FORELOCK}" fill="{hair}"/></g>
<g id="haar-glanz" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".10"><path d="{STRANDS}"/></g>
<g id="ausruestung"></g>
</g>
</svg>'''

with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900})
    for c in COATS:
        s=svg(c);open(f'hannoveraner-{c}.svg','w').write(s)
        pg.set_content(f'<style>body{{margin:0}}</style>{s}')
        pg.screenshot(path=f'hannoveraner-{c}.png',omit_background=True)
    b.close()
