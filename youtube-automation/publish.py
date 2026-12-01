import os, json, sys, subprocess
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "instagram-automation"))
from render import render

def main():
    mode = os.getenv("YT_MODE", "verify")
    if mode not in ("verify", "private", "public"):
        raise ValueError("Invalid upload mode.")
    names = ("YT_CLIENT_ID","YT_CLIENT_SECRET","YT_REFRESH_TOKEN")
    missing = [k for k in names if not os.getenv(k, "").strip()]
    if missing:
        sys.exit("Missing GitHub secrets: " + ", ".join(missing))
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"].strip(),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YT_CLIENT_ID"].strip(),
        client_secret=os.environ["YT_CLIENT_SECRET"].strip())
    creds.refresh(Request())
    youtube = build("youtube", "v3", credentials=creds, cache_discovery=False)
    channels = youtube.channels().list(part="id,snippet", mine=True, maxResults=50).execute().get("items", [])
    expected = os.getenv("YT_CHANNEL_ID", "").strip()
    matching = [c for c in channels if (c["id"] == expected if expected else c["snippet"].get("customUrl", "").lower().rstrip("/") == "@bisastickverse")]
    if len(channels) != 1 or len(matching) != 1:
        sys.exit("Channel identity not confirmed. Check authorized account and YT_CHANNEL_ID.")
    channel = matching[0]
    print("Verified YouTube channel:", channel["snippet"]["title"], channel["id"])
    if mode == "verify":
        return
    if not expected:
        sys.exit("Set YT_CHANNEL_ID to the verified channel ID before uploading.")
    ledger_path = ROOT / "youtube-automation" / "state.json"
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {}
    if any(v["status"] == "pending" for v in ledger.values()):
        sys.exit("Previous upload uncertain. Reconcile ledger with YouTube Studio before retrying.")
    if mode == "public" and not any(v["status"] == "uploaded" and v["privacy"] == "private" for v in ledger.values()):
        sys.exit("Private upload test required first.")
    episodes = json.loads((ROOT / "instagram-automation" / "episodes.json").read_text())
    day = int(os.getenv("YT_DAY","0"))
    item = next((x for x in episodes if (x["day"] == day if day else x["id"] not in ledger)), None)
    if item is None:
        print("No eligible episode.")
        return
    key = item["id"]
    def save():
        ledger_path.write_text(json.dumps(ledger, indent=2)+"\n")
        subprocess.run(["git","-C",str(ROOT),"add",str(ledger_path)],check=True)
        subprocess.run(["git","-C",str(ROOT),"commit","-m","YouTube upload ledger"],check=True)
        subprocess.run(["git","-C",str(ROOT),"push"],check=True)
    if key in ledger:
        print("Episode already recorded. No duplicate upload. Manage private test visibility in Studio.")
        return
    out = ROOT / "youtube-preview"
    video = render(item,out)
    ledger[key] = {"status":"pending","privacy":mode}
    save()
    request = youtube.videos().insert(part="snippet,status", body={
        "snippet":{"title":item["title"][:90]+" #Shorts","description":item["caption"]+"\n#Shorts","categoryId":"27"},
        "status":{"privacyStatus":mode,"selfDeclaredMadeForKids":False}},
        media_body=MediaFileUpload(str(video),mimetype="video/mp4",resumable=True))
    response = request.execute(num_retries=0)
    ledger[key] = {"status":"uploaded","privacy":mode,"video_id":response["id"]}
    save()
    print("YouTube accepted video:",response["id"],"privacy:",mode)

if __name__ == "__main__":
    try:
        main()
    except HttpError as exc:
        sys.exit("YouTube API HTTP "+str(exc.resp.status)+". Check API, OAuth scopes, quota and channel access. No credentials printed.")
    except Exception as exc:
        sys.exit("YouTube workflow stopped: "+type(exc).__name__+". Check credentials, rendering and ledger. No raw exception printed.")
