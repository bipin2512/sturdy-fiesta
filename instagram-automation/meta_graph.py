"""Facebook Graph API client. Never log token values or raw API responses."""
import os
import re
import requests

class GraphError(RuntimeError):
    pass

def settings():
    vals = {k: os.getenv(k, "").strip() for k in ("IG_USER_ID","IG_ACCESS_TOKEN","IG_API_VERSION")}
    missing = [k for k,v in vals.items() if not v]
    if missing:
        raise GraphError("Missing GitHub Actions settings: " + ", ".join(missing))
    if not re.fullmatch(r"v\d+\.\d+", vals["IG_API_VERSION"]) or not vals["IG_USER_ID"].isdigit():
        raise GraphError("Invalid API version or Instagram numeric ID format.")
    return vals

def connect():
    cfg = settings()
    account = cfg["IG_USER_ID"]
    base = "https://graph.facebook.com/" + cfg["IG_API_VERSION"]
    headers = {"Authorization": "Bearer " + cfg["IG_ACCESS_TOKEN"]}
    def api(method, path, **kwargs):
        try:
            r = requests.request(method, base + "/" + path, headers=headers, timeout=60, **kwargs)
        except requests.RequestException:
            raise GraphError("Facebook Graph network request failed.") from None
        try:
            result = r.json()
        except ValueError:
            raise GraphError(f"Facebook Graph HTTP {r.status_code}: non-JSON response.") from None
        if not r.ok or "error" in result:
            err = result.get("error", {})
            code = err.get("code"); sub = err.get("error_subcode")
            safe = lambda x: str(x) if isinstance(x,int) else "unknown"
            hint = {190:"Token invalid, expired or revoked; regenerate it.",10:"Check app access and assigned asset permissions.",200:"Check Instagram/Page publishing permissions and asset assignment.",100:"Check Instagram account ID, linked Page, API version and requested endpoint."}.get(code,"Check Meta app settings, token and linked assets.")
            raise GraphError(f"Facebook Graph HTTP {r.status_code}; Meta code {safe(code)}, subcode {safe(sub)}. {hint}")
        return result
    profile = api("GET", account, params={"fields":"id,username"})
    if str(profile.get("id")) != account or profile.get("username","").lower() != "bisastickverse":
        raise GraphError("Account mismatch. No publishing permitted.")
    print("Verified Instagram account: @bisastickverse via Facebook Graph API")
    return account, api

def verify_publishing_access(account, api):
    api("GET", account + "/content_publishing_limit", params={"fields":"quota_usage,config"})
    print("Publishing quota endpoint accessible. Actual upload still requires a live test.")
