"""Original, template-based Bisastickverse media. No external footage."""
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import textwrap
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse

import requests
from PIL import Image, ImageDraw, ImageFont

kind = sys.argv[1]
live = os.getenv("DRY_RUN", "true") == "false"
queue = Path("queue.json")
items = json.loads(queue.read_text())
ledger = json.loads(Path("state.json").read_text())
out = Path("generated" if live else "preview")
out.mkdir(exist_ok=True)
now = dt.datetime.now(dt.timezone.utc)
font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def frame(title, body, footer, phase=0, h=1920):
    im = Image.new("RGB", (1080,h), "#101a2b")
    d = ImageDraw.Draw(im)
    def text(s, y, size, color, width):
        f=ImageFont.truetype(font,size)
        for line in textwrap.wrap(s,width):
            d.text((540,y),line,font=f,fill=color,anchor="mt")
            y+=int(size*1.35)
        return y
    text("BISASTICKVERSE",90,42,"#56e3bb",30)
    y=text(title,230,66,"#ffffff",24)
    y=text(body,y+48,49,"#d1e4f5",31)
    if h==1920:
        x=540+int(55*__import__("math").sin(phase/7))
        cy=1300
        d.ellipse((x-65,cy-210,x+65,cy-80),outline="#56e3bb",width=13)
        d.line((x,cy-80,x,cy+90),fill="#56e3bb",width=13)
        d.line((x-110,cy-10,x,cy-65,x+115,cy-40-int(40*__import__("math").sin(phase/5))),fill="#56e3bb",width=13)
        d.line((x-90,cy+220,x,cy+90,x+90,cy+220),fill="#56e3bb",width=13)
    text(footer,h-200,30,"#a4bed1",48)
    return im

if any(x["type"]==kind and x["id"] not in ledger for x in items):
    print("Existing queue item takes priority."); sys.exit(0)

if kind=="photo":
    feed="https://www.federalreserve.gov/feeds/press_monetary.xml"
    r=requests.get(feed,timeout=30); r.raise_for_status()
    candidates=[]
    for node in ET.fromstring(r.content).findall(".//item"):
        try:
            title=" ".join(node.findtext("title","").split())
            link=node.findtext("link","").strip()
            date=parsedate_to_datetime(node.findtext("pubDate",""))
            age=now-date
            key="fed-"+hashlib.sha256(link.encode()).hexdigest()[:16]
            if title and urlparse(link).hostname=="www.federalreserve.gov" and dt.timedelta(0)<=age<=dt.timedelta(days=3) and key not in ledger and not any(x["id"]==key for x in items):
                candidates.append((date,key,title,link))
        except (ValueError,TypeError): continue
    if not candidates:
        print("No new recent monetary-policy release; skipping."); sys.exit(0)
    date,key,title,link=max(candidates)
    path=out/(key+".jpg")
    frame("FINANCE UPDATE",title,"Federal Reserve | "+date.strftime("%d %b %Y"),h=1350).save(path,quality=92)
    caption=f"Federal Reserve monetary policy update ({date:%d %b %Y}): {title}\nOfficial release: {link}\nFor information only. #Bisastickverse #FinancialNews #FederalReserve"
else:
    lessons=[
      ("Payday vs. bills","Salary arrives. Rent, groceries and bills enter the chat.","Budget before the spending begins."),
      ("The emergency fund","Unexpected expenses do not send calendar invites.","A cash buffer can make surprises easier to manage."),
      ("Inflation explained","Same money. Smaller shopping basket.","Inflation means prices rise on average over time."),
      ("Compound interest","Interest can earn interest of its own.","Time and compounding can change the outcome."),
      ("Diversification","One basket. One very nervous stickman.","Spreading exposure may reduce concentration risk."),
      ("Needs vs. wants","The shopping cart has big dreams.","Pause to separate essentials from extras."),
      ("Debt and interest","The price tag is not always the final cost.","Compare total borrowing costs, not just monthly payments."),
      ("Risk and reward","The stickman wants certainty. Markets disagree.","Returns are uncertain; higher potential returns can involve higher risk.")
    ]
    choices=[(i,t) for i,t in enumerate(lessons) if "lesson-%02d"%i not in ledger and not any(x["id"]=="lesson-%02d"%i for x in items)]
    if not choices:
        print("Original lesson library exhausted; skipping repeats."); sys.exit(0)
    i,(title,body,tip)=choices[0]
    key="lesson-%02d"%i; path=out/(key+".mp4")
    proc=subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","24","-i","-","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart","-crf","24",str(path)],stdin=subprocess.PIPE)
    for n in range(288):
        im=frame(title,body if n<144 else tip,"Money explained | @bisastickverse",phase=n)
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    if proc.wait()!=0: raise RuntimeError("Video render failed")
    caption=f"{title}: {body} {tip} Educational content. #Bisastickverse #Stickman #FinancialLiteracy #Reels"
(out/(key+".txt")).write_text(caption)
if not live:
    print("Preview created:",path); sys.exit(0)
url="https://raw.githubusercontent.com/"+os.environ["GITHUB_REPOSITORY"]+"/main/instagram-automation/"+str(path)
items.append({"id":key,"type":kind,"url":url,"caption":caption})
queue.write_text(json.dumps(items,indent=2)+"\n")
subprocess.run(["git","add",str(path),str(out/(key+".txt")),str(queue)],check=True)
subprocess.run(["git","commit","-m","Generate original Bisastickverse content"],check=True)
subprocess.run(["git","push"],check=True)
