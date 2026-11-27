# Instagram publisher
Prefer a private repository. This repository is currently public; do not commit private media or credentials. Use a professional account and Meta Instagram Login with instagram_business_basic and instagram_business_content_publish permissions. Set Actions secrets IG_USER_ID and IG_ACCESS_TOKEN and Actions variable IG_API_VERSION to the supported API version (including v prefix) in this repository. 

Add your own media with public HTTPS direct URLs to queue.json:
```json
[{"id":"photo-001","type":"photo","url":"https://example.com/photo.jpg","caption":"New photo"},{"id":"reel-001","type":"reel","url":"https://example.com/video.mp4","caption":"New reel"}]
```
Replace sample URLs; use unique IDs and media you have permission to publish. Queue contents and state are visible in public repositories. Run Actions > Instagram publishing > Run workflow with publish unchecked first. Dry run only checks queue selection; it does not validate credentials. Set Actions variable ENABLE_PUBLISHING to true when ready, then run manually with publish checked. Scheduled runs are 12:15 and 19:15 Dubai time, subject to GitHub delays. Empty queue does nothing. Renew tokens before expiry. If state.json has pending_publish, reconcile against Instagram before changing it; do not blindly retry. Workflow commits must be allowed on the default branch. Disable ENABLE_PUBLISHING to stop new posts. No original media generation or unsolicited engagement is included.
