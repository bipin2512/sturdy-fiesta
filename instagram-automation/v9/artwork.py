"""V9 layered illustrated artwork. SVG parts are reusable, independent of motion."""
from pathlib import Path
CAST={"Sam":("#f8f8fc","#ffc623"),"Sana":("#13a94d","#087333"),"Bisa":("#202630","#ffd026"),"Bipin":("#202630","#19b85a")}
INK="#19212d"
def path(d,fill="none",stroke=INK,w=5):
 return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def ellipse(x,y,rx,ry,fill,stroke="none",w=0):
 return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'
def group(s,x=0,y=0,angle=0):
 return f'<g transform="translate({x} {y}) rotate({angle})">{s}</g>'
def svg(s,w=720,h=1280):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><linearGradient id="face" x2=".8" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#e5dfea"/></linearGradient><linearGradient id="shade" x2="1" y2="1"><stop stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#000" stop-opacity=".15"/></linearGradient><linearGradient id="wall" x2="0" y2="1"><stop stop-color="#fffcf1"/><stop offset="1" stop-color="#e8dcc7"/></linearGradient></defs>{s}</svg>'
def torso(name):
 body,accent=CAST[name]
 s=path("M-49 -8 Q-24 -25 0 -18 Q24 -25 49 -8 L57 104 Q0 123 -57 104Z",body)
 s+=path("M-46 3 Q-36 42 -39 93 L-20 104 L-44 104Z","#000000","none",0).replace('fill="#000000"','fill="#000000" opacity=".12"')
 if name in ("Bisa","Bipin","Sana"):
  s+=path("M-23 -12 L0 50 L23 -12Z","#fff")
  s+=path("M-24 -13 L-43 9 L-26 23 L-36 38 L0 77 L-14 8Z",body,INK,3)
  s+=path("M24 -13 L43 9 L26 23 L36 38 L0 77 L14 8Z",body,INK,3)
  if name!="Sana":s+=path("M0 -9 L-9 5 L-4 14 L-10 47 L0 60 L10 47 L4 14 L9 5Z",accent,INK,2)
  s+=path("M28 49 L45 49 M-44 84 L-25 84 M25 84 L44 84","none",INK,3)
  for y in (78,96):s+=ellipse(2,y,3,3,INK)
 else:
  s+=path("M-30 -10 Q0 21 30 -10 M-15 9 L-17 45 M15 9 L17 45","none","#8d929f",3)
  s+=path("M-30 76 Q0 61 30 76 L35 99 L-35 99Z","#e4e5ec","#9da4b0",2)
 return s
def sleeve(name,length=52):
 body,_=CAST[name]
 return path(f"M-17 0 Q0 -12 17 0 L15 {length} Q0 {length+8} -15 {length}Z",body)+path(f"M-10 5 L-9 {length-7}","none","#ffffff",2).replace('stroke="#ffffff"','stroke="#ffffff" opacity=".35"')
def hand():
 return path("M-13 -3 Q-19 -11 -13 -16 Q-8 -18 -4 -8 L-3 -17 Q2 -22 6 -17 L8 -8 Q15 -12 17 -5 L17 9 Q14 22 0 21 Q-13 20 -15 8Z","#fff",INK,3)+path("M-4 1 Q1 6 9 4","none","#c8c3cf",2)
def leg(length):
 return path(f"M-21 0 Q0 -9 21 0 L17 {length} Q0 {length+8} -17 {length}Z","#252a35")+path(f"M-12 8 L-9 {length-6}","none","#505665",3)
def shoe(name):
 _,accent=CAST[name]
 return path("M-20 -5 Q-4 -12 14 -4 L29 12 Q34 22 20 25 L-23 25 Q-31 21 -28 9Z",accent)+path("M-26 18 Q0 22 29 17 L28 25 L-25 25Z","#fff",INK,3)+path("M-4 1 L9 4 M-7 7 L12 10","none","#fff",3)
