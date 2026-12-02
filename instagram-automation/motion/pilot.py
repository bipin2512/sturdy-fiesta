"""Motion V3 / research V4 pilot. Existing publisher credentials are never used here."""
import argparse, json, re, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from premium import engine
from motion import rig, research
def stories():
    return json.loads((ROOT/"motion/stories.json").read_text())
def draw(s,base,words,cues,bounds,t,duration):
    beat=max(i for i,b in enumerate(bounds) if t>=b); local=t-bounds[beat]
    im=Image.new("RGB",(720,1280),engine.NAVY); d=ImageDraw.Draw(im)
    for y in range(150,1200,100): d.line((0,y,720,y),fill="#142638")
    d.rounded_rectangle((30,40,690,1230),radius=30,outline="#345047",width=2)
    engine.center(d,"BISASTICKVERSE",65,28,engine.GREEN)
    engine.center(d,f"EP {s.get('slot',s['day']):02d} / MONEY STORIES",110,20,engine.GOLD)
    engine.center(d,s["title"].upper(),165,38)
    speaking=any(w[1]<=t<=w[2] for w in words)
    spec=s["scenes"][beat]
    if beat<3:
        rig.props(im,spec["prop"],beat,t,local,s["cards"][beat],bool(spec.get("partner")))
    else: engine.center(d,"LEARN SMARTER. THINK BIGGER.",310,30,engine.GOLD)
    rig.scene(im,s,beat,t,local,duration,speaking)
    cue=next((c for c in cues if c[0]<=t<=c[1]+.09),None)
    if cue:
        d.rounded_rectangle((45,950,675,1090),radius=22,fill="#14263a")
        f=rig.font(32); lines=[[]]
        for w in cue[3]:
            trial=" ".join(z[0] for z in lines[-1]+[w])
            if lines[-1] and d.textlength(trial,font=f)>580: lines.append([w])
            else: lines[-1].append(w)
        for j,line in enumerate(lines):
            total=d.textlength(" ".join(w[0] for w in line),font=f);x=(720-total)/2
            for w in line:
                d.text((x,974+j*40),w[0],font=f,fill=engine.GOLD if w[1]<=t<=w[2] else engine.WHITE)
                x+=d.textlength(w[0]+" ",font=f)
    if s.get("source_label"): engine.center(d,s["source_label"],1110,18,engine.WHITE)
    engine.center(d,"@bisastickverse",1155,24,engine.GREEN)
    d.rounded_rectangle((60,1200,660,1208),radius=4,fill="#263b4b")
    d.rounded_rectangle((60,1200,60+max(1,int(600*t/duration)),1208),radius=4,fill=engine.GREEN)
    return im
def validate():
    ss=stories(); assert len(ss)==30 and [s["day"] for s in ss]==list(range(1,31))
    assert sum(i%10 not in (4,7,0) for i in range(1,31))==21
    for s in ss:
        assert len(s["beats"])==len(s["scenes"])==len(s["tags"])==4
        assert len(s["cards"])==3
        assert not re.search(r"\b(Broke|Guru|Crypto)\b"," ".join(s["beats"]))
        for x in s["scenes"]:
            assert x["actor"] in rig.CAST and x["gesture"] in rig.GESTURES
            assert x.get("partner") is None or x["partner"] in rig.CAST
        # Test actual frame construction and motion for every scene, without API spend.
        b={"category":"education"};bounds=[0,8,16,24]
        for t in (1,2,9,10,17,18,25,26):
            im=draw(s,b,[],[],bounds,t,32); assert im.size==(720,1280)
    print("30 stories / 120 scene configurations / 240 test frames validated")
def render(base,out,dynamic=False):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);slot=base["day"]
    report=research.research() if dynamic else {"candidates":[],"mode":"fixed_character_pilot"}
    s=research.choose(slot,stories(),report) if dynamic else stories()[slot-1]
    (out/"research-report.json").write_text(json.dumps(report,indent=2))
    (out/"selected-story.json").write_text(json.dumps(s,indent=2))
    b=dict(base);b["title"]=s["title"]
    if s.get("source"): b["caption"]=s["title"]+"\nEducational content, not individualized financial advice.\nSource: "+s["source"]["url"]+"\n#BiSaStickVerse #FinancialEducation"
    return engine.render(b,out,story_override=s,frame_override=draw)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--day",type=int,choices=range(1,31),default=2);p.add_argument("--out",type=Path,default=Path("motion-preview"));p.add_argument("--dynamic",action="store_true");p.add_argument("--validate",action="store_true");a=p.parse_args()
    if a.validate: validate()
    else: print(render(json.loads((ROOT/"episodes.json").read_text())[a.day-1],a.out,a.dynamic))
