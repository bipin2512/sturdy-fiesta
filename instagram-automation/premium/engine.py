"""V2 preview renderer. One expressive recording, provider-aligned captions, original synthesized score."""
import argparse, base64, json, math, os, re, subprocess, tempfile, wave
from pathlib import Path
import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
VOICE="c6SfcYrb2t09NHXiT80T"
MODEL="eleven_v3"
W,H,FPS=720,1280,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GOLD="#ffc534"; GREEN="#49e6a2"; WHITE="#f4f7ff"; NAVY="#09121f"
def font(n): return ImageFont.truetype(FONT,n)
def run(*args): subprocess.run(list(map(str,args)),check=True)
def story(day): return json.loads((ROOT/"premium/stories.json").read_text())[day-1]

def synth(s, path):
    key=os.environ.get("ELEVENLABS_API_KEY","").strip()
    if not key: raise RuntimeError("Missing ELEVENLABS_API_KEY")
    prompt="\n\n".join(tag+" "+beat for tag,beat in zip(s["tags"],s["beats"]))
    try:
        r=requests.post("https://api.elevenlabs.io/v1/text-to-speech/"+VOICE+"/with-timestamps",
          headers={"xi-api-key":key,"Accept":"application/json"},
          params={"output_format":"mp3_44100_128"},
          json={"text":prompt,"model_id":MODEL,"voice_settings":{"stability":0.5}},
          timeout=(15,180))
    except requests.RequestException: raise RuntimeError("ElevenLabs network failure") from None
    if not r.ok: raise RuntimeError("ElevenLabs HTTP "+str(r.status_code)+"; check voice/model entitlement, credits and Text to Speech permission.")
    p=r.json()
    path.write_bytes(base64.b64decode(p["audio_base64"],validate=True))
    return p.get("alignment") or p.get("normalized_alignment")

def words_from_alignment(a):
    if not a: raise RuntimeError("Missing timestamp alignment; refusing unsynchronized video")
    chars=a["characters"]; starts=a["character_start_times_seconds"]; ends=a["character_end_times_seconds"]
    if not (len(chars)==len(starts)==len(ends)): raise RuntimeError("Invalid alignment lengths")
    source="".join(chars)
    if len(source)!=len(chars): raise RuntimeError("Unexpected alignment character format")
    # Audio directions are not caption text.
    source=re.sub(r"\[[^\]]*\]",lambda m:" "*len(m.group()),source)
    words=[]
    for m in re.finditer(r"\S+",source):
        start=float(starts[m.start()]); end=float(ends[m.end()-1])
        if not math.isfinite(start+end) or end<start or start<0: raise RuntimeError("Invalid timestamp")
        if end>start: words.append((m.group(),start,end))
    if len(words)<20 or any(b[1]<a[1] for a,b in zip(words,words[1:])): raise RuntimeError("Insufficient or unordered speech alignment")
    return words

def make_cues(words,s):
    # Locate beat starts in the provider's original alignment; fail if words cannot be matched.
    def norm(v): return re.sub(r"[^a-z0-9]","",v.lower())
    expected=[norm(w) for b in s["beats"] for w in b.split() if norm(w)]
    actual=[norm(w[0]) for w in words]
    if actual!=expected: raise RuntimeError("Narration alignment differs from script; review provider response before publishing")
    limits=[0]
    for b in s["beats"][:-1]: limits.append(limits[-1]+sum(bool(norm(w)) for w in b.split()))
    boundaries=[words[i][1] for i in limits]; boundaries[0]=0
    cues=[]
    for i,j in zip(limits,limits[1:]+[len(words)]):
        for k in range(i,j,5):
            chunk=words[k:min(k+5,j)]
            cues.append((chunk[0][1],chunk[-1][2], " ".join(w[0] for w in chunk),chunk))
    return cues,boundaries

def score(path,duration,boundaries,day):
    sr=48000; t=np.arange(int(duration*sr))/sr
    music=np.zeros(len(t)); rng=np.random.default_rng(1000+day)
    # Original four-chord arpeggio, not sampled music. Gentle pulse and tonal transitions.
    roots=[130.81,110,87.31,98]; beat=60/96
    for k,at in enumerate(np.arange(0,duration,beat/2)):
        n=int(at*sr); x=np.arange(min(int(sr*.7),len(t)-n))/sr
        if not len(x): continue
        f=roots[int(at/(beat*4))%4]*[2,2.5,3,4][k%4]
        env=np.minimum(1,x/.025)*np.exp(-x*5)
        music[n:n+len(x)]+=.022*env*(np.sin(2*np.pi*f*x)+.25*np.sin(4*np.pi*f*x))
    for k,at in enumerate(boundaries):
        n=int(at*sr); x=np.arange(min(int(sr*.45),len(t)-n))/sr
        if not len(x): continue
        env=np.sin(np.pi*np.minimum(x/.45,1))**2
        # Original transition sweeps and a positive chime for resolution.
        chirp=np.sin(2*np.pi*(180*x+650*x*x))
        music[n:n+len(x)]+=.028*env*(chirp if k<2 else np.sin(2*np.pi*660*x)+.3*np.sin(2*np.pi*880*x))
    music*=np.minimum(1,t/.25)*np.minimum(1,np.maximum(0,duration-t)/.6)
    pcm=np.int16(np.clip(music,-1,1)*32767)
    with wave.open(str(path),"wb") as f: f.setparams((1,2,sr,0,"NONE","not compressed")); f.writeframes(pcm.tobytes())

