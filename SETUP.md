# One-time setup: automatic daily reels (about 20 minutes, on a laptop)

What happens after setup: every day at 7:30 AM (India time) GitHub runs Claude Code. It picks a
topic, checks the facts, writes the script, makes the voice, renders the video and publishes it as
a GitHub "Release" in this repo. Then your Claude chat routine sends it to you and posts it to
Instagram + YouTube when you reply "yes".

## 1. GitHub account and repo
1. Make a free account at https://github.com (skip if you have one).
2. Top right **+** → **New repository** → name: `deepdot-reels` → **Public** → **Create repository**.
   (Public is needed so the posting tools can fetch the finished video. Don't put private files here.)
3. On the new repo page click **uploading an existing file**. Unzip `reel-kit.zip` on your laptop,
   open the `reel-kit` folder, select **everything inside it** (including the `.github` folder —
   on Windows turn on View → Hidden items if you can't see it) and drag it into the page.
   Click **Commit changes**.
   - Check: the repo should show `.github`, `engine`, `tools`, `reels`, `CLAUDE.md`, `AUTOMATION.md`.
   - If `.github` didn't upload: click **Add file → Create new file**, type the name
     `.github/workflows/daily-reel.yml`, paste the contents of that file from the zip, commit.

## 2. Let Claude run inside GitHub
1. Install Node.js (LTS) from https://nodejs.org .
2. Open a terminal (Windows: **PowerShell**; Mac: **Terminal**) and run:
   ```
   npm install -g @anthropic-ai/claude-code
   claude setup-token
   ```
   A browser window opens: sign in with your Claude account and approve. The terminal prints a
   long token starting with `sk-ant-oat`. Copy it. (Needs a Claude Pro or Max plan.)
3. In your repo: **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `CLAUDE_CODE_OAUTH_TOKEN`
   - Secret: paste the token → **Add secret**.

## 3. Allow the workflow to publish
**Settings → Actions → General** → scroll to **Workflow permissions** → choose
**Read and write permissions** → **Save**.

## 4. Test it now
**Actions** tab → (if asked, click **I understand my workflows, go ahead and enable them**) →
**Daily reel** → **Run workflow** → **Run workflow**. It takes about 10–20 minutes.
When it shows a green tick, open **Releases** (right side of the repo's main page): today's video
is there. Download it on your phone to watch.

## 5. Tell Claude
Send Claude your repo link (for example `https://github.com/yourname/deepdot-reels`). Claude
switches the morning routine to: fetch today's video → send it to you → post to Instagram and
YouTube when you reply "yes".

## If something fails
Open the red run in **Actions**, click the failed step, copy the last 20 lines, and send them to Claude.

Notes
- GitHub pauses scheduled runs in public repos after 60 days with no activity; the daily reel
  commit counts as activity, so it keeps itself running.
- Change the time: edit `cron` in `.github/workflows/daily-reel.yml` (it's in UTC; 02:00 UTC = 07:30 IST).
- Change the voice: add `"voice": "en-US-ChristopherNeural"` to a reel, or edit the default in `tools/tts.py`.
