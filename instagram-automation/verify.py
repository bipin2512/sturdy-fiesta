import os
import re
import sys
import requests

required = ("IG_USER_ID", "IG_ACCESS_TOKEN", "IG_API_VERSION")
missing = [key for key in required if not os.getenv(key)]
if missing:
    sys.exit("Missing GitHub Actions settings: " + ", ".join(missing))
version = os.environ["IG_API_VERSION"]
account = os.environ["IG_USER_ID"]
if not re.fullmatch(r"v\d+\.\d+", version) or not account.isdigit():
    sys.exit("Invalid API version or account ID format.")
base = f"https://graph.instagram.com/{version}"
headers = {"Authorization": "Bearer " + os.environ["IG_ACCESS_TOKEN"]}
try:
    response = requests.get(f"{base}/{account}", headers=headers,
                            params={"fields":"id,username"}, timeout=30)
except requests.RequestException:
    sys.exit("Instagram connection failed; no credentials displayed.")
if not response.ok:
    sys.exit(f"Instagram account verification failed (HTTP {response.status_code}). Check token, account ID, API version and permissions.")
if response.json().get("username", "").lower() != "bisastickverse":
    sys.exit("Account mismatch. No publishing permitted.")
print("Verified Instagram account: @bisastickverse")
