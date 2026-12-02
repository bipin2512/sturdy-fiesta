"""Daylight pilot; single narration, purposeful gestures, scene-specific environments."""
import argparse,json,sys,math
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from premium import engine
from motion import research,pilot
from daylight import cast
INK="#172331"; GREEN="#137f48"; GOLD="#ffd322"; BLUE="#3189d6"
@lru_cache(maxsize=8)
def environment(kind):
    im=Image.new("RGB",(720,1280),"#fffcf2");d=ImageDraw.Draw(im)
    d.rectangle((0,230,720,850),fill="#f5eee2")
    d.rectangle((0,850,720,1280),fill="#e8dac7")
    d.rounded_rectangle((55,240,665,655),radius=20,fill="#bfe5fa",outline="#9db6c7",width=9)
    for x in range(95,650,95):
        h=55+(x*7)%155
        d.rectangle((x,625-h,x+55,625),fill="#9bc8dd")
        for yy in range(635-h,605,22):
            d.rectangle((x+10,yy,x+20,yy+10),fill="#d5efff")
    for x in (260,465):d.line((x,247,x,650),fill="#f8fcff",width=10)
    d.line((60,440,660,440),fill="#f8fcff",width=9)
    d.ellipse((490,265,565,340),fill="#fff4b8")
    for x in (55,655):
        d.rounded_rectangle((x-28,790,x+28,865),radius=10,fill="#aebdca")
        for j in range(5):
            xx=x+(j-2)*16; yy=735-abs(j-2)*12
            d.line((x,805,xx,yy),fill="#469b59",width=5)
            d.ellipse((xx-16,yy-25,xx+16,yy+14),fill="#69bd75")
    if kind=="home":
        d.rounded_rectangle((78,690,640,825),radius=25,fill="#c6d9d3",outline="#92b7ae",width=3)
        d.rounded_rectangle((110,715,340,790),radius=16,fill="#e3efea")
        d.rounded_rectangle((365,715,610,790),radius=16,fill="#e3efea")
    elif kind=="business":
        d.rounded_rectangle((115,270,605,410),radius=12,fill="#fff5ce",outline="#b77843",width=7)
        d.text((360,310),"BUSINESS",font=cast.font(38),fill=INK,anchor="mt")
        for i in range(7):d.rectangle((115+i*70,410,184+i*70,450),fill="#df7656" if i%2==0 else "#fff8eb")
    else:
        d.rounded_rectangle((86,695,635,815),radius=24,fill="#d4f5e4",outline="#96c6b4",width=3)
    return im
@lru_cache(maxsize=1)
def brand_logo():
    path=Path(__file__).with_name("brand-logo.png")
    if not path.is_file():
        return None
    with Image.open(path) as source:
        logo=source.convert("RGBA")
        logo.thumbnail((84,84),Image.Resampling.LANCZOS)
        return logo
def envelope(t,start,hold=.9):
    x=t-start
    return cast.ease(x/.35)*cast.ease((hold+.7-x)/.45) if 0<=x<=hold+.7 else 0
def label(d,text,x,y,size=26,color=INK,maxw=560):
    f=cast.font(size); line=""; lines=[]
    for w in text.split():
        q=(line+" "+w).strip()
        if line and d.textlength(q,font=f)>maxw:lines.append(line);line=w
        else:line=q
    if line:lines.append(line)
    for l in lines:d.text((x,y),l,font=f,fill=color,anchor="mt");y+=int(size*1.25)
