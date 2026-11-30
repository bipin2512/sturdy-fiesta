import os,json,subprocess,sys,time,re
from pathlib import Path
import requests
from render import render
P=Path(__file__).resolve().parent
os.chdir(P)
episodes=json.loads(Path('episodes.json').read_text())
assert len(episodes)==30 and len({t['id'] for t in episodes})==30 and [t['day'] for t in episodes]==list(range(1,31))
state=Path('season_state.json'); ledger=json.loads(state.read_text()) if state.exists() else {}
live=os.getenv('LIVE')=='true'; day=os.getenv('DAY','0').strip()
if live and any(v.get('status')=='pending_publish' for v in ledger.values()):
 sys.exit('Uncertain previous publish: reconcile the ledger before continuing.')
item=next((t for t in episodes if t['day']==int(day)),None) if day and day!='0' else next((t for t in episodes if t['id'] not in ledger),None)
if not item:
 print('Season complete or invalid day.');sys.exit(0)
key=item['id'];out=Path('season_media' if live else 'season_preview')
if live and key in ledger:sys.exit('Episode already recorded; inspect ledger before retrying.')
if live:
 version=os.getenv('IG_API_VERSION','');account=os.getenv('IG_USER_ID','');token=os.getenv('IG_ACCESS_TOKEN','')
 if not (re.fullmatch(r'v\d+\.\d+',version) and account.isdigit() and token):sys.exit('Missing or invalid Instagram settings.')
 base='https://graph.instagram.com/'+version; headers={'Authorization':'Bearer '+token}
 def api(method,path,**kw):
  r=requests.request(method,base+'/'+path,headers=headers,timeout=60,**kw)
  if not r.ok:raise RuntimeError(f'Instagram API HTTP {r.status_code}')
  return r.json()
 if api('GET',account,params={'fields':'username'}).get('username','').lower()!='bisastickverse':sys.exit('Wrong Instagram account; stopped.')
video=render(item,out)
if not live:sys.exit(0)
def commit(paths,message):
 subprocess.run(['git','add',*map(str,paths)],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','commit','-m',message],check=True);subprocess.run(['git','push'],check=True)
commit(list(out.glob(key+'*')),'Render original Reel '+key)
sha=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();url=f'https://raw.githubusercontent.com/{os.environ["GITHUB_REPOSITORY"]}/{sha}/instagram-automation/{video.as_posix()}'
for _ in range(12):
 try:
  if requests.head(url,timeout=15,allow_redirects=True).ok:break
 except requests.RequestException:pass
 time.sleep(5)
else:sys.exit('Public media URL unavailable; stopped.')
container=api('POST',account+'/media',data={'media_type':'REELS','video_url':url,'caption':item['caption']})['id']
for _ in range(40):
 status=api('GET',container,params={'fields':'status_code'})['status_code']
 if status=='FINISHED':break
 if status in ('ERROR','EXPIRED'):sys.exit('Media processing failed.')
 time.sleep(15)
else:sys.exit('Media processing timed out.')
ledger[key]={'status':'pending_publish','container':container};state.write_text(json.dumps(ledger,indent=2)+'\n');commit([state],'Record pending Reel '+key)
result=api('POST',account+'/media_publish',data={'creation_id':container});ledger[key]={'status':'published','media_id':result['id']};state.write_text(json.dumps(ledger,indent=2)+'\n');commit([state],'Record published Reel '+key);print('Instagram accepted media:',result['id'])
