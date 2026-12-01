# Bisastickverse — 30-day Instagram automation

## Facebook Graph API (Meta System User setup)
All publishers and verification use meta_graph.py and graph.facebook.com. Configure repository secrets IG_USER_ID (linked Instagram professional account ID, not configuration ID) and IG_ACCESS_TOKEN (fresh authorized Meta System User token). Set IG_API_VERSION to a supported Graph API version. Do not commit credentials. Revoke any exposed token. In Meta Business Settings, link the professional Instagram account to the Facebook Page and assign the required assets and content tasks to the system user. Required scopes include instagram_basic, instagram_content_publish, pages_read_engagement; additional business/Page permissions may be needed for discovery or asset access. Meta's publishing endpoints may require a Page access token obtained using the system user credentials, depending on the setup. The client accepts a token authorized for these endpoints; it never bypasses permissions. If needed, replace IG_ACCESS_TOKEN with the authorized Page token. Verify workflow is read-only, checks account identity and content_publishing_limit, and logs numeric Meta error codes without raw responses. Passing verification is not proof that a live upload works.

## Schedule
12:15 Dubai: eligible fresh financial news from Federal Reserve releases.
19:15 Dubai: next unpublished episode of the 30-Reel season.
ENABLE_PUBLISHING=true and ENABLE_SEASON_PUBLISHING=true separately enable live posting. Otherwise previews only. The old 20-Reel scheduler is retired. GitHub scheduling may be delayed. Live posting requires a public media URL and workflow commit permissions. The public repository serves original generated media; do not commit private content. Pending ledger entries require reconciliation before retry. Disable both publishing variables to stop live posting.

## Files
episodes.json and PRODUCTION_BIBLE.md: 30 scripts and storyboards.
render.py and season.py: narrated Reel generation and publishing.
generate.py and bot.py: news generation and publishing.
meta_graph.py and verify.py: shared Facebook Graph API connection.
state.json and season_state.json: publishing history.
