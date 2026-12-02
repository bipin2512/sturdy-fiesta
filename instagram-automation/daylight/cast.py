"""Deterministic articulated character rig; stable identities, no generative drift."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
INK="#101820"; WHITE="#f8fafc"; GOLD="#ffc534"; GREEN="#39d77b"
@lru_cache(maxsize=32)
def font(n): return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",n)
CAST={"Bisa":(INK,GOLD),"Sana":(GREEN,WHITE),"Bipin":(INK,GREEN),"Sam":(WHITE,GOLD)}
GESTURES={"walk","celebrate","point","wave","shock","explain","thumbs","think","tap","count","compare","stop"}
def ease(v): v=max(0,min(1,v)); return v*v*(3-2*v)
def rig(im,name,x,y,scale,t,gesture,speaking=False,facing=1,action=0.0):
    assert name in CAST and gesture in GESTURES
    body,accent=CAST[name]
    d=ImageDraw.Draw(im)
    phase=t*5
    jump=0
    bob=0
    y-=jump+bob
    def p(a,b): return (round(x+a*scale*facing),round(y+b*scale))
    def line(points,c=WHITE,w=12): d.line([p(*v) for v in points],fill=c,width=max(1,round(w*scale)),joint="curve")
    def poly(points,c,outline=INK): d.polygon([p(*v) for v in points],fill=c,outline=outline,width=max(1,round(3*scale)))
    def box(a,b,c,e): 
        q=p(a,b);r=p(c,e);return (min(q[0],r[0]),min(q[1],r[1]),max(q[0],r[0]),max(q[1],r[1]))
    def ell(a,b,c,e,fill,outline=None,w=3): d.ellipse(box(a,b,c,e),fill=fill,outline=outline,width=max(1,round(w*scale)))
    def rect(a,b,c,e,fill,outline=None,r=8): d.rounded_rectangle(box(a,b,c,e),radius=max(1,int(r*scale)),fill=fill,outline=outline,width=max(1,int(3*scale)))
    stride=math.sin(phase)*23*action if gesture=="walk" else 0
    ell(-65,134,65,150,"#c7d3d5")
    if name=="Bisa": poly([(-35,-30),(-86,106),(15,87)],GOLD)
    if name=="Sam": rect(-58,-32,-13,66,GOLD,INK,16)
    # Articulated knees and feet, anchored to hips.
    for side in (-1,1):
        foot=(side*38+side*stride,130-abs(stride)*.25)
        line([(side*18,60),(side*28+side*stride*.45,99),foot],INK,25)
        line([(side*18,60),(side*28+side*stride*.45,99),foot],INK if name!="Sam" else "#30465d",18)
        rect(foot[0]-16,foot[1]-5,foot[0]+20,foot[1]+10,accent,WHITE,6)
    poly([(-36,-35),(36,-35),(45,63),(-45,63)],body)
    if name in ("Bisa","Bipin"):
        poly([(-18,-35),(18,-35),(0,19)],WHITE,INK)
        poly([(0,-31),(-7,-11),(0,17),(7,-11)],accent,INK)
    elif name=="Sana": poly([(-13,-35),(13,-35),(16,60),(-16,60)],WHITE,INK)
    else:
        line([(-13,-29),(-13,-3)],INK,3);line([(13,-29),(13,-3)],INK,3)
    # Independent shoulder/elbow/wrist actions selected per script beat.
    a=0;b=0
    poses={
      "walk":((-60,15,-68,45+a*35),(60,15,68,45-a*35)),
      "celebrate":((-65,-50,-80,-95+a*9),(65,-50,80,-95-a*9)),
      "shock":((-65,-30,-54,-86),(65,-30,54,-86)),
      "point":((-57,15,-45,44),(72,-25,118,-50+b*8)),
      "wave":((-55,18,-48,44),(65,-45,76+a*15,-98)),
      "explain":((-66,5,-95,-8+a*15),(70,-3,108,-15+b*25)),
      "thumbs":((-55,20,-48,42),(69,2,82,-44)),
      "think":((-58,12,-30,35),(62,3,26,-63)),
      "tap":((-58,8,-16,16),(58,8,16,16+a*6)),
      "count":((-60,10,-82,-10),(63,-15,87,-63+b*12)),
      "compare":((-66,-6,-106,-30+b*8),(66,-6,106,-30-b*8)),
      "stop":((-55,18,-44,42),(76,-16,108,-24))}
    for side,pose in zip((-1,1),poses[gesture]):
        rest=(side*49,18,side*46,53)
        pose=tuple(v+(w-v)*action for v,w in zip(rest,pose))
        elbow=pose[:2];hand=pose[2:]
        line([(side*31,-23),elbow,hand],INK,23)
        line([(side*31,-23),elbow,hand],body if name!="Sam" else "#dfe6ee",16)
        ell(hand[0]-12,hand[1]-12,hand[0]+12,hand[1]+12,WHITE,INK,3)
        if gesture=="point" and side==1 and action>.7: line([hand,(hand[0]+21,hand[1]-8)],WHITE,8)
        if gesture=="thumbs" and side==1 and action>.7: rect(hand[0]-5,hand[1]-23,hand[0]+5,hand[1],WHITE,INK,5)
    # Fixed head silhouette and accessories.
    hx=-4*action if gesture=="shock" else 0
    if name=="Sana":
        ell(hx-73,-153,hx-28,-65,INK,WHITE);ell(hx-58,-151,hx-38,-130,GREEN)
    ell(hx-58,-162,hx+58,-46,WHITE,INK,7)
    if name=="Sana":
        poly([(hx-55,-119),(hx-52,-145),(hx-24,-160),(hx+20,-161),(hx+53,-138),(hx+52,-108),(hx+13,-141),(hx-15,-116)],INK,INK)
    if name=="Sam":
        ell(hx-59,-170,hx+52,-120,GOLD,INK,4)
        poly([(hx-48,-139),(hx-83,-113),(hx-36,-121),(hx+42,-139)],GOLD,INK)
    blink=(t+(.6 if name=="Sana" else 0))%3.7<.12
    for ex in (-20,20):
        eye=1.5 if blink else 12 if gesture=="shock" else 8
        ell(hx+ex-5,-119-eye,hx+ex+5,-119+eye,INK)
        line([(hx+ex-11,-140),(hx+ex+8,-136 if gesture=="think" else -141)],INK,4)
    if name=="Bipin":
        rect(hx-43,-136,hx-3,-107,None,INK,5);rect(hx+3,-136,hx+43,-107,None,INK,5);line([(hx-3,-123),(hx+3,-123)],INK,4)
    if speaking:
        height=3+6*abs(math.sin(t*13))
        ell(hx-13,-86-height,hx+13,-86+height,INK)
    elif gesture=="shock": ell(hx-11,-101,hx+11,-77,INK)
    elif gesture=="think": line([(hx-10,-84),(hx+12,-87)],INK,4)
    else: 
        d.arc(box(hx-21,-106,hx+21,-73),0,180,fill=INK,width=max(2,round(4*scale)))
    if name=="Sana" and gesture in ("think","tap"):
        rect(-39,5,10,54,"#34465d",WHITE,4)
    d.text((x,y+161*scale),name.upper(),font=font(max(12,int(23*scale))),fill=INK,anchor="mt")
