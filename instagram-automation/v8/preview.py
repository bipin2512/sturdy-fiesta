"""Offline dialogue, actual Rhubarb cues, render and mux. No publishing."""
import json, os, subprocess, sys, wave
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent
out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True);(out/"frames").mkdir(exist_ok=True)
def run(*args):subprocess.run([str(a) for a in args],check=True)
lines=[("Sam","My paycheck arrived! Wait, where did my money go?","en-us+m3"),("Bisa","Pay your bills, save a little, then enjoy what is left.","en-us+m2")]
timeline=[];t=0;audio=bytearray();rate=22050
for i,(speaker,words,voice) in enumerate(lines):
 p=out/f"line-{i}.wav";txt=out/f"line-{i}.txt";j=out/f"line-{i}.json";txt.write_text(words)
 run("espeak-ng","-v",voice,"-s","145","-w",p,"-f",txt)
 run(os.environ["RHUBARB"],"-f","json","-d",txt,"-o",j,p)
 with wave.open(str(p)) as w:
  assert w.getframerate()==rate and w.getnchannels()==1 and w.getsampwidth()==2
  duration=w.getnframes()/rate;audio.extend(w.readframes(w.getnframes()))
 timeline.append(dict(speaker=speaker,start=t,end=t+duration,cues=json.loads(j.read_text())["mouthCues"]))
 pause=.6;t+=duration+pause;audio.extend(bytes(round(pause*rate)*2))
if t<10:audio.extend(bytes(round((10-t)*rate)*2));t=10
with wave.open(str(out/"dialogue.wav"),"wb") as w:
 w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(audio)
(out/"timeline.json").write_text(json.dumps(dict(duration=t,lines=timeline),indent=2))
logo=Image.open(ROOT.parent/"daylight"/"brand-logo.png").convert("RGBA");logo.thumbnail((63,63),Image.Resampling.LANCZOS);logo.save(out/"logo.png")
run("blender","-b","-t","4","--python-exit-code","1","--python",ROOT/"render_blender.py","--",out)
run("ffmpeg","-y","-framerate","24","-i",out/"frames/frame-%04d.png","-i",out/"logo.png","-i",out/"dialogue.wav","-filter_complex","[0:v][1:v]overlay=W-w-42:69[v]","-map","[v]","-map","2:a","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",out/"V8-acting-preview.mp4")
with (out/"verification.json").open("w") as f:subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(out/"V8-acting-preview.mp4")],stdout=f,check=True)
assert (out/"V8-acting-preview.mp4").stat().st_size>10000
