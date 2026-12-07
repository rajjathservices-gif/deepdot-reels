# Reel Kit — animated faceless reels from a topic

You (Claude Code) make 9:16 animated explainer reels in this repo. The person gives a topic; you research it,
write the script and scenes, they record the voice, you time and render the MP4.

## Pipeline
```
reels/<slug>/
  reel.json      # script lines + scenes  (you write this)
  script.txt     # clean script for recording  (tools/script.py)
  voice.mp3      # the person's recording or ElevenLabs export  (they add this)
  timings.json   # word timings  (tools/align.py)
  music.mp3      # optional background track, auto-ducked
  sounds/*.wav   # optional SFX overrides (whoosh, pop, tick, riser, thud) e.g. from Openverse
  assets/        # optional images / video clips (Blender renders, screen recordings)
  preview.html   # live preview with scrubber  (tools/render.py)
  out.mp4        # final render
```

## When asked "make a reel about X"
1. **Research.** Web-search every fact and number. Put source URLs in `reel.json` → `"sources"`. No unverified numbers.
2. **Write `reels/<slug>/reel.json`** (see format below). Follow the script rules.
3. Run `python tools/script.py reels/<slug>` and show the script. Tell the person to record it as
   `reels/<slug>/voice.mp3` (one line per breath, small pause between lines).
4. Meanwhile: `python tools/align.py reels/<slug> --estimate` then
   `python tools/render.py reels/<slug> --stills 1,4,8,...` (one time per scene) and LOOK at the PNGs
   in `reels/<slug>/stills/`. Fix overlaps, off-screen elements, empty frames. Repeat until clean.
5. Once `voice.*` exists: `python tools/align.py reels/<slug>` → check that the printed line times look right,
   then `python tools/render.py reels/<slug> --draft` (fast) → then the full render.
6. If the person edits the voice or script, re-run align then render.

## Script rules (what gets views)
- 30–45 s, 8–12 lines. One idea per line. Lines are short and spoken, not written.
- Line 1 is the hook and must land in under 2 s: a surprising claim + something on screen immediately.
- Every number gets a visual (count-up, bar, meter, comparison). Comparisons to familiar things beat raw units
  (dinner plate, Everest, a football field).
- A new scene every 2–5 s. Never more than ~5 s without something moving.
- Build to the strongest fact near the end, then a one-line CTA. The channel is @deepdot.facts: set `"handle"` and end with a `cta` scene `{"pre": "follow for more", "word": "@deepdot.facts", "size": 100}`.
- Markup in `text`: `*word*` = yellow highlight box (1–2 per line max), `_word_` = serif italic accent.

