"""Offline 15s V9 vector puppet pilot. No credentials or publishing."""
import json, math, os, subprocess, sys, wave
from pathlib import Path
from PIL import Image
import cairosvg
from artwork import svg, puppet, path, ellipse, export_assets
out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
export_assets(out/"character-assets")
def run(*a):subprocess.run([str(x) for x in a],check=True)
lines=[("Sam","Finally, I got paid!",0.4,"en-us+m3"),("Sam","Wait. Where did all my money go?",3.5,"en-us+m3"),("Bisa","Pay your bills, save first, then spend what is left.",7.4,"en-us+m2")]
rate=22050; audio=bytearray(rate*15*2);timeline=[]
for i,(speaker,words,start,voice) in enumerate(lines):
 txt=out/f"line-{i}.txt";wav=out/f"line-{i}.wav";js=out/f"line-{i}.json";txt.write_text(words)
 run("espeak-ng","-v",voice,"-s","155","-w",wav,"-f",txt)
 run(os.environ["RHUBARB"],"-f","json","-d",txt,"-o",js,wav)
 with wave.open(str(wav)) as w:
  assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(rate,1,2)
  duration=w.getnframes()/rate;data=w.readframes(w.getnframes())
 offset=round(start*rate)*2
 assert offset+len(data)<=len(audio)
 assert not timeline or start>=timeline[-1]["end"]
 audio[offset:offset+len(data)]=data
 timeline.append(dict(speaker=speaker,text=words,start=start,end=start+duration,cues=json.loads(js.read_text())["mouthCues"]))
with wave.open(str(out/"dialogue.wav"),"wb") as w:
 w.setparams((1,2,rate,0,"NONE","not compressed"));w.writeframes(audio)
(out/"timeline.json").write_text(json.dumps(timeline,indent=2))
logo=Image.open(Path(__file__).resolve().parent.parent/"daylight"/"brand-logo.png").convert("RGBA")
logo.thumbnail((84,84),Image.Resampling.LANCZOS);logo.save(out/"logo.png")
def rect(x,y,w,h,fill,r=0):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'
def text(x,y,s,size=30,color="#19212d"):
 import html
 return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="bold" font-size="{size}" text-anchor="middle" fill="{color}">{html.escape(s)}</text>'
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def pulse(t,a,b):return smooth((t-a)/.45)*smooth((b-t)/.6)
bg=rect(0,0,720,1280,"url(#wall)")+rect(0,195,720,590,"#d9effb")+rect(24,215,672,425,"#b6dff5",24)
bg+=ellipse(590,275,42,42,"#fff0a1")
for i in range(9):
 x=35+i*75;h=95+(i*53)%155
 bg+=rect(x,605-h,52,h,"#84b8d1",3)
 for y in range(615-h,590,25):bg+=rect(x+9,y,12,11,"#d5edf8",2)
for x in (245,475):bg+=rect(x,220,9,420,"#fff")
bg+=rect(30,420,660,9,"#fff")+rect(0,785,720,495,"#e8d4b9")
bg+=rect(35,660,650,155,"#8ccbc0",34)+rect(58,680,604,106,"#b9e9df",25)
for x in (35,650):
 bg+=rect(x,755,38,80,"#91a9bb",8)
 for j in range(5):bg+=ellipse(x+19+(j-2)*12,730-abs(j-2)*12,14,33,"#43a365")
bg+=rect(0,0,720,180,"#fffaf0")+rect(0,177,720,3,"#e4cc87")
def frame(t):
 active=next((l for l in timeline if l["start"]<=t<l["end"]),None)
 s=bg+text(242,102,"PAYDAY!" if t<3.3 else "WHERE DID IT GO?" if t<7.1 else "SAVE FIRST",34)
 for name,x,side in [("Sam",190,1),("Bisa",525,-1)]:
  talk=active and active["speaker"]==name
  mouth="X"
  if talk:
   mouth=next((c["value"] for c in active["cues"] if c["start"]<=t-active["start"]<c["end"]),"X")
  p=pulse(t,0,3.2) if name=="Sam" else pulse(t,7.2,13.8)
  reaction=pulse(t,3.3,7.1)
  pose=dict(t=t,phone=name=="Sam",mouth=mouth,gaze=side*3 if t<13 else 0,blink=float((t+(0.7 if name=="Sam" else 0))%3.7<.12),emotion="shock" if name=="Sam" and reaction>.4 else "happy",nod=side*(3*p+2*math.sin(t*3)*float(bool(talk))),lean=side*2*p,arms=[(16+30*p,-20-32*p),(-15-27*p,35+65*p)] if name=="Bisa" else [(12+50*reaction,-18-40*reaction),(-20,100-15*reaction)])
  s+=puppet(name,x,640+math.sin(t*2)*1.2,1.55,pose)
 s+=rect(35,1015,650,150,"#fff",24)
 if active:
  words=(active["speaker"]+": "+active["text"]).split();rows=[""]
  for word in words:
   if len(rows[-1])+len(word)>31:rows.append("")
   rows[-1]+=(" " if rows[-1] else "")+word
  for i,row in enumerate(rows):s+=text(360,1059+i*34,row,26)
 else:s+=text(360,1090,"Give every dollar a purpose.",27)
 s+=rect(60,1210,600,8,"#cbded6",4)+rect(60,1210,max(1,600*t/15),8,"#16834b",4)
 return svg(s)
fps=24; frames=out/"frames";frames.mkdir(exist_ok=True)
for i in range(15*fps):
 raw=frame(i/fps)
 cairosvg.svg2png(bytestring=raw.encode(),write_to=str(frames/f"frame-{i:04d}.png"))
 if i in (12,100,200,340): (out/f"scene-{i}.svg").write_text(raw)
run("ffmpeg","-y","-framerate",fps,"-i",frames/"frame-%04d.png","-i",out/"logo.png","-i",out/"dialogue.wav","-filter_complex","[0:v][1:v]overlay=W-w-48:54[v]","-map","[v]","-map","2:a","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-t","15",out/"V9-puppet-preview.mp4")
with (out/"verification.json").open("w") as f:subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(out/"V9-puppet-preview.mp4")],stdout=f,check=True)
assert (out/"V9-puppet-preview.mp4").stat().st_size>10000
