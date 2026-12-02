"""V8 independent articulated preview. Run under Blender, not production."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
from math import sin, pi
args=sys.argv[sys.argv.index("--")+1:]
out=Path(args[0]).resolve(); cues=json.loads((out/"timeline.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=8
scene.cycles.use_denoising=False
# Ubuntu Blender 4.0.2 may be compiled without OpenImageDenoise.
for layer in scene.view_layers:
    if hasattr(layer.cycles, 'use_denoising'):
        layer.cycles.use_denoising=False
scene.cycles.max_bounces=4
scene.render.threads_mode='FIXED'
scene.render.threads=4
scene.render.resolution_x=540;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.render.fps=24;scene.frame_start=1;scene.frame_end=math.ceil(cues["duration"]*24)
scene.world=bpy.data.worlds.new("Daylight");scene.world.color=(.45,.45,.45)
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1);p.inputs["Roughness"].default_value=.48
 return m
ink=mat("Charcoal",(.023,.035,.05));white=mat("Porcelain",(.94,.95,.98));gold=mat("Gold",(.98,.65,.035));green=mat("Mint green",(.045,.55,.19));blue=mat("Sky",(.35,.67,.88));cream=mat("Cream",(.92,.85,.72));wood=mat("Wood",(.54,.30,.14));mint=mat("Sofa",(.26,.65,.51))
def empty(name,loc,parent=None):
 o=bpy.data.objects.new(name,None);scene.collection.objects.link(o);o.parent=parent;o.location=loc;return o
def shape(name,loc,scale,m,parent=None,cube=False):
 if cube:bpy.ops.mesh.primitive_cube_add(size=2)
 else:bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16)
 o=bpy.context.object;o.name=name;o.parent=parent;o.location=loc;o.scale=scale;o.data.materials.append(m)
 if cube:
  mod=o.modifiers.new("Soft corners","BEVEL");mod.width=.12;mod.segments=3
  # Avoid version-dependent weighted-normal modifier.
 else:
  for p in o.data.polygons:p.use_smooth=True
 return o
def limb(name,parent,start,length,r,m):
 joint=empty(name,start,parent)
 shape(name+" sleeve",(0,0,-length/2),(r,r,length/2+r*.35),m,joint)
 return joint
def character(name,x,body,accent):
 root=empty(name,(x,0,0));torso=empty(name+" torso",(0,0,1.05),root)
 shape("Jacket",(0,0,.40),(.40,.25,.55),body,torso)
 shape("Shirt",(0,-.245,.55),(.17,.035,.32),white,torso)
 if name in ("Bisa","Bipin"):shape("Tie",(0,-.29,.46),(.065,.025,.26),accent,torso)
 if name=="Bisa":shape("Cape",(0,.24,.25),(.46,.06,.65),gold,torso)
 head=empty(name+" neck",(0,0,1.15),torso)
 shape("Face outline",(0,0,.42),(.53,.41,.54),ink,head);shape("Face",(0,-.065,.42),(.49,.39,.50),white,head)
 if name=="Sana":
  shape("Ponytail",(-.46,.15,.35),(.19,.22,.43),ink,head);shape("Hair",(0,0,.75),(.49,.40,.24),ink,head)
 if name=="Sam":
  shape("Cap",(0,0,.84),(.53,.43,.18),gold,head);shape("Visor",(-.24,-.28,.78),(.42,.24,.045),gold,head);shape("Backpack",(0,.30,.35),(.32,.17,.42),ink,torso)
 eyes=[];brows=[]
 for side in (-1,1):
  eye=shape("Pupil",(side*.18,-.422,.48),(.062,.035,.10),ink,head);eyes.append(eye)
  brow=shape("Brow",(side*.18,-.41,.65),(.105,.032,.025),ink,head);brows.append(brow)
  if name=="Bipin":
   for dx,dz,sx,sz in ((-.13,0,.025,.14),(.13,0,.025,.14),(0,.13,.15,.025),(0,-.13,.15,.025)):
    shape("Glasses",(side*.18+dx,-.46,.48+dz),(sx,.025,sz),ink,head,True)
 mouth=shape("Mouth",(0,-.43,.25),(.13,.028,.035),ink,head)
 arms=[]
 for side in (-1,1):
  a=limb("Shoulder",torso,(side*.36,0,.72),.42,.115,body)
  e=limb("Elbow",a,(0,0,-.42),.36,.10,body)
  hand=shape("Hand",(0,0,-.39),(.12,.095,.13),white,e);arms.append((a,e,hand))
  h=limb("Hip",root,(side*.18,0,1.04),.48,.13,ink)
  k=limb("Knee",h,(0,0,-.48),.43,.11,ink)
  shape("Shoe",(0,-.09,-.45),(.15,.23,.105),accent,k)
 return dict(root=root,torso=torso,head=head,eyes=eyes,brows=brows,mouth=mouth,arms=arms)
sam=character("Sam",-1.05,white,gold);bisa=character("Bisa",1.05,ink,gold)
# All four reusable models are included in a separate asset scene via collections in the blend.
sana=character("Sana",15,green,white);bipin=character("Bipin",19,ink,green)
phone=shape("Phone",(0,-.12,-.43),(.12,.035,.20),ink,sam["arms"][1][1],True)
shape("Screen",(0,-.155,-.43),(.095,.008,.17),blue,sam["arms"][1][1],True)
shape("Floor",(0,0,-.12),(8,6,.10),cream,None,True)
shape("Window",(0,2.2,2.4),(3.3,.12,2.2),blue,None,True)
for i in range(-3,4):
 shape("Window mullion",(i*1.1,2.02,2.4),(.025,.035,2.15),white,None,True)
for i in range(-4,5):
 h=.7+(i*i%5)*.25;shape("Skyline",(i*.68,1.92,h/2+.15),(.28,.055,h/2),mint,None,True)
shape("Bench",(0,1.2,.52),(2.4,.35,.40),mint,None,True)
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-9,3.0));cam=bpy.context.object;aim(cam,(0,0,1.55));cam.data.type='ORTHO';cam.data.ortho_scale=6.8;scene.camera=cam
for pos,power,size in [((-3,-4,6),850,5),((4,-2,5),550,4),((0,3,5),700,3)]:
 bpy.ops.object.light_add(type='AREA',location=pos);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;aim(l,(0,0,1.5))
def key(o,prop,frame):o.keyframe_insert(data_path=prop,frame=frame)
def cue_at(name,t):
 for line in cues["lines"]:
  if line["speaker"]==name and line["start"]<=t<line["end"]:
   for c in line["cues"]:
    if c["start"]<=t-line["start"]<c["end"]:return c["value"]
 return "X"
mouths={"X":(.11,.025),"A":(.12,.023),"B":(.15,.055),"C":(.15,.10),"D":(.12,.15),"E":(.085,.11),"F":(.07,.075),"G":(.14,.034),"H":(.13,.07)}
for f in range(1,scene.frame_end+1):
 t=(f-1)/24
 for name,c,side in [("Sam",sam,1),("Bisa",bisa,-1)]:
  v=cue_at(name,t);talk=v!="X";active=any(l["speaker"]==name and l["start"]<=t<l["end"] for l in cues["lines"])
  sx,sz=mouths.get(v,mouths["X"]);c["mouth"].scale=(sx,.028,sz);key(c["mouth"],"scale",f)
  c["head"].rotation_euler=(.04*sin(t*2),0,side*.16 if t<8 else 0);key(c["head"],"rotation_euler",f)
  c["torso"].rotation_euler=(.025*sin(t*1.8),.035*sin(t*1.2),0);key(c["torso"],"rotation_euler",f)
  for j,e in enumerate(c["eyes"]):
   e.location.x=(-.18 if j==0 else .18)+(.018*side if t<8 else 0);e.scale.z=.012 if (t+(0.7 if name=="Sam" else 0))%3.8<.12 else .10;key(e,"location",f);key(e,"scale",f)
  for b in c["brows"]:
   b.location.z=.68 if name=="Sam" and t<4 else .65;key(b,"location",f)
  for j,(a,e,h) in enumerate(c["arms"]):
   sign=-1 if j==0 else 1
   a.rotation_euler=(-.23 if name=="Sam" and j==1 else -.25-.20*sin(t*2.1) if active else -.10,sign*(.18+.14*sin(t*1.5) if active else .14),0)
   e.rotation_euler=(-1.15 if name=="Sam" and j==1 else -.65-.20*sin(t*1.7) if active else -.22,0,0)
   key(a,"rotation_euler",f);key(e,"rotation_euler",f)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"v8-rigs.blend"))
scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/"frames"/"frame-")
bpy.ops.render.render(animation=True)