def panel(d,beat,s,t,local):
    x,y=360,370
    d.rounded_rectangle((95,290,625,475),radius=25,fill="#ffffff",outline="#a9c4cd",width=3)
    label(d,s["cards"][beat] if beat<3 else "GIVE EVERY DIRHAM A PURPOSE" if s["day"]==2 else "LEARN SMARTER. THINK BIGGER.",x,310,30,maxw=485)
    if s["day"]==2 and beat<3:
        if beat==0:
            d.rounded_rectangle((270,360,450,455),radius=12,fill="#d4f5e4",outline=GREEN,width=3)
            label(d,"SALARY RECEIVED",360,385,21,GREEN,165)
        elif beat==1:
            for i,name in enumerate(("RENT","CARD","BILLS")):
                yy=365+int(20*(1-cast.ease((local-i*.35)/.4)))
                d.rounded_rectangle((135+i*150,yy,265+i*150,yy+70),radius=10,fill="#fff1e6",outline="#c77b60",width=2)
                label(d,name,200+i*150,yy+20,22)
        else:
            for i,(name,col) in enumerate((("ESSENTIALS","#3189d6"),("SAVE","#19bd58"),("SPEND","#d99a22"))):
                d.rounded_rectangle((120+i*165,385,268+i*165,445),radius=12,fill=col)
                label(d,name,194+i*165,403,17,"#ffffff")
    else:
        for i in range(4):
            h=round((20+i*13)*cast.ease(local/.8))
            d.rounded_rectangle((242+i*65,450-h,282+i*65,450),radius=5,fill=GREEN if beat!=1 else "#e79b6d")
def draw(s,base,words,cues,bounds,t,duration):
    beat=max(i for i,b in enumerate(bounds) if t>=b);local=t-bounds[beat]
    spec=s["scenes"][beat]; kind="home" if s["day"]==2 else "business" if s["day"] in (10,17,25) else "studio"
    im=environment(kind).copy();d=ImageDraw.Draw(im)
    panel(d,beat,s,t,local)
    actor=spec["actor"];partner=spec.get("partner")
    action=envelope(local,.65,1.15)
    # One deliberate second explanatory emphasis, not a looping gesture.
    if spec["gesture"] in ("explain","point","count") and local>4:
        action=max(action,envelope(local,4.1,.65)*.7)
    talking=any(w[1]<=t<=w[2] for w in words)
    gesture=spec["gesture"]
    if gesture=="celebrate":gesture="thumbs"
    if gesture=="walk":gesture="explain"
    if partner:
        cast.rig(im,partner,530,690,1.03,t+.2,"think",False,-1,action=.18*envelope(local,2,.55))
        cast.rig(im,actor,205,675,1.18,t,gesture,talking,1,action=action)
    else:cast.rig(im,actor,360,670,1.25,t,gesture,talking,1,action=action)
    # Slow, bounded push-in of the scene, keeping titles and captions fixed.
    zoom=1+.025*cast.ease(local/5)
    nw,nh=round(720*zoom),round(1280*zoom)
    im=im.resize((nw,nh),Image.Resampling.BICUBIC).crop(((nw-720)//2,(nh-1280)//2,(nw-720)//2+720,(nh-1280)//2+1280))
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,720,225),fill="#fffcf2")
    logo=brand_logo()
    if logo is not None:
        # Fixed upper-right header, separate from the animated scene.
        im.paste(logo,(664-logo.width,92),logo)
    else:
        # Preserve existing production until the original asset is uploaded.
        label(d,"BISASTICKVERSE",360,48,25,GREEN)
        label(d,s["title"].upper(),360,102,39)
    d.rounded_rectangle((50,940,670,1090),radius=22,fill="#ffffff",outline="#c8d8d9",width=2)
    cue=next((c for c in cues if c[0]<=t<=c[1]+.09),None)
    if cue:
        f=cast.font(32);lines=[[]]
        for w in cue[3]:
            if lines[-1] and d.textlength(" ".join(z[0] for z in lines[-1]+[w]),font=f)>570:lines.append([])
            lines[-1].append(w)
        for j,line in enumerate(lines):
            x=(720-d.textlength(" ".join(w[0] for w in line),font=f))/2
            for w in line:
                d.text((x,966+j*40),w[0],font=f,fill=GREEN if w[1]<=t<=w[2] else INK)
                x+=d.textlength(w[0]+" ",font=f)
    if s.get("source_label"):label(d,s["source_label"],360,1105,18)
    if logo is None: label(d,"@bisastickverse",360,1150,25,GREEN)
    d.rounded_rectangle((65,1190,655,1198),radius=4,fill="#cfdfdd")
    d.rounded_rectangle((65,1190,65+max(1,int(590*t/duration)),1198),radius=4,fill=GREEN)
    return im

