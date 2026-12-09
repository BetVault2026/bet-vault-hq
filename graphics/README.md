# Bet Vault HQ: original stadium graphic renderer

This is an isolated project on graphics-autopilot, never merge into the website's main branch.
It uses cleaned backgrounds from the three approved reference designs, including the genuine
wordmark, trophy, floodlights and banners. The font is a bundled Liberation Sans derivative
(see fonts/LICENSE); dynamic typography is condensed to fit. The renderer is deterministic
and needs no AI service, API key or paid image host.

## Render and deploy
Edit graphics/jobs.json via a commit to graphics-autopilot. Each job has a unique lowercase
hyphenated id (include match date and kind), date (YYYY-MM-DD), home, away, kind
(prediction or verdict), market (goals, corners, cards, both-teams-score), and integer
threshold for count markets. Predictions require kickoff_uk (HH:MM). Verdicts require score
([home, away]), final_verified and prediction_verified set true only after checking sources
and the previously published prediction. Corner/card verdicts also require actual count.
The renderer determines correctness; no manual verdict override. Keep prior jobs needed by
scheduled posts; never reuse ids for different facts. Maximum 400 jobs; archive only when
not needed by pending or published posts. 

Run python3 -m pip install -r graphics/requirements.txt and python3 graphics/render.py.
Output is graphics-output/<id>.jpg. Cloudflare Pages builds this directory only.
After committing, wait for a successful production deployment of the exact commit, then
open the actual image URL and inspect its contents. Only then dispatch Make scenario
8900758 with approval=APPROVED, platform=facebook, sports_only=YES, caption, source_url,
graphic_url (public JPEG URL), video_url empty. Do not dispatch without checking Facebook
Page/Planner for duplicates and verifying facts. Record successful post IDs; resolve
ambiguous outcomes before retrying. This project never publishes directly.
