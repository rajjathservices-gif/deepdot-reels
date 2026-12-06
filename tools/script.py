"""Print the voiceover script for a reel and save it as script.txt (clean, no markup).
Read one line per breath and leave a short beat between lines - alignment snaps to those pauses.

  python tools/script.py reels/<slug>
"""
import json, pathlib, re, sys

reel = pathlib.Path(sys.argv[1])
d = json.loads((reel / "reel.json").read_text())
lines = [re.sub(r"[*_]", "", l["text"]) for l in d["lines"]]
words = sum(len(l.split()) for l in lines)
txt = "\n".join(lines)
(reel / "script.txt").write_text(txt + "\n")
print(txt)
print(f"\n{len(lines)} lines, {words} words, ~{words / 2.6:.0f}s at a natural pace. Saved to {reel / 'script.txt'}")
