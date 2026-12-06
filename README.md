# World E-Newspaper: your own copy

This folder is the newspaper as an ordinary website. Nothing here needs Claude to run.

## What is inside
- `index.html`  the whole newspaper (one file)
- `data/stories.json`  the stories (33 included, each with English, Japanese and Hindi)
- `data/markets.json`  market numbers used for the Finance charts
- `data/weather.json`  weather entries (empty; see below)
- `images/`  put photos you may use here
- `tools/new_story.py`  a helper that adds a story for you

## 1. Run it on your computer (VS Code)
1. Install VS Code (code.visualstudio.com) and open this folder (File > Open Folder).
2. Install the "Live Server" extension (Extensions icon on the left, search "Live Server").
3. Right-click `index.html` > "Open with Live Server".
Do not just double-click `index.html`: browsers block the data files that way.
No Live Server? Open a terminal in this folder and run `python -m http.server 8000`, then visit http://localhost:8000

## 2. Put it online so your family can open it
Pick one. All three can host a plain folder like this. Check each service's current free limits and rules.
- **Netlify Drop** (easiest): sign in at netlify.com, drag this whole folder onto the "drop" area. You get a link.
- **GitHub Pages**: put the folder in a GitHub repository, then Settings > Pages > deploy from the main branch.
- **Cloudflare Pages**: connect the repository or upload the folder.
- **Render (Static Site)**: New > Static Site > connect your GitHub repository. Leave the build command empty and set the publish directory to `.` (or `site` if you keep this folder inside the repository). Keep Auto-Deploy on, so every push updates the site. Check Render's current free-plan limits and whether it offers password protection.
To update later, upload the folder again (or push to GitHub). Anyone with the link can open it unless the host offers a password option; check the host's privacy settings.

## 3. Add news each day
- Easiest: `python tools/new_story.py` and answer the questions.
- Or ask Claude: "Write today's stories as JSON in the same format as data/stories.json" and paste the result into that file.
- A story is shown for 3 days. To change that, search `cutDay` in `index.html` and change `3*864e5`.
Story fields: `date, cc (ALL or country code), sec (tech sports movies gov health fin sci wx food), lang, h, b, a, p, url, tr (ja), tr_hi (hindi), img, ic, ok:1`.
Weather entries go in `data/weather.json` like `{"cc":"BS","region":"New Providence","city":"Nassau","t":27,"c":"Sunny","src":"your source","date":"2026-12-05"}`.
Market numbers go in `data/markets.json` like `{"cc":"ALL","name":"S&P 500","value":7344.73,"d1":0.65,"m1":-3.1,"src":"Reuters","date":"2026-11-30"}`.

## 3b. Automatic daily news (drafts for you to approve)
A small job runs every day, asks a search-enabled AI for the latest news, writes short summaries in its own words
(with Japanese and Hindi versions), and saves them. It is built to work with **Gemini** or **Grok**.
I could not test it with real keys, so run it by hand first (step 6).

Which AI?
- **Gemini (free tier)**: costs nothing to try. Search is included on the free tier, but the daily limits are small, change often and are confusing. Google may use free-tier content to improve its products (fine for public news, not for private data). Key: aistudio.google.com > Get API key.
- **Grok (xAI)**: pay-as-you-go. At the time I checked, web search was about $5 per 1,000 searches plus token costs, and new accounts sometimes get promotional credits. My rough estimate for this job is a few dollars a month, not a quote. Check console.x.ai for current prices. Key: console.x.ai.
This copy is set to **Grok** by default. To use Gemini instead, add the variable `NEWS_PROVIDER` = `gemini` and the secret `GEMINI_API_KEY`.
Grok notes: the key itself may not expire, but it only works while your account has credit; promotional credits can expire (one source said 30 days) and after that usage is billed. Look in the xAI console for a spending limit and set a low one. Opting in to xAI's data-sharing program can give extra credits but lets xAI use what you send for training; the news job only sends public topics, but read their terms first.