## reel.json format
```json
{ "title": "...", "slug": "...", "sources": ["..."],
  "theme": { "bg1": "#2a55dd", "bg2": "#3b6cf2", "accent": "#ffd92e" },   // optional
  "look": "space",   // optional: "space" = dark starfield cinematic look (default = blue grid)
  "captions": true, "captionWords": 3, "handle": "@deepdot.facts",       // optional; handle = small watermark
  "lines": [
    { "text": "Spoken line with *highlight*.", "scene": { "type": "...", ... } },
    { "text": "A line with no scene continues the previous scene." } ] }
```
Every scene accepts: `label` ({icon, text} top title, persists until changed, `null` to hide),
`transition` (`pop` default | `slide` | `fade` | `cut`), `anims` (extra animations), `sfx` ([{at, name}]),
`whoosh: false`, `shake: ["word"]` (screen shake when that word is spoken), `flash: false`,
`fx: [{"type": "heat", "at": "w:heat", "until": "w:stopped"}]` ready-made effects: heat (glow + heat waves + sparks), sparks, cold (frost tint), red (alert tint), dark, dust (floating particles), flip (turns the scene's main picture upside down and drops it).
Per line: `"pause": 0.6` (silence before the line), `"say": "..."` (spoken text if different from caption).
Reel level: `"music": false` to turn the music bed off, `"musicVolume": 0.32`, `"punch": false`, `"progress": false`.

**Timing cues (`at`)**: seconds from scene start (`0.3`), the moment a word is spoken (`"w:everest"`,
`"w:years#2"`, `"w:meters+0.3"`), or `"end-0.5"`. Use word cues so visuals hit on the voice.

### Scene types (engine/scenes.js)
| type | key fields |
|---|---|
| `title` | `title` (markup), `sub`, `at`, `subAt`, `size` |
| `bignumber` | `value`, `from`, `prefix`, `suffix`, `decimals`, `comma`, `sub`, `note`, `showAt`, `at`, `dur` |
| `circles` | `items:[{label, sub, value, color, ring, at}]`, `maxSize` (keep ≤ 440 for 2 items) |
| `bars` | `items:[{label, value, display, color, at}]`, `direction` `right`/`up`/`down`, `height` |
| `meter` | `value`, `max`, `unit`, `text`, `decimals`, `ref:{value, label, at}`, `color` |
| `checklist` | `url`, `title`, `items:[{text, at}]` |
| `code` | `url`, `code`, `at`, `dur`, `strike:{at}` |
| `card` | `url`, `text`, `mono` |
| `tiles` | `header`, `tiles:[{text, at}]` |
| `footage` | full-screen real video/photo: `src` (assets/x.webm or .jpg), `text`, `textTop`, `textAt`, `zoom:[from,to]`, `pan:[fromX,toX]`, `dim`, `offset` |
| `media` | `src` (assets/x.png or .mp4), `box:[x,y,w,h]`, `badge`, `kenburns`, `rate`, `offset` |
| `cta` | `pre`, `word`, `sub` |
| `html` | `html` (raw HTML/SVG, 1080×1920 canvas) + `anims` — for custom diagrams |

### anims
`{ "sel": ".css-selector", "at": "w:word", "dur": 0.5, "ease": "out|inOut|back|expo|elastic|linear",
   "stagger": 0.05, "from": {...}, "to": {...} }`
Props: `x`, `y`, `scale`, `scaleX`, `scaleY`, `rotate`, `opacity`, any CSS prop with units (`"width": "40%"`),
SVG attributes with `@` (`"@height": 520`). Counters: `{ "sel": ".n", "at": 1, "dur": 1.2, "count": [0, 500], "suffix": "%" }`.

## Illustrations
Any scene can take `"art": {"src": "assets/x.svg", "box": [x,y,w,h], "at": "w:word", "anim": "pop|float|drop|spin"}` (or a list). Draw flat SVG illustrations yourself into `assets/` (no text inside SVGs), or use images the person supplies. Photos: add `"frame": true` (rounded white frame, cover crop) and `"pos": "50% 30%"` to choose the crop. In `html` scenes write `{{base}}assets/x.jpg` for asset paths. `circles` items take `"img"`.

## Layout (1080×1920 canvas)
- Label at y≈230. Main visual between y≈400 and y≈1250. Captions start at y=1330 — keep visuals above it.
- Keep 90 px side margins. Instagram's UI covers the bottom ~250 px and the right edge ~150 px at the bottom.

## 3D shots (Blender)
If the person has Blender, render shots headless and use them as `media` scenes:
`blender -b scene.blend -o //assets/shot_#### -F PNG -a` then `ffmpeg -i assets/shot_%04d.png -c:v libx264 -pix_fmt yuv420p assets/shot.mp4`.
You can write the Blender Python scene script too (`blender -b -P make_shot.py`). Keep shots 9:16 or 4:5.

## Self-review
`python3 tools/review.py reels/<slug>` makes contact sheets of out.mp4 (every 0.75s, labelled with the spoken words) + scenes.txt. REVIEW.md is the checklist.

## Real footage
`python3 tools/fetch_media.py reels/<slug> "query" --name x` (needs PEXELS_API_KEY) downloads a free Pexels clip as assets/x.webm plus a preview jpg, and records credits.

## Music
Tracks in `engine/music/` (mp3/wav) are picked per reel and ducked under the voice automatically; `_tense.wav` is the built-in fallback.

## Voice
`python3 tools/tts.py reels/<slug>`: free Edge neural voice, or ElevenLabs when ELEVENLABS_API_KEY is set.
ElevenLabs or a self-recording both work. For exact word sync install `faster-whisper` (`pip install faster-whisper`);
without it, align.py uses pause detection, which works well when lines are read with a short beat between them.
