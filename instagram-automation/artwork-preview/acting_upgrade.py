"""Isolated Full HD acting preview; no publishing or new voice generation."""
import render as base
import math
import numpy as np
from PIL import Image
# Keep the original stage dimensions and scale final frames using FFmpeg.
# Local artwork motion is enhanced with timed gesture envelopes and listener nods.
original_pose=base.Puppet.pose
def pose(self,t,amplitude=0,active=False,cue=None):
    beat=sum(math.exp(-((t-k)/.30)**2) for k in (1.0,2.4,4.1,6.5))
    image=original_pose(self,t,amplitude,active,cue)
    a=np.array(image)
    y,x=np.indices(a.shape[:2],dtype=np.float32)
    dx=np.zeros_like(x);dy=np.zeros_like(y)
    for key,sx,sy,mx,my in [
        ('head',65,70,0,2.0*math.sin(t*3.0)*(beat if active else .7)),
        ('hand',34,55,7.0*beat*math.sin(t*5),-10.0*beat if active else 2.0*math.sin(t*2)),
    ]:
        cx,cy=self.r[key]
        weight=np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
        dx+=mx*weight;dy+=my*weight
    import cv2
    return Image.fromarray(cv2.remap(a,x+dx,y+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT))
base.Puppet.pose=pose
base.main()
import subprocess
from pathlib import Path
p=Path(__file__).resolve().parent
subprocess.run(['ffmpeg','-v','error','-y','-i',str(p/'preview.mp4'),'-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-crf','18','-preset','fast','-c:a','copy',str(p/'fullhd.mp4')],check=True)
(p/'fullhd.mp4').replace(p/'preview.mp4')