Set up (one time):
1. Put this folder in a GitHub repository (use the Source Control panel in VS Code, or GitHub Desktop; the hidden `.github` folder must be included).
2. Host the site from the same repository so it updates by itself: Render Static Site connected to the repository (each push redeploys), GitHub Pages (Settings > Pages > deploy from the main branch), or Netlify connected to the repository. If you use Render, keep the daily job in GitHub Actions (this folder's `.github` file) and put the API key only in GitHub's secrets, never in Render's page settings. After the first daily run, check in Render that the push triggered a new deploy. A folder dragged into Netlify Drop does NOT update automatically.
3. In the repository: Settings > Secrets and variables > Actions > New repository secret. Name `XAI_API_KEY` (or `GEMINI_API_KEY` if you chose Gemini), value = your key. Never put a key in any file.
4. Optional: under the Variables tab add `AUTO_PUBLISH` = `true` to publish without approval. Also `GEMINI_MODEL` or `XAI_MODEL` if a model name stops working.
5. Test on your own computer first (nothing is saved): `export XAI_API_KEY=your-key; export DRY_RUN=true; python tools/fetch_news.py` (on Windows: `set XAI_API_KEY=your-key` and `set DRY_RUN=true`).
6. On GitHub: Actions tab > "Daily news" > Run workflow. After it finishes, `data/stories.json` has new stories.
7. Approve: `git pull`, then `python tools/approve.py` (y = publish, n = delete), then commit and push. With `AUTO_PUBLISH` off, nothing goes live until you approve.

Safety built in: a story is kept only if it has an https link whose website appears among the pages the search really found, a real source name and a summary. Stories are tagged "Auto-summary", link to the original, and are removed after 14 days. This lowers the risk of invented news; it does not remove it. Read what you approve. If a search returns too few results, you get fewer stories, never made-up ones.
GitHub may switch off scheduled jobs in repositories with no activity for a long time; if the news stops, open the Actions tab and re-enable it.

## 3c. Owner panel (admin.html)
Open `/admin.html` on your own website. Nothing links to it, and it does nothing without your token and passphrase.
It lets you publish or delete the drafts Grok wrote, edit headlines and summaries, add stories, weather and market numbers, and press "Run daily news now". Everything you change is saved by committing to your GitHub repository; Render then redeploys the site.

One-time setup:
1. In GitHub: Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token.
2. Repository access: "Only select repositories", choose this repository. Permissions: Contents = Read and write, Actions = Read and write. GitHub may require an expiry date; note it and make a new token then.
3. Copy the token, open `/admin.html`, enter `yourname/repo-name`, the branch (`main`), the token, and a passphrase of 10+ characters.
The token is encrypted with your passphrase and kept only in that browser. Use the "Lock" button, or it locks itself after 15 minutes. Never send the token or passphrase to anyone. If the token leaks, delete it in GitHub straight away.
If the passphrase is forgotten, press "Remove saved token", then repeat the setup with the same or a new token.
Limit: this is a convenience lock on one browser. The real protection is that only a person with a valid token can change your repository.

## 4. Things that work differently from the version inside Claude
- **Owner panel:** open `admin.html` on your site (for example https://your-site.onrender.com/admin.html). See section 3c. **Feedback is not saved:** The Feedback page shows an email link. Change `feedbackEmail` near the end of `index.html`.
- **No live translation.** Stories show in their pre-written languages (English, Japanese, Hindi). To translate live you need a small server that calls the Claude API. Never put an API key inside `index.html`; anyone could read it.
- **Photos:** save a photo in `images/` and set `"img":"images/name.jpg"` plus `"ic":"Photographer name"` in the story.
- **PDF:** the "Download PDF" button opens the browser's print window; choose "Save as PDF".
- **Fully automatic daily news** needs a scheduled job plus a licensed or reusable news source. It is a separate project.

## 5. Legal
Only publish text you wrote, or content you are licensed to use. Short summaries with a link to the original are the safer approach. Keep the credit line on every story. Have a lawyer check the copyright notice and terms before you share widely.
