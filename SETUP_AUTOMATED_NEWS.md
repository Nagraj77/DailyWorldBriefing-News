# Free setup — v3.4.0

## 1. Keep the existing private project private
Disable the old daily, weekly and realtime workflows in the existing private repository (Actions > select workflow > three-dot menu > Disable workflow). Do not add an OpenAI API key or enable paid billing. Update the private Android source separately when ready; delete the three old workflow files if replacing source. The new scheduled workflow skips private repositories. APK compilation is manual; local builds avoid private Actions quotas.

## 2. Create a separate PUBLIC repository
On github.com/new, create `DailyWorldBriefing-News`, public, initialize with README. Upload the CONTENTS of the extracted public-hosting ZIP (backend, feed, web, README, setup guide, .gitignore) to the root of `main`. Do not upload the ZIP itself or the full Android source. Never upload any credentials or private data. The public backend, public website source and published news feeds will be visible to everyone.

## 3. Add workflow
GitHub browser upload can omit `.github`. Use Add file > Create new file and enter `.github/workflows/refresh-news.yml` as the full filename. Paste the contents of the supplied workflow YAML and commit to main. If the file already exists, do not duplicate it. Only one scheduled news workflow is needed.

## 4. Enable Pages and run
Settings > Pages > Build and deployment > Source > GitHub Actions. Actions > Refresh Free News and Publish > Run workflow > kind `all` > Run workflow. If GitHub requests permission to run Actions or deploy Pages, follow its prompts. The workflow collects public RSS results and creates the three independent JSON feeds. If a feed fails, others can still publish; inspect logs. After a failed Pages deployment, rerun manually with `realtime` (or `all` if editions missing) to force deployment. A manual all run replaces current daily/weekly editions; scheduled auto mode avoids duplicate editions.

## 5. Connect your phone and PC
Copy the actual site URL from Settings > Pages after deployment. Likely format: https://YOUR-USERNAME.github.io/DailyWorldBriefing-News . Check `/feed/latest.json`, `/feed/weekly.json`, `/feed/realtime.json` in your browser. On Android, Settings > enter base URL (not the JSON path) > Save and sync > Sync now. Enable background news sync and realtime notifications, grant Android notification permission. The first sync establishes a baseline; only subsequent new items normally trigger alerts. Android can receive notifications when the app is not open through WorkManager, but not reliably when force-stopped or subject to battery restrictions. For PC open the Pages URL in Chrome/Edge and install the PWA if desired; realtime checks require it open.

## 6. Schedule and costs
The public workflow checks roughly every five minutes, and attempts daily generation on the first successful check at/after 08:00 IST and weekly at/after Sunday 09:00 IST (catch-up allowed). GitHub can delay or skip runs. The Android realtime poll target is 15 minutes minimum and daily/weekly background sync 30 minutes. No instant push is configured. Public standard runners and public Pages are free under current GitHub terms; quotas, service limits, RSS outages and scheduling delays still apply. Avoid enabling paid services. GitHub may disable scheduled workflows after 60 days without repository activity; re-enable if needed. No OpenAI calls are made by the current scheduled generator. Generated summaries are metadata-based guidance, not independent AI analysis or full article reviews. No private source or secret is required in the public repository. No live deployment or Android build has been verified by this package author.