def head(name,gaze=0,blink=0,emotion="happy",mouth="X"):
 _,accent=CAST[name]
 s=""
 if name=="Sana":s+=path("M-48 -36 Q-95 -78 -98 -12 Q-100 45 -72 68 Q-85 30 -54 15Z","#20232c")+ellipse(-65,-33,15,22,accent,INK,3)
 s+=path("M-67 -13 Q-69 -70 0 -73 Q67 -72 69 -13 Q68 60 0 66 Q-66 60 -67 -13Z","url(#face)",INK,6)
 s+=path("M-57 18 Q-40 57 6 59 Q-38 66 -56 39Z","#d0c6df","none",0)
 if name=="Sana":s+=path("M-66 -13 Q-80 -80 1 -79 Q65 -77 69 -26 Q42 -35 24 -57 Q-9 -22 -66 -13Z","#20232c")+path("M-55 -44 Q-27 -71 7 -66","none","#525665",4)
 if name=="Sam":s+=path("M-71 -34 Q-76 -91 -5 -98 Q50 -101 65 -44 Q18 -58 -22 -38Z","#ffc623")+path("M-65 -48 Q-97 -40 -108 -17 Q-83 -13 -45 -34Z","#e6a30b")+path("M-40 -86 Q-15 -94 10 -85","none","#fff08e",5)+path("M11 -53 L48 -48 L46 -62 L15 -66Z","#252a35",INK,2)
 for side in (-1,1):
  x=side*24
  by=-32 if emotion=="shock" else -25
  s+=path(f"M{x-10} {by+3} Q{x} {by-6} {x+10} {by+3}","none",INK,4)
  if blink>.5:s+=path(f"M{x-7} -7 Q{x} -2 {x+7} -7","none",INK,4)
  else:
   s+=ellipse(x+gaze,-7,6,13 if emotion=="shock" else 10,INK)
   s+=ellipse(x+gaze-2,-11,1.6,2.5,"#fff")
 if name=="Bipin":s+=path("M-47 -20 Q-49 -25 -40 -25 L-8 -25 Q-3 -24 -3 -15 L-4 7 Q-5 12 -13 12 L-40 12 Q-47 10 -47 3Z M3 -15 Q3 -25 13 -25 L40 -25 Q47 -25 47 -17 L47 4 Q47 12 39 12 L12 12 Q3 12 3 3Z M-3 -14 L3 -14","none",INK,4)
 if mouth in ("X","A"):
  s+=path("M-16 24 Q0 38 16 24" if emotion!="shock" else "M-9 30 Q0 25 9 30","none",INK,4)
 else:
  rx,ry={"B":(17,5),"C":(18,10),"D":(15,17),"E":(10,14),"F":(8,9),"G":(16,6),"H":(18,12)}.get(mouth,(14,8))
  s+=ellipse(0,29,rx,ry,INK)
  if ry>=10:s+=ellipse(0,29+ry*.45,rx*.65,ry*.35,"#ef7b88")
  if mouth in ("B","C","G","H"):s+=path(f"M{-rx*.65} {29-ry*.45} H{rx*.65}","none","#fff",3)
 return s
def puppet(name,x,y,scale,pose):
 def limb(side,upper,lower,handpart):
  return group(sleeve(name)+group(sleeve(name,45)+group(handpart,0,48),0,52,lower),side*49,7,upper)
 # Standing feet remain grounded; seated pose uses independently rotated thighs.
 sit=pose.get("sit",False); t=pose.get("t",0)
 s=ellipse(0,236 if not sit else 183,77,11,"#b3a795")
 if name=="Bisa":s+=path("M-45 0 Q-78 54 -91 127 Q-40 143 56 119 L44 0Z","#ffc623",INK,4)
 for side in (-1,1):
  angle=side*8 if not sit else side*64
  s+=group(leg(62)+group(leg(54)+group(shoe(name),0,56,-angle),0,62,-angle if not sit else -side*62),side*24,103,angle)
 s+=group(torso(name),angle=pose.get("lean",0))
 arms=pose.get("arms",[(12,-15),(-12,15)])
 for side,(a,b) in zip((-1,1),arms):
  h=hand()
  if name=="Sam" and side==1 and pose.get("phone"):
   h+=path("M-9 -31 L17 -31 L17 13 L-9 13Z","#283342",INK,3)+path("M-5 -26 H13 V6 H-5Z","#83c9f3","none",0)
  if name=="Sana" and side==1:h+=path("M-14 -27 H24 V12 H-14Z","#626c86",INK,3)
  s+=limb(side,a,b,h)
 s+=group(head(name,pose.get("gaze",0),pose.get("blink",0),pose.get("emotion","happy"),pose.get("mouth","X")),0,-70,pose.get("nod",0))
 return f'<g transform="translate({x} {y}) scale({scale})">{s}</g>'
def export_assets(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 for name in CAST:
  parts={"head":head(name),"torso":torso(name),"upper_arm":sleeve(name),"forearm":sleeve(name,45),"hand":hand(),"thigh":leg(62),"shin":leg(54),"shoe":shoe(name)}
  for key,val in parts.items():
   (out/f"{name}-{key}.svg").write_text(svg(group(val,130,130),260,260))
  for m in "ABCDEFGHX":
   (out/f"{name}-face-{m}.svg").write_text(svg(group(head(name,mouth=m),130,130),260,260))
  (out/f"{name}-master.svg").write_text(svg(puppet(name,360,460,2,{})))
if __name__=="__main__":
 import sys
 export_assets(sys.argv[1])
