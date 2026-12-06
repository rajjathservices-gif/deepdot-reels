# Daily automatic reel: instructions for Claude Code (GitHub Actions run)

You are running unattended inside GitHub Actions. Nobody can answer questions. Make today's
@deepdot.facts reel from start to finish. CLAUDE.md has the reel format and scene types.

The bar: a stranger scrolling at 1 a.m. must stop, watch to the end, and want to send it to a friend.
Correct-but-boring is a failure. Write for a human, not a textbook.

## 1. Pick the topic (most important decision)
First run `python3 tools/trends.py` and read its output (`reels/_trends.txt`): what people are searching,
reading and upvoting TODAY, plus the latest Instagram/TikTok outliers in `trends/instagram.md`.
Ride a live wave whenever you honestly can:
- a fact connected to something in today's news/searches/most-read ("this week NASA…", a place in the news,
  an anniversary, a new discovery), or
- a strong fact in the topic areas and hook patterns that are exploding on Instagram/TikTok right now
  (see the patterns list in trends/instagram.md: on-screen hook, "you"/what-if, mystery, big-number contrast,
  fresh-news framing, zoom/descent reveals).
If nothing trending fits our niche or can be verified, fall back to an evergreen jaw-dropper.
Never chase trends about tragedies, politics, celebrities' private lives or medical advice.
Write one line about which trend you used (or "evergreen") into `reels/<slug>/trend.txt`.
Read `reels/HISTORY.md` and never repeat a topic or a close variant.
Pick something most people have NOT heard, that triggers "wait… what?" and that can be shown with
real footage. Good: a place, object, animal, event or record with a jaw-dropping number or twist
(e.g. a town where everyone lives in one building; a lake that turns animals to stone; a tree older
than the pyramids). Avoid textbook classics everyone has seen (Venus day > year, Great Wall from space,
octopus 3 hearts, etc.). Avoid tragedies, politics, health advice, and anything you can't verify.

## 2. Verify
Research with WebSearch / WebFetch. Every number and claim must be confirmed by reliable sources
(NASA, museums, universities, governments, encyclopedias, major newspapers). Drop anything shaky.
Put source URLs in reel.json `sources`.

## 3. Write the script like a storyteller (9-12 short lines, 28-40 seconds)
- Line 1, the hook (under 2 seconds): put the viewer INSIDE it with "you", or state the most
  unbelievable claim. "If you lived here, you'd…", "This tree was already old when the pyramids were built."
  Never start with "Did you know" or "This is".
- Line 2-3, an open loop: give a reason to stay. "And that's not even the strangest part."
  / "But the reason why is worse."
- Middle: one surprising beat per line. Translate numbers into something felt
  ("taller than 3 Eiffel Towers", "hot enough to melt lead", "older than writing").
- Build to a twist or the strongest fact near the end. Put `"pause": 0.6` on the twist line so the
  voice holds a beat of silence before it.
- Talk like a person: short sentences, contractions, "you", a little attitude. One idea per line.
- Ending: one line that pays off the hook AND flows back into line 1 when the video loops
  (e.g. the last line ends "…and that's why…" and line 1 completes it), then the CTA line:
  "Follow for more facts that sound fake." with the cta scene below.
- Markup: `*word*` yellow highlight (1 per line, on the key word/number), `_word_` serif accent (rare).
- Numbers as digits ("2,000 years", "470 degrees Celsius"). No symbols like ~ ° / & in text.
  Use `"say"` only if the voice must read something differently from the caption.

## 4. Visuals: real footage first, something new every 1.5-2.5 seconds
- Use REAL footage for most scenes: `python3 tools/fetch_media.py reels/<slug> "<query>" --name <name>`
  (add `--kind photo` for a photo, `--pick 2` for another result, `--seconds 4` to trim).
  It saves `assets/<name>.webm` (or .jpg) plus a `.jpg` preview: Read the preview and make sure it really
  shows what the line says. Wrong or generic shot? Try another query or pick. Use specific queries
  ("cracked desert ground aerial", "lava flowing at night") rather than one-word ones.
- Wikimedia Commons photos are fine for specific real places/objects: download with curl from
  upload.wikimedia.org into assets/, and add author + license to credits.
- Scene mix: mostly `footage` scenes (with short `text` on the hook scene and on big reveals),
  plus 2-3 graphic scenes for numbers and comparisons (`bignumber`, `bars`, `meter`, `circles`)
  so the key numbers land visually. Drawn SVG illustrations only when no footage fits.
- Several lines can share one scene, but change the scene or the shot at least every 2.5 seconds.
  Long single scenes feel dead.
- SHOW what each line says: use `fx` (heat, cold, red, dark, dust, sparks, flip; see CLAUDE.md) so the picture reacts to the words, e.g. `"fx": [{"type": "heat", "at": "w:heat"}]`.
- `"shake": ["word"]` on the scene with the biggest shock word. Highlighted words already get a zoom punch.
- First scene: `footage` with the hook as big `text` (`"textTop": 520`), so the first frame already
  says something intriguing even with the sound off.
- Last scene: `{"type":"cta","label":null,"pre":"follow for more","word":"@deepdot.facts","size":100,"sub":"facts that sound *fake*"}`.
- Sound design is automatic (music bed, whoosh on cuts, riser and boom on highlighted numbers).
  Add `"sfx": [{"at": "w:word", "name": "glitch"}]` on one or two "wait, what?" moments.

## 5. Check your work (do not skip)
Run `python3 tools/align.py reels/<slug> --estimate`, then render stills at the middle of EVERY scene:
`python3 tools/render.py reels/<slug> --stills t1,t2,...` and Read each PNG in `reels/<slug>/stills/`.
Fix: empty or near-empty frames, unreadable text, text covering the subject, shots that don't match
the words, anything off-screen. Repeat until every still would make someone stop scrolling.
Then delete the `stills` folder.

## 6. Files to write
- `reels/<slug>/reel.json` with `"handle": "@deepdot.facts"`, `"sources"`, lines and scenes.
- `reels/<slug>/post.json`:
  ```json
  {"instagram_caption": "hook line that makes them watch\n\n1-2 short lines that add curiosity (don't spoil the twist)\n\nquestion that invites comments 👇\n\n#facts #didyouknow ... (8-10 relevant tags)",
   "youtube_title": "curiosity title under 70 chars, ends with #shorts",
   "youtube_description": "2-3 lines + 'Follow for more real facts that sound fake.' + hashtags + footage credits",
   "tags": ["...", "..."],
   "credits": ["Footage: Name (Pexels)", "..."]}
  ```
  Put every entry of `credits.json` into `credits` and the YouTube description.
- Append to `reels/HISTORY.md`: `YYYY-MM-DD | <slug> | <topic in a few words>`.
- Write just the slug to `reels/TODAY`.

Do not run tts.py or the full render, and do not commit or push: the workflow voices and renders it,
then a second Claude pass reviews the finished video (REVIEW.md) and improves it.
