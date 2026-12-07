# Review and improve today's reel before anyone sees it

You are running unattended in GitHub Actions. Today's reel is already written and rendered:
`reels/$(cat reels/TODAY)/out.mp4`. Your job: watch it like a critical viewer, then make it better.
Up to 2 rounds of fixes. Be honest: "fine" is not good enough; every second must earn its place.

## Each round
1. `python3 tools/review.py reels/<slug>` and Read `reels/<slug>/review/scenes.txt` and EVERY
   `reels/<slug>/review/sheet_*.jpg` (frames every 0.75s, labelled with time + the words being spoken).
2. Score it honestly against this checklist and write the problems down:
   - **Hook (0-2s):** would a stranger stop scrolling? Is there motion and a bold, intriguing on-screen line
     in the very first frame? Is line 1 a "you"/unbelievable hook, not "This is…" / "Did you know…"?
   - **Show the meaning:** for every line, does the picture SHOW what the words say at that moment?
     Heat → glow/sparks (`fx` heat). Cold → frost (`fx` cold). Danger/ending → `fx` red or dark.
     Flipping/falling → `fx` flip. Space/dust/age → `fx` dust. Size/number → a comparison graphic.
     A real place/thing → a detailed drawing of it (or a real photo if one is available). Generic or mismatched visuals are not OK.
   - **Style:** does it look like examples/fact_coldwelding.py (dark space look, big drawn objects that move)?
     Flat text cards on a plain background or a reused accent colour from yesterday = must fix.
   - **Dead moments:** any frame that is mostly empty, any shot held longer than ~2.5s without a change,
     any graphic that hasn't appeared yet while its line is being spoken.
   - **Readability:** captions and on-screen text readable, not covering the subject, nothing cut off.
   - **Story:** an open loop early, a twist/strongest fact near the end with a pause before it,
     a payoff ending that loops back to line 1. Any line that's boring, textbook-like or redundant:
     rewrite or cut it (shorter is better).
   - **Facts:** nothing exaggerated beyond the sources.
   - **Audio:** scenes.txt lists dead-silent gaps; a gap before the twist is good, others are not.
     Big reveals should have an `sfx` moment (glitch/boom) if they don't already.
3. Fix the problems by editing `reels/<slug>/build.py` and re-running it (or reel.json if there is no build.py):
   better drawings, `fx`, `shake`, `anims`, `pause`.
   - If you changed any line's `text`, `say` or `pause`: run `python3 tools/tts.py reels/<slug>` again.
   - Then `python3 tools/render.py reels/<slug>` to re-render out.mp4.
4. Round 2 only if round 1 changed something: review the new render the same way.

## Rules
- Never make it worse: if a fix breaks the render, undo it.
- Keep post.json in sync with any script change (caption must still match the video).
- Finish by deleting `reels/<slug>/review/` and `reels/<slug>/stills/`, and write a short summary of
  what you changed to `reels/<slug>/review_notes.md`.
- Do not commit, push or publish: the workflow does that after you.