def render(base,out,dynamic=True):
    """Production entry point; keep source metadata consistent with rendered story."""
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    slot=base["day"]
    report=research.research() if dynamic else {"mode":"fixed","candidates":[]}
    # Reuse the chosen story for both platforms when Instagram has already stored it.
    shared=ROOT/"season_media"/(base["id"]+"-selected-story.json")
    if shared.exists():
        selected=json.loads(shared.read_text())
        if selected.get("slot")==slot:
            s=selected
        else:
            raise RuntimeError("Shared story slot mismatch")
    else:
        used=[]
        for old in (ROOT/"season_media").glob("*-selected-story.json"):
            try:
                previous=json.loads(old.read_text())
                if previous.get("source"):used.append(previous["source"]["url"])
            except (ValueError,KeyError):continue
        s=research.choose(slot,pilot.stories(),report,used_urls=used) if dynamic else pilot.stories()[slot-1]
    base["title"]=s["title"]
    base["caption"]=s["title"]+"\nEducational content, not individualized financial advice.\n#BiSaStickVerse #FinancialEducation"
    if s.get("source"):base["caption"]+="\nSource: "+s["source"]["url"]
    if shared.exists() and (brand_logo() is None or s.get("branding_version")=="daylight-logo-v1"):
        existing=shared.with_name(base["id"]+".mp4")
        if existing.exists() and existing.stat().st_size>1000:
            import shutil
            target=out/existing.name
            if target.resolve()!=existing.resolve():shutil.copy2(existing,target)
            return target
    if brand_logo() is not None: s["branding_version"]="daylight-logo-v1"
    result=engine.render(base,out,story_override=s,frame_override=draw)
    (out/(base["id"]+"-selected-story.json")).write_text(json.dumps(s,indent=2))
    (out/(base["id"]+"-research-report.json")).write_text(json.dumps(report,indent=2))
    return result

def validate_all():
    for s in pilot.stories():
        for beat in range(4):
            for offset in (.1,1.2,5.5):
                im=draw(s,{},[],[],[0,8,16,24],beat*8+offset,32)
                assert im.size==(720,1280)
    print("V5: all 30 stories, 120 scenes, 360 test frames validated.")

def main():
    p=argparse.ArgumentParser();p.add_argument("--dynamic",action="store_true");p.add_argument("--out",type=Path,default=Path("daylight-preview"));p.add_argument("--frames-only",action="store_true");a=p.parse_args()
    out=a.out;out.mkdir(parents=True,exist_ok=True)
    base=json.loads((ROOT/"episodes.json").read_text())[1]
    report=research.research() if a.dynamic else {"mode":"fixed_pilot","candidates":[]}
    s=research.choose(2,pilot.stories(),report) if a.dynamic else pilot.stories()[1]
    (out/"research-report.json").write_text(json.dumps(report,indent=2))
    (out/"selected-story.json").write_text(json.dumps(s,indent=2))
    for i in range(4):
        for t in (i*8+.1,i*8+1,i*8+5):
            im=draw(s,base,[],[],[0,8,16,24],t,32)
            assert im.size==(720,1280)
        im.save(out/f"scene-{i+1}.jpg",quality=92)
    if not a.frames_only:
        b=dict(base);b["title"]=s["title"]
        if s.get("source"):b["caption"]=s["title"]+"\nSource: "+s["source"]["url"]
        print(engine.render(b,out,story_override=s,frame_override=draw))
if __name__=="__main__":main()