def center(d,text,y,size,color=WHITE,width=620):
    f=font(size); lines=[]; line=""
    for word in text.split():
        trial=(line+" "+word).strip()
        if line and d.textlength(trial,font=f)>width: lines.append(line); line=word
        else: line=trial
    if line: lines.append(line)
    for line in lines:
        d.text((360,y),line,font=f,fill=color,anchor="mt"); y+=int(size*1.25)
    return y

def figure(d,x,y,t,beat,color):
    bob=8*math.sin(t*4); y+=bob
    d.ellipse((x-55,y-155,x+55,y-45),fill=WHITE,outline=NAVY,width=6)
    for dx in [-19,19]: d.ellipse((x+dx-5,y-115,x+dx+5,y-98),fill=NAVY)
    d.arc((x-23,y-112,x+23,y-72),0 if beat!=1 else 180,180 if beat!=1 else 360,fill=NAVY,width=5)
    d.line((x,y-45,x,y+80),fill=color,width=20)
    arm=35*math.sin(t*3)
    d.line((x,y-15,x-68,y+25,x-95,y+arm),fill=WHITE,width=12,joint="curve")
    d.line((x,y-15,x+65,y+15,x+96,y-45+arm),fill=WHITE,width=12,joint="curve")
    d.line((x,y+80,x-48,y+155),fill=WHITE,width=12)
    d.line((x,y+80,x+48,y+155),fill=WHITE,width=12)

def frame(s,base,words,cues,boundaries,t,duration):
    beat=max(i for i,b in enumerate(boundaries) if t>=b)
    im=Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(im)
    for i in range(9):
        y=150+i*110; d.line((0,y,W,y),fill="#142638",width=1)
    for i in range(12):
        x=int((i*83+t*18)%W); y=180+(i*127)%780
        d.ellipse((x,y,x+3,y+3),fill="#345047")
    d.rounded_rectangle((32,48,688,1215),radius=34,outline="#345047",width=3)
    center(d,"BISASTICKVERSE",72,28,GREEN)
    center(d,f"EP {s['day']:02d}  /  {base['category'].upper()}",115,20,GOLD)
    center(d,s["title"].upper(),180,43)
    accent=("#ff7575" if beat==1 else GREEN if beat>=2 else GOLD)
    if beat==3:
        center(d,"LEARN SMARTER.",405,48,GOLD)
        center(d,"THINK BIGGER.",470,48,GREEN)
        figure(d,360,690,t,beat,GREEN)
    else:
        figure(d,200,620,t,beat,accent)
        # Moving lesson card with episode-specific information.
        x=410+int(8*math.sin(t*2)); y=435
        d.rounded_rectangle((x-80,y,x+225,y+265),radius=28,fill="#162a3b",outline=accent,width=3)
        card=s["cards"][beat]
        f=font(30); lines=[]; line=""
        for w in card.split():
            test=(line+" "+w).strip()
            if line and d.textlength(test,font=f)>265: lines.append(line);line=w
            else: line=test
        lines.append(line)
        for j,l in enumerate(lines): d.text((x+72,y+36+j*40),l,font=f,fill=accent,anchor="mt")
        # Animated object adapted to topic category/prop.
        if base["prop"]=="chart":
            for j in range(4):
                h=int((35+j*16)*(0.85+0.15*math.sin(t*3+j)))
                d.rounded_rectangle((x-45+j*65,y+225-h,x-4+j*65,y+225),radius=7,fill=accent)
        elif base["prop"]=="coin":
            for j in range(3):
                cx=x+5+j*63; cy=y+195+8*math.sin(t*4+j)
                d.ellipse((cx-24,cy-24,cx+24,cy+24),fill=GOLD,outline=WHITE,width=2)
                d.text((cx,cy),"$",font=font(24),fill=NAVY,anchor="mm")
        else:
            for j in range(3):
                cy=y+165+j*22
                d.rounded_rectangle((x-25+j*12,cy,x+180-j*12,cy+13),radius=5,fill=accent)
    # Highlight currently spoken word, using provider timestamps.
    cue=next((c for c in cues if c[0]<=t<=c[1]+.09),None)
    if cue:
        d.rounded_rectangle((48,925,672,1090),radius=24,fill="#14263a")
        chunk=cue[3]; f=font(36); lines=[[]]
        for w in chunk:
            trial=" ".join(z[0] for z in lines[-1]+[w])
            if lines[-1] and d.textlength(trial,font=f)>580: lines.append([w])
            else: lines[-1].append(w)
        for j,line in enumerate(lines):
            total=sum(d.textlength(w[0],font=f) for w in line)+d.textlength(" ",font=f)*(len(line)-1)
            x=(W-total)/2
            for w in line:
                d.text((x,952+j*46),w[0],font=f,fill=GOLD if w[1]<=t<=w[2] else WHITE)
                x+=d.textlength(w[0]+" ",font=f)
    center(d,"@bisastickverse",1135,27,GREEN)
    d.rounded_rectangle((65,1185,655,1194),radius=4,fill="#263b4b")
    d.rounded_rectangle((65,1185,65+max(1,int(590*t/duration)),1194),radius=4,fill=GREEN)
    return im

