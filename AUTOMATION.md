# Daily automatic reel — instructions for Claude Code (GitHub Actions run)

You are running unattended inside GitHub Actions. Nobody can answer questions. Make today's
@deepdot.facts reel from start to finish, following CLAUDE.md for the reel format and scene types.

## Steps

1. Read `CLAUDE.md` and `reels/HISTORY.md` (topics already made; never repeat one).
2. Pick ONE fresh topic: a real fact that sounds fake, with numbers or sizes that can be animated
   (science, Earth, space, history, engineering, animals). Strong hook beats obscure detail.
3. Research it with WebSearch / WebFetch. Every number in the script must be confirmed by a
   reliable source (encyclopedia, museum, university, government, major newspaper). Drop anything
   you can't confirm. Prefer facts that sources agree on.
4. Create `reels/<slug>/reel.json` (slug: short, lowercase, dashes):
   - `"handle": "@deepdot.facts"`, `"sources": [...]`
   - 9–11 lines, 30–40 seconds when spoken. Line 1 is the hook. Last line:
     `"Follow for more facts that sound fake."` with a `cta` scene
     `{"type":"cta","label":null,"pre":"follow for more","word":"@deepdot.facts","size":100,"sub":"facts that sound *fake*"}`.
   - The voice is generated from the `text` (markup removed). Write text exactly as it should be
     spoken AND shown: numbers as digits ("12,262 meters", "1970", "0.2%"), units in words
     ("degrees Celsius", "kilometers"). No symbols like ~, °, /, &. If a caption must differ from
     what is said, add `"say": "..."` on that line.
   - A visual for every line: use the scene types in CLAUDE.md. Draw illustrations yourself as flat
     SVG files in `reels/<slug>/assets/` (no text inside SVGs) and use them with `art` or `html`
     scenes. Photos: only from Wikimedia Commons (download with curl from upload.wikimedia.org),
     and put the author + license in `post.json` credits.
   - Use word cues (`"w:word"`) so visuals land on the spoken words.
5. Check your work: run `python3 tools/align.py reels/<slug> --estimate`, then
   `python3 tools/render.py reels/<slug> --stills <one time per scene>` and Read the PNGs in
   `reels/<slug>/stills/`. Fix overlaps, off-screen text, empty frames. Repeat until clean.
   Then delete the `stills` folder.
6. Write `reels/<slug>/post.json`:
   ```json
   {"instagram_caption": "hook line\n\ntwo short lines\n\nquestion for comments 👇\n\n#facts #science ... (8-10 tags)",
    "youtube_title": "under 70 chars, ends with #shorts",
    "youtube_description": "2-3 lines + 'Follow for more real facts that sound fake.' + hashtags + photo credits if any",
    "tags": ["...", "..."],
    "credits": ["photo credits or empty"]}
   ```
7. Append one line to `reels/HISTORY.md`: `YYYY-MM-DD | <slug> | <topic in a few words>`.
8. Write just the slug (no newline needed) to `reels/TODAY`.

Do not run tts.py or the full render, and do not commit or push: the workflow does those after you.
