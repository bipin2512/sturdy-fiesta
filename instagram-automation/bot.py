import os, json, time, subprocess, sys
from pathlib import Path
import requests

queue = Path('queue.json')
state = Path('state.json')
items = json.loads(queue.read_text())
ledger = json.loads(state.read_text())
kind = sys.argv[1] if len(sys.argv)>1 else 'reel'
item = next((x for x in items if x['type']==kind and x['id'] not in ledger), None)
if not item:
    print('No unpublished content queued.'); sys.exit(0)
if os.getenv('DRY_RUN','true').lower() != 'false':
    print('Dry run:', item['id'], kind); sys.exit(0)
if not item['url'].startswith('https://'):
    raise ValueError('A public HTTPS media URL is required')
base = 'https://graph.instagram.com/' + os.environ['IG_API_VERSION']
account = os.environ['IG_USER_ID']
headers = {'Authorization': 'Bearer ' + os.environ['IG_ACCESS_TOKEN']}
def call(method, path, **kwargs):
    r = requests.request(method, f'{base}/{path}', headers=headers, timeout=60, **kwargs)
    if not r.ok: raise RuntimeError(f'Instagram API HTTP {r.status_code}; inspect app permissions and media')
    return r.json()
def save():
    state.write_text(json.dumps(ledger, indent=2)+'\n')
    subprocess.run(['git','add',str(state)],check=True)
    subprocess.run(['git','commit','-m','Update publishing ledger'],check=True)
    subprocess.run(['git','push'],check=True)
params = {'caption':item['caption']}
params.update({'media_type':'REELS','video_url':item['url']} if kind=='reel' else {'image_url':item['url']})
container = call('POST',f'{account}/media',data=params)['id']
for _ in range(40):
    status = call('GET',container,params={'fields':'status_code'})['status_code']
    if status=='FINISHED': break
    if status in ('ERROR','EXPIRED'): raise RuntimeError(status)
    time.sleep(15)
else: raise TimeoutError('Media processing timed out')
ledger[item['id']]={'status':'pending_publish','container':container}
save()
result=call('POST',f'{account}/media_publish',data={'creation_id':container})
ledger[item['id']]={'status':'published','media_id':result['id']}
save()
print('Published:',item['id'])
