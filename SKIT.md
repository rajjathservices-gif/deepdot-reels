# Cartoon skit reels ("What should you do if…")

A second format next to the fact reels: a deadpan fake "advice" skit, acted out by a cartoon guy,
where every step is a REAL fact. Model: the viral bus-stop reel (1.3M likes) — relatable question,
call out what "most people" do, absurd 3-step plan delivered dead serious, twist ending that loops.

Follow AUTOMATION.md for everything (topic checks, verification, post.json, HISTORY, TODAY) — this file
only changes the script shape and the visuals.

## 1. Pick the situation
- A "what should you do if…" question about an extreme situation that real science answers:
  falling into a black hole, getting swallowed by a whale, sneezing in space, being struck by lightning,
  falling into a volcano, waking up on Mars, quicksand, a 1,000-year sleep…
- Check trends first (reels/_trends.txt). Every step must be TRUE — verify each fact like in AUTOMATION.md.

## 2. Script shape (8–10 lines, 25–35 s spoken)
1. Hook: "What should you do if you <situation>?"
2. Call-out: "Most people <obvious reaction>. That's a mistake."
3. Deadpan joke backed by a fact ("Space has no air… so nobody can hear you anyway.")
4. "Step one: …" + the fact that explains it
5. "Step two: …" + fact
6. "Step three: …" + fact
7. Twist that loops: someone else ends up in the same situation ("Now he's the one screaming.")
- No call-to-action line at the end — the twist must loop straight back into the hook.
- Short, flat, deadpan sentences. No [bracket tags] in the text: the line text is spoken AND shown as captions.
- Mark 1–2 punch words per line with *stars* (they become highlights and animation cues).

## 3. Visuals: use the cartoon kit
- Copy `examples/skit_blackhole.py` to `reels/<slug>/build.py`, set OUT to `reels/<slug>`, replace TEXTS and
  rebuild the scenes, then run `python3 reels/<slug>/build.py` to write reel.json.
- `tools/cartoon.py` has the cartoon guy (`person`), faces (shock, scream, calm, smile, cool),
  flailing/waving arms (`wig`), labels (`pill`, `pop`, `hidden`) and a black hole (`bh`). Draw any other prop
  (whale, volcano, lightning, Mars ground…) as simple flat SVG shapes in the same style.
- Main guy: bald, white t-shirt, jeans (default `person`). The friend: `shirt="#3ecfb2", pants="#2b2f3a",
  hair="#3a2416"`. Keep them the same in every skit — they are the channel's recurring characters.
- One scene per line; something must move in every scene (flailing arms, drifting, stretching, a stamp, a pop-in).
- Show "STEP 1 / STEP 2 / STEP 3" pills (`pill("STEP 1", 230, 70, "stp")` + `pop(".stp", 0)`).
- Give the "most people… mistake" line a red MISTAKE stamp with a `thud` sfx and `"shake": ["mistake"]`.
- Scene 1 must show the question as big on-screen text AND the guy in trouble from the very first frame.
- TIMING: the voice is made AFTER reel.json, so use only word cues ("w:freeze", `cue("w:freeze", -0.3)`)
  or seconds from the scene start. Always `face_init(p, face)` before `face_to`. Give every tween that
  changes a value later a `from` (see the example).
- Keep characters out of the caption band (y ≈ 1300–1460) where possible, or make sure the caption still reads.
- Pick a fresh accent colour per skit in `theme` (not the cyan of the fact reels).

## 4. Then continue exactly as AUTOMATION.md says (post.json, HISTORY.md, TODAY, trend.txt).
In post.json, the caption starts with the hook question and ends with a "which step surprised you?" style question.
