# A running fox as a soft dark shape, drawn with curves.
from PIL import Image, ImageDraw, ImageFilter
import math
W=512; S=4
im=Image.new('L',(W*S,W*S),0); d=ImageDraw.Draw(im)
def P(*pts): return [(x*W*S,y*W*S) for x,y in pts]
def blob(pts,r):
    for i in range(len(pts)-1):
        (x0,y0,r0),(x1,y1,r1)=pts[i],pts[i+1]
        for k in range(60):
            t=k/59; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t; q=(r0+(r1-r0)*t)*r
            d.ellipse([(x-q)*W*S,(y-q)*W*S,(x+q)*W*S,(y+q)*W*S],fill=255)
# looks to the left: nose at x=.06
blob([(.30,.47,.075),(.44,.45,.082),(.58,.46,.075),(.64,.48,.066)],1)           # body
blob([(.30,.46,.066),(.23,.40,.058),(.19,.375,.056)],1)                           # neck, head
blob([(.19,.385,.046),(.115,.415,.024),(.075,.428,.012)],1)                       # muzzle
d.polygon(P((.185,.345),(.165,.225),(.235,.33)),fill=255)                         # ears, one bigger
d.polygon(P((.215,.345),(.245,.200),(.275,.365)),fill=255)
blob([(.30,.50,.040),(.215,.585,.026),(.12,.625,.018),(.075,.635,.016)],1)        # front legs stretched
blob([(.33,.51,.040),(.27,.62,.024),(.185,.68,.017),(.145,.70,.016)],1)
blob([(.62,.49,.052),(.70,.585,.030),(.79,.625,.019),(.85,.665,.016)],1)          # hind legs
blob([(.59,.50,.050),(.645,.615,.027),(.72,.675,.018),(.77,.72,.016)],1)
blob([(.66,.455,.026),(.75,.40,.046),(.84,.355,.052),(.92,.325,.030),(.965,.315,.010)],1)  # brush
im=im.resize((W,W),Image.LANCZOS).filter(ImageFilter.GaussianBlur(3.2))
out=Image.new('RGBA',(W,W),(255,255,255,0)); out.putalpha(im)
out.save('assets/textures/fox_shadow.png')
