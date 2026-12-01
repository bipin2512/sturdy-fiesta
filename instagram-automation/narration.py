"""Natural narration for both Shorts and Reels. Never fall back to robotic speech."""
import os
import re
import subprocess
from pathlib import Path
import requests

def narrate(text, wav):
    key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    voice = os.getenv("ELEVENLABS_VOICE_ID", "").strip()
    if not key or not re.fullmatch(r"[A-Za-z0-9_-]{8,128}", voice):
        raise RuntimeError("Natural narration not configured: set ELEVENLABS_API_KEY secret and ELEVENLABS_VOICE_ID variable. No robotic fallback.")
    try:
        response = requests.post(
            "https://api.elevenlabs.io/v1/text-to-speech/" + voice,
            params={"output_format":"mp3_44100_128"},
            headers={"xi-api-key":key,"Accept":"audio/mpeg"},
            json={"text":text,"model_id":"eleven_multilingual_v2",
                  "voice_settings":{"stability":0.55,"similarity_boost":0.75,"style":0.15,"use_speaker_boost":True}},
            timeout=(10,90))
    except requests.RequestException:
        raise RuntimeError("Natural narration network error.") from None
    if not response.ok or not response.headers.get("Content-Type","").startswith("audio/"):
        raise RuntimeError(f"Natural narration API HTTP {response.status_code}. Check key, voice access and credit balance.")
    mp3 = Path(wav).with_suffix(".mp3")
    mp3.write_bytes(response.content)
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(mp3),"-af","loudnorm=I=-16:TP=-1.5:LRA=7","-ar","48000","-ac","1","-c:a","pcm_s16le",str(wav)],check=True)
    if Path(wav).stat().st_size < 4800:
        raise RuntimeError("Narration output too short.")
