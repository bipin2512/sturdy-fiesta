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
def rig(im,name,x,y,scale,t,gesture,speaking=False,facing=1):
    assert name in CAST and gesture in GESTURES
    body,accent=CAST[name]
    d=ImageDraw.Draw(im)
    phase=t*5
    jump=abs(math.sin(phase)) * 34 if gesture=="celebrate" else 0
    bob=math.sin(t*3)*4
    y-=jump+bob
    def p(a,b): return (round(x+a*scale*facing),round(y+b*scale))
    def line(points,c=WHITE,w=12): d.line([p(*v) for v in points],fill=c,width=max(1,round(w*scale)),joint="curve")
    def poly(points,c,outline=WHITE): d.polygon([p(*v) for v in points],fill=c,outline=outline,width=max(1,round(3*scale)))
    def box(a,b,c,e): 
        q=p(a,b);r=p(c,e);return (min(q[0],r[0]),min(q[1],r[1]),max(q[0],r[0]),max(q[1],r[1]))
    def ell(a,b,c,e,fill,outline=None,w=3): d.ellipse(box(a,b,c,e),fill=fill,outline=outline,width=max(1,round(w*scale)))
    def rect(a,b,c,e,fill,outline=None,r=8): d.rounded_rectangle(box(a,b,c,e),radius=max(1,int(r*scale)),fill=fill,outline=outline,width=max(1,int(3*scale)))
    stride=math.sin(phase)*35 if gesture=="walk" else math.sin(t*2)*5
    ell(-65,134,65,150,"#263b4b")
    if name=="Bisa": poly([(-35,-30),(-86,106),(15,87)],GOLD)
    if name=="Sam": rect(-58,-32,-13,66,GOLD,INK,16)
    # Articulated knees and feet, anchored to hips.
    for side in (-1,1):
        foot=(side*38+side*stride,130-abs(stride)*.25)
        line([(side*18,60),(side*28+side*stride*.45,99),foot],WHITE,25)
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
    a=math.sin(phase);b=math.sin(t*3)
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
        elbow=pose[:2];hand=pose[2:]
        line([(side*31,-23),elbow,hand],WHITE,23)
        line([(side*31,-23),elbow,hand],body if name!="Sam" else "#dfe6ee",16)
        ell(hand[0]-12,hand[1]-12,hand[0]+12,hand[1]+12,WHITE,INK,3)
        if gesture=="point" and side==1: line([hand,(hand[0]+21,hand[1]-8)],WHITE,8)
        if gesture=="thumbs" and side==1: rect(hand[0]-5,hand[1]-23,hand[0]+5,hand[1],WHITE,INK,5)
    # Fixed head silhouette and accessories.
    hx=3*math.sin(t*2) if gesture!="shock" else -7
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
        height=4+10*abs(math.sin(t*19))
        ell(hx-13,-86-height,hx+13,-86+height,INK)
    elif gesture=="shock": ell(hx-11,-101,hx+11,-77,INK)
    elif gesture=="think": line([(hx-10,-84),(hx+12,-87)],INK,4)
    else: 
        d.arc(box(hx-21,-106,hx+21,-73),0,180,fill=INK,width=max(2,round(4*scale)))
    if name=="Sana" and gesture in ("think","tap"):
        rect(-39,5,10,54,"#34465d",WHITE,4)
    d.text((x,y+161*scale),name.upper(),font=font(max(12,int(23*scale))),fill=accent if name!="Sana" else GREEN,anchor="mt")
def scene(im,s,beat,t,local,duration,speaking):
    spec=s["scenes"][beat]; actor=spec["actor"]; partner=spec.get("partner")
    # Beat-local entrance and camera-like scale variation. Both remain inside safe area.
    enter=ease(local/.65); scale=1.12+0.07*ease(local/2)
    if s["day"] in (1,30) and beat==3:
        for i,name in enumerate(CAST): rig(im,name,100+i*173,705,.69,t+i*.31,"celebrate",speaking and name==actor)
        return
    if partner:
        rig(im,partner,530+45*(1-enter),715,.83,t+.37,"think" if spec["gesture"] in ("shock","stop") else "thumbs",False,-1)
        rig(im,actor,215-65*(1-enter),650,scale,t,spec["gesture"],speaking)
    else:
        rig(im,actor,220-100*(1-enter),650,scale,t,spec["gesture"],speaking)
def props(im,kind,beat,t,local,card,partner=False):
    d=ImageDraw.Draw(im); p=ease(local/.9); x=360 if partner else 495; y=365 if partner else 480
    d.rounded_rectangle((x-126,y-85,x+126,y+85),radius=22,fill="#142638",outline=GOLD,width=3)
    col="#ff7777" if beat==1 else GREEN
    if kind in ("wallet","sale","debt","goal","growth","chart","calculator"):
        for j in range(4):
            h=int((20+20*j)*p*(1 if beat!=1 else .65))
            d.rounded_rectangle((x-100+j*50,y+52-h,x-66+j*50,y+52),radius=5,fill=col)
    elif kind in ("phone","warning","calendar","timeline","repair"):
        d.rounded_rectangle((x-39,y-54,x+39,y+60),radius=10,fill=INK,outline=WHITE,width=3)
        for j in range(3):
            q=ease((local-j*.18)/.35)
            d.rounded_rectangle((x-28,y-36+j*26,x-28+max(1,int(56*q)),y-23+j*26),radius=3,fill=col)
    elif kind in ("basket","team","exchange","oil"):
        for j in range(3):
            cy=y+8*math.sin(t*4+j)
            d.ellipse((x-95+j*63,cy-23,x-49+j*63,cy+23),fill=GOLD,outline=WHITE,width=2)
        d.line((x-105,y+35,x+105,y+35),fill=col,width=7)
    else:
        d.line((x-95,y+25,x+95,y+25),fill=GOLD,width=6)
        d.line((x,y-45,x,y+55),fill=WHITE,width=5)
        tilt=12*math.sin(t*2)
        for side in (-1,1): d.ellipse((x+side*68-28,y+side*tilt-15,x+side*68+28,y+side*tilt+15),fill=col)
    # Compact topic-specific lesson label.
    f=font(22); lines=[]; line=""
    for word in card.split():
        test=(line+" "+word).strip()
        if line and d.textlength(test,font=f)>250: lines.append(line);line=word
        else: line=test
    if line: lines.append(line)
    for i,line in enumerate(lines): d.text((x,y-80+i*25),line,font=f,fill=WHITE,anchor="mt")