def render(base,out,story_override=None,frame_override=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    s=story_override if story_override is not None else story(base["day"]); stem=base["id"]
    draw_frame=frame_override or frame
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp); mp3=tmp/"voice.mp3"; wav=tmp/"voice.wav"; music=tmp/"score.wav"
        a=synth(s,mp3); words=words_from_alignment(a); cues,bounds=make_cues(words,s)
        run("ffmpeg","-v","error","-y","-i",mp3,"-ar","48000","-ac","1",wav)
        with wave.open(str(wav)) as f: raw=f.getnframes()/f.getframerate()
        # Preserve all speech; gently retime audio and its exact caption timestamps.
        original=max(raw,words[-1][2]+.25)
        tempo=original/39.5 if original>39.5 else original/30.5 if original<30 else 1.0
        if not .85<=tempo<=1.20:
            raise RuntimeError(f"Narration {original:.2f}s requires excessive tempo change; review script.")
        if tempo!=1.0:
            adjusted=tmp/"retimed.wav"
            run("ffmpeg","-v","error","-y","-i",wav,"-af",f"atempo={tempo:.9f}","-ar","48000","-ac","1",adjusted)
            wav=adjusted
            words=[(word,start/tempo,end/tempo) for word,start,end in words]
            cues,bounds=make_cues(words,s)
        with wave.open(str(wav)) as f: raw=f.getnframes()/f.getframerate()
        duration=math.ceil(max(30,raw,words[-1][2]+.25)*FPS)/FPS
        if not 30<=duration<=40:
            raise RuntimeError(f"Adjusted duration {duration:.2f}s outside target; no publishing.")
        print(f"Narration timing: original={original:.2f}s tempo={tempo:.4f} final={duration:.2f}s",flush=True)
        score(music,duration,bounds,s["day"])
        target=out/(stem+".mp4")
        cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(wav),"-i",str(music),"-filter_complex","[1:a]loudnorm=I=-16:TP=-2:LRA=7,apad[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.84[a]","-map","0:v","-map","[a]","-vf","scale=1080:1920:flags=lanczos","-t",str(duration),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",str(target)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for i in range(round(duration*FPS)): proc.stdin.write(draw_frame(s,base,words,cues,bounds,i/FPS,duration).tobytes())
        finally: proc.stdin.close()
        if proc.wait(): raise RuntimeError("FFmpeg render failed")
        def ts(sec):
            ms=round(sec*1000);return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
        (out/(stem+".srt")).write_text("\n\n".join(f"{i+1}\n{ts(c[0])} --> {ts(c[1])}\n{c[2]}" for i,c in enumerate(cues))+"\n")
        (out/(stem+"-caption.txt")).write_text(base["caption"])
        draw_frame(s,base,words,cues,bounds,0,duration).save(out/(stem+"-cover.jpg"),quality=94)
        (out/(stem+"-report.json")).write_text(json.dumps({"day":s["day"],"duration":duration,"model":MODEL,"voice":VOICE,"aligned_words":len(words),"original_duration":original,"tempo":tempo,"music":"original procedural synthesis","preview":True},indent=2))
        return target

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--day",type=int,choices=range(1,31),default=2);p.add_argument("--out",type=Path,default=Path("premium-preview"));a=p.parse_args()
    base=json.loads((ROOT/"episodes.json").read_text())[a.day-1];print(render(base,a.out))
