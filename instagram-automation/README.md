# Bisastickverse Instagram automation

This project generates original 18-second silent stickman finance Reels (1080x1920 H.264) from 20 unique topics in reel_topics.json, including captions and hashtags. The existing workflow also checks Federal Reserve monetary releases for fresh financial news graphics. It skips stale or already used content.

## Schedule
12:15 PM Dubai: financial news if eligible.
7:15 PM Dubai: one unpublished Reel, in series order. Stops after 20 unique episodes. GitHub schedules may be delayed.

## Setup
In this repository's Actions secrets set IG_USER_ID and IG_ACCESS_TOKEN, using Meta Instagram Login with instagram_business_basic and instagram_business_content_publish permissions. Set Actions variable IG_API_VERSION to the supported version including v prefix. Use Actions > Bisastickverse Instagram publishing > Run workflow, kind reel, publish unchecked to render a preview artifact. Preview is not a credential test. Set ENABLE_PUBLISHING to true only once ready and select publish for a live manual test. Scheduled runs then publish automatically. Tokens must be renewed as needed. The default branch must allow workflow commits.

The current public repository serves generated media at public raw GitHub URLs; do not commit confidential content or credentials. A private repository requires separate public media hosting. Do not change visibility without adapting the media URL. The state ledger records pending_publish before publishing to reduce duplicate risks. Reconcile uncertain pending items manually before retrying. Disable ENABLE_PUBLISHING to stop live posting.

## Files
- reel_topics.json: 20 scripts
- generate.py: graphics and video generator
- bot.py: Instagram publishing
- queue.json: content queue
- state.json: publishing ledger
- ../.github/workflows/instagram-publish.yml: scheduled workflow

Educational content, no promised investment returns. No unsolicited engagement. No music or external footage. Live publishing requires valid credentials and media URL accessibility.
