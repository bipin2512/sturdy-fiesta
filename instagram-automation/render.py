import argparse,json,math,subprocess,tempfile,wave
from pathlib import Path
from narration import narrate
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
W,H=1080,1920
NAVY='#0B1220'; GOLD='#FFC534'; GREEN='#00B36B'; WHITE='#FFFFFF'
def font(n): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def text(d,s,y,size,color=WHITE,maxw=870):
 f=font(size); lines=[]; line=''
 for word in s.split():
  test=(line+' '+word).strip()
  if d.textlength(test,font=f)>maxw and line: lines.append(line);line=word
  else: line=test
 lines.append(line)
 for line in lines: d.text((540,y),line,font=f,fill=color,anchor='mt');y+=int(size*1.32)
 return y
def character(d,name,x,y,phase,scale=1):
 def pt(a,b):return (int(x+a*scale),int(y+b*scale))
 def ln(coords,c=WHITE,w=15):d.line([pt(*v) for v in coords],fill=c,width=max(2,int(w*scale)),joint='curve')
 def ell(a,b,c,e,fill,outline=None,w=4):d.ellipse((*pt(a,b),*pt(c,e)),fill=fill,outline=outline,width=max(1,int(w*scale)))
 accent={'Bisa':GREEN,'Broke':'#FF6868','Guru':GOLD,'Crypto':GOLD}[name]
 if name=='Crypto':d.polygon([pt(-120,20),pt(0,-155),pt(120,20),pt(115,230),pt(-115,230)],fill='#34345D',outline=GOLD,width=int(5*scale))
 if name=='Bisa':d.rounded_rectangle((*pt(-125,30),*pt(-30,180)),radius=int(24*scale),fill=GREEN)
 ell(-88,-110,88,66,WHITE,'#111827',8)
 ell(-41,-48,-20,-17,'#111827');ell(20,-48,41,-17,'#111827')
 if name=='Guru':
  ell(-55,-62,-8,-7,None,GOLD,7);ell(8,-62,55,-7,None,GOLD,7);ln([(-8,-34),(8,-34)],GOLD,6)
  d.polygon([pt(-40,22),pt(40,22),pt(0,110)],fill=WHITE,outline='#111827')
 if name=='Broke':d.arc((*pt(-30,8),*pt(30,54)),180,360,fill='#111827',width=int(7*scale))
 else:d.arc((*pt(-35,-8),*pt(35,34)),0,180,fill='#111827',width=int(7*scale))
 ln([(0,66),(0,230)],accent,28);ln([(0,100),(-95,160),(-130,110+15*math.sin(phase))],WHITE);ln([(0,100),(100,145),(140,70+25*math.sin(phase))],WHITE);ln([(0,230),(-65,330)],WHITE);ln([(0,230),(65,330)],WHITE)
def frame(t,scene,phase=0,cover=False):
 im=Image.new('RGB',(W,H),NAVY);d=ImageDraw.Draw(im)
 for i in range(12):
  y=100+i*150;d.line((0,y,W,y),fill='#142338',width=2)
 d.rounded_rectangle((45,55,1035,1865),radius=45,outline='#27435A',width=4)
 text(d,'BISASTICKVERSE',125,42,GREEN);text(d,t['category'].upper(),205,35,GOLD)
 text(d,t['title'].upper(),315,70)
 if t['prop']=='meet':
  for i,n in enumerate(['Bisa','Broke','Guru','Crypto']):character(d,n,180+i*240,940+10*math.sin(phase+i),phase+i,.65)
 else:
  character(d,t['character'],420,925+12*math.sin(phase),phase,1.15)
  x,y=790,1040
  if t['prop']=='chart':
   for i in range(4):d.rounded_rectangle((x-100+i*50,y-50-i*55,x-64+i*50,y+110),radius=8,fill=GREEN if i%2 else GOLD)
  elif t['prop']=='coin':
   d.ellipse((x-100,y-100,x+100,y+100),fill=GOLD,outline='#FFF0A0',width=9);d.text((x,y),'$',font=font(100),fill=NAVY,anchor='mm')
  else:
   d.rounded_rectangle((x-115,y-75,x+115,y+80),radius=20,fill='#203B50',outline=GOLD,width=7);d.text((x,y),'AED' if t['prop']=='wallet' else 'BUY',font=font(42),fill=GOLD,anchor='mm')
 if not cover:
  d.rounded_rectangle((75,1400,1005,1680),radius=30,fill='#182B40');text(d,t['storyboard'][scene]['voice'],1430,45,WHITE,850)
 else:text(d,'MONEY. MARKETS. LIFE.',1470,52,GOLD)
 text(d,'@bisastickverse',1740,38,GREEN)
 return im
def render(t,out):
 import os
 if os.getenv('BISA_DAYLIGHT_V5','false') == 'true':
  from daylight.pilot import render as daylight_render
  return daylight_render(t,out,dynamic=True)
 if os.getenv('BISA_PREMIUM_V2_APPROVED','false') == 'true':
  from premium.engine import render as premium_render
  return premium_render(t,out)
 out.mkdir(parents=True,exist_ok=True); stem=t['id'];frame(t,0,cover=True).save(out/f'{stem}-cover.jpg',quality=93)
 (out/f'{stem}-caption.txt').write_text(t['caption'])
 with tempfile.TemporaryDirectory() as td:
  temp=Path(td); clips=[]
  for i,scene in enumerate(t['storyboard']):
   audio=temp/f'{i}.wav';narrate(scene['voice'],audio)
   with wave.open(str(audio)) as f: seconds=f.getnframes()/f.getframerate()
   duration=max(3,seconds+.4); n=math.ceil(duration*24);duration=n/24
   clip=temp/f'{i}.mp4'; cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i',str(audio),'-af','apad','-t',str(duration),'-c:v','libx264','-preset','ultrafast','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-ac','2','-movflags','+faststart',str(clip)]
   proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
   for j in range(n):proc.stdin.write(frame(t,i,j/6).tobytes())
   proc.stdin.close()
   if proc.wait():raise RuntimeError('FFmpeg failed')
   clips.append(clip)
  listing=temp/'list.txt';listing.write_text(''.join(f"file '{c}'\n" for c in clips));subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing),'-c','copy','-movflags','+faststart',str(out/f'{stem}.mp4')],check=True)
 return out/f'{stem}.mp4'
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--day',type=int,default=1);ap.add_argument('--out',type=Path,default=P/'preview');args=ap.parse_args();data=json.loads((P/'episodes.json').read_text());assert 1<=args.day<=30;render(data[args.day-1],args.out)
