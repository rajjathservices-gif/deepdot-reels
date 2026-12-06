"""EXAMPLE skit builder (cartoon format). Copy it to reels/<slug>/build.py, change TEXTS and scenes, run it.
Writes reels/<slug>/reel.json. Voice + timing come later (tools/tts.py), so every time is a WORD CUE ("w:word")
or seconds from the scene start - never absolute times.
Run:  python examples/skit_blackhole.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from cartoon import *

OUT = pathlib.Path(__file__).resolve().parent.parent / "reels" / "blackhole-fall"
OUT.mkdir(parents=True, exist_ok=True)

TEXTS = [
    "What should you do if you fall into a *black hole?*",
    "Most people *panic* and scream. That's a *mistake.*",
    "Space has no air… so *nobody* can hear you anyway.",
    "Step one: pick a *big* one.",
    "Small black holes stretch you like *spaghetti.* Huge ones let you float right in.",
    "Step two: wave *goodbye* to your friend.",
    "To him, you slow down… *freeze* at the edge… and fade to *red.*",
    "Step three: *relax.* You're already gone.",
    "Now *he's* the one screaming.",
]

lines = []

# 1 hook — fully visible on frame 0
lines.append({"text": TEXTS[0], "scene": {
    "type": "html", "label": None, "transition": "fade",
    "html": svg(bh("a", 540, 1580, 160) + person("g1", 540, 900, 1.55, "shock"))
    + f"<div class='hook glow' style='position:absolute;left:50px;right:50px;top:230px;text-align:center;font-size:94px;font-weight:700;line-height:1.08;letter-spacing:-2px'>FALLING INTO A<br>{HL.format('BLACK HOLE?')}</div>",
    "anims": [swirl("a"),
              {"sel": ".g1", "at": 0, "dur": 3.2, "ease": "linear", "from": {"rotate": -8, "y": 0}, "to": {"rotate": 28, "y": 90}},
              *wig(".g1-al", 0, 3.2, 30, .7, 20), *wig(".g1-ar", 0, 3.2, 30, .7, -20),
              *wig(".g1-ll", 0, 3.2, 12, .9, 8), *wig(".g1-lr", 0, 3.2, 12, .9, -8)]}})

# 2 panic -> MISTAKE stamp
m = "w:mistake"
lines.append({"text": TEXTS[1], "scene": {
    "type": "html", "label": None, "shake": ["mistake"],
    "html": svg(person("g2", 540, 1020, 2.2, "shock"))
    + "<div class='stamp' style='position:absolute;left:0;right:0;top:330px;text-align:center'><span style='display:inline-block;transform:rotate(-9deg);border:12px solid #ff3b3b;color:#ff3b3b;background:rgba(10,0,0,.55);font-size:130px;font-weight:700;padding:4px 40px;border-radius:24px;letter-spacing:4px'>MISTAKE</span></div>",
    "anims": [*face_init("g2", "shock"), *face_to("g2", "scream", "w:panic"),
              *wig(".g2-al", "w:panic", 6, 45, .26, 60), *wig(".g2-ar", "w:panic", 6, 45, .26, -60),
              *wig(".g2", "w:panic", 6, 3, .18, 0),
              {"sel": ".stamp", "at": 0, "dur": .01, "from": {"opacity": 0}},
              {"sel": ".stamp", "at": m, "dur": .22, "ease": "out", "from": {"opacity": 0, "scale": 2.4}, "to": {"opacity": 1, "scale": 1}}],
    "sfx": [{"at": "w:mistake", "name": "thud", "gain": .6}]}})

# 3 no air, no sound
lines.append({"text": TEXTS[2], "scene": {
    "type": "html", "label": None,
    "html": svg(person("g3", 540, 1080, 1.5, "scream"))
    + "<div class='bub' style='position:absolute;left:170px;width:740px;top:300px;text-align:center'><div style='display:inline-block;background:#fff;color:#14141c;border-radius:60px;padding:20px 50px;font-size:130px;font-weight:700;letter-spacing:-3px;position:relative'>AAAAAH!<div style='position:absolute;left:46%;bottom:-40px;width:0;height:0;border-left:30px solid transparent;border-right:30px solid transparent;border-top:44px solid #fff'></div></div></div>"
    + pill("no air = no sound 🔇", 360, 64, "mute"),
    "anims": [*wig(".g3-al", 0, 4, 45, .26, 60), *wig(".g3-ar", 0, 4, 45, .26, -60),
              {"sel": ".bub", "at": 0, "dur": .35, "ease": "back", "from": {"scale": .5}, "to": {"scale": 1}},
              {"sel": ".bub", "at": "w:nobody-0.15", "dur": .35, "ease": "in", "from": {"opacity": 1}, "to": {"scale": 0, "opacity": 0}},
              hidden(".mute"), pop(".mute", "w:nobody+0.15"),
              *face_init("g3", "scream"), *face_to("g3", "shock", "w:anyway")]}})

# 4 step one: pick a big one
lines.append({"text": TEXTS[3], "scene": {
    "type": "html", "label": None,
    "html": svg("<g class='sm'>" + bh("s", 250, 800, 60) + "</g>" + bh("h", 640, 1110, 190, 1.8))
    + pill("STEP 1", 230, 70, "stp")
    + "<div class='sml' style='position:absolute;left:100px;width:300px;top:890px;text-align:center;font-size:46px;opacity:.85'>small</div>"
    + "<div class='hgl' style='position:absolute;left:470px;width:340px;top:760px;text-align:center'><span class='pill' style='font-size:60px;padding:6px 26px'>HUGE ✓</span></div>",
    "anims": [swirl("s"), swirl("h"), pop(".stp", 0), hidden(".hgl"), pop(".hgl", "w:big"),
              {"sel": ".sm", "at": "w:big", "dur": .4, "from": {"opacity": 1}, "to": {"opacity": .3}},
              {"sel": ".sml", "at": "w:big", "dur": .4, "from": {"opacity": .85}, "to": {"opacity": .25}}],
    "sfx": [{"at": "w:big", "name": "pop", "gain": .4}]}})

# 5 spaghetti vs float
hu = "w:huge"
lines.append({"text": TEXTS[4], "scene": {
    "type": "html", "label": None,
    "html": svg("<g class='pa'>" + bh("t", 540, 1280, 90) + person("g5", 540, 640, .9, "shock") + "</g>"
                "<g class='pb'>" + bh("u", 540, 1620, 340, 1.6) + person("g6", 540, 720, 1.0, "calm") + "</g>")
    + pill("SPAGHETTIFICATION 🍝", 260, 62, "spg")
    + pill("huge one = gentle ride 😌", 260, 62, "gnt"),
    "anims": [swirl("t"), swirl("u"),
              hidden(".spg"), pop(".spg", "w:stretch+0.2"),
              {"sel": ".g5", "at": "w:stretch", "dur": 1.0, "ease": "inOut", "from": {"scaleX": 1, "scaleY": 1, "y": 0}, "to": {"scaleX": .36, "scaleY": 2.8, "y": 300}},
              *face_init("g5", "shock"), *face_to("g5", "scream", "w:stretch"),
              *wig(".g5-al", 0, 2.6, 30, .3, 40), *wig(".g5-ar", 0, 2.6, 30, .3, -40),
              hidden(".pb"), hidden(".gnt"),
              {"sel": ".pb", "at": cue(hu, -.05), "dur": .3, "to": {"opacity": 1}},
              {"sel": ".pa", "at": cue(hu, -.05), "dur": .3, "from": {"opacity": 1}, "to": {"opacity": 0}},
              {"sel": ".spg", "at": cue(hu, -.05), "dur": .2, "to": {"opacity": 0}},
              pop(".gnt", cue(hu, .15)),
              {"sel": ".g6", "at": hu, "dur": 3, "ease": "out", "from": {"y": 0, "rotate": -5}, "to": {"y": 260, "rotate": 14}},
              {"sel": ".g6-al", "at": 0, "dur": .01, "from": {"rotate": 25}}, {"sel": ".g6-ar", "at": 0, "dur": .01, "from": {"rotate": -25}}],
    "sfx": [{"at": "w:stretch", "name": "riser", "gain": .25}]}})

# 6 step two: wave goodbye
ast = ("<ellipse cx='790' cy='800' rx='170' ry='60' fill='#5d606c'/><ellipse cx='790' cy='786' rx='160' ry='44' fill='#7a7e8b'/>"
       "<ellipse cx='740' cy='786' rx='26' ry='9' fill='#5d606c'/><ellipse cx='850' cy='792' rx='18' ry='7' fill='#5d606c'/>")
gb = "w:goodbye"
lines.append({"text": TEXTS[5], "scene": {
    "type": "html", "label": None,
    "html": svg(bh("w", 540, 1760, 210) + ast + person("fr", 790, 640, .8, "smile", shirt="#3ecfb2", pants="#2b2f3a", hair="#3a2416")
                + person("g7", 320, 1060, .95, "calm"))
    + pill("STEP 2", 230, 70, "stp")
    + "<div class='frl' style='position:absolute;left:640px;width:300px;top:405px;text-align:center;font-size:40px;opacity:.85'>your friend</div>",
    "anims": [swirl("w"), pop(".stp", 0),
              {"sel": ".g7", "at": 0, "dur": 3, "ease": "inOut", "from": {"y": 0, "rotate": -6}, "to": {"y": 60, "rotate": 6}},
              *face_init("g7", "calm"), *face_to("g7", "smile", gb),
              {"sel": ".g7-ar", "at": cue(gb, -.2), "dur": .25, "from": {"rotate": 0}, "to": {"rotate": -150}},
              *wig(".g7-ar", cue(gb, .05), 3, 22, .36, -150),
              {"sel": ".fr-al", "at": cue(gb, .3), "dur": .25, "from": {"rotate": 0}, "to": {"rotate": 150}},
              *wig(".fr-al", cue(gb, .55), 3, 22, .36, 150)]}})

# 7 his view: slow, freeze, fade to red
fz, rd = "w:freeze", "w:red"
lines.append({"text": TEXTS[6], "scene": {
    "type": "html", "label": None,
    "html": svg(bh("v", 540, 1160, 220, 2.0)
                + "<g class='mv'><g class='gb'>" + person("g8", 540, 420, .75, "shock") + "</g>"
                + "<g class='gr' opacity='0'>" + person("g9", 540, 420, .75, "shock", shirt="#ff4a2a", pants="#b3170a", skin="#ff6a4a") + "</g></g>")
    + pill("HIS VIEW 👀", 230, 64, "stp")
    + pill("FROZEN ⏸", 340, 60, "frz", bg="#9fdcff", color="#06121f"),
    "anims": [swirl("v", 6), pop(".stp", 0),
              {"sel": ".mv", "at": 0, "dur": 2.2, "ease": "out", "from": {"y": 0}, "to": {"y": 360}},
              {"sel": ".g8", "at": 0, "dur": 2.2, "ease": "out", "from": {"rotate": 0}, "to": {"rotate": 16}},
              {"sel": ".g9", "at": 0, "dur": 2.2, "ease": "out", "from": {"rotate": 0}, "to": {"rotate": 16}},
              hidden(".frz"), pop(".frz", fz),
              {"sel": ".frz", "at": cue(rd, -.3), "dur": .3, "to": {"opacity": 0}},
              {"sel": ".gr", "at": cue(rd, -.2), "dur": .9, "from": {"opacity": 0}, "to": {"opacity": 1}},
              {"sel": ".mv", "at": cue(rd, .3), "dur": 1.6, "from": {"opacity": 1}, "to": {"opacity": .15}}],
    "sfx": [{"at": "w:freeze", "name": "tick", "gain": .5}]}})

# 8 step three: relax, already gone
gn = "w:gone"
lines.append({"text": TEXTS[7], "scene": {
    "type": "html", "label": None,
    "html": svg("<rect class='dk' width='1080' height='1920' fill='#000' opacity='0'/>"
                + "<g class='rl'>" + person("ga", 540, 880, 1.15, "cool", rot=-76) + "</g>")
    + pill("STEP 3", 230, 70, "stp")
    + pill("inside the event horizon. nothing gets out.", 400, 44, "evh"),
    "anims": [pop(".stp", 0), {"sel": ".dk", "at": 0, "dur": 1.2, "from": {"opacity": 0}, "to": {"opacity": .8}},
              {"sel": ".ga-al", "at": 0, "dur": .01, "from": {"rotate": 165}}, {"sel": ".ga-ar", "at": 0, "dur": .01, "from": {"rotate": -165}},
              {"sel": ".ga-lr", "at": 0, "dur": .01, "from": {"rotate": -25}},
              {"sel": ".ga", "at": 0, "dur": 3.4, "ease": "inOut", "from": {"y": -20}, "to": {"y": 30}},
              hidden(".evh"), pop(".evh", cue(gn, .1)),
              {"sel": ".rl", "at": cue(gn, -.1), "dur": 1.3, "from": {"opacity": 1}, "to": {"opacity": 0}}]}})

# 9 twist: the friend slips in (loops back to the hook)
hs = "w:he"
lines.append({"text": TEXTS[8], "scene": {
    "type": "html", "label": None, "shake": ["screaming"],
    "html": svg(bh("z", 540, 1660, 250) + ast.replace("790", "540").replace("740", "490").replace("850", "600")
                + "<g class='fall'>" + person("fb", 540, 640, .95, "smile", shirt="#3ecfb2", pants="#2b2f3a", hair="#3a2416") + "</g>"),
    "anims": [swirl("z", 6),
              {"sel": ".fb", "at": 0, "dur": .8, "ease": "inOut", "from": {"rotate": 0}, "to": {"rotate": 22}},
              *face_init("fb", "smile"), *face_to("fb", "shock", cue(hs, -.1)), *face_to("fb", "scream", cue(hs, .4)),
              {"sel": ".fall", "at": cue(hs, .2), "dur": 1.8, "ease": "in", "from": {"y": 0}, "to": {"y": 720}},
              {"sel": ".fb", "at": cue(hs, .2), "dur": 1.8, "ease": "in", "from": {"rotate": 22, "scale": 1}, "to": {"rotate": 160, "scale": .55}},
              *wig(".fb-al", cue(hs, .2), 3, 45, .24, 70), *wig(".fb-ar", cue(hs, .2), 3, 45, .24, -70)],
    "sfx": [{"at": "w:screaming", "name": "glitch", "gain": .3}]}})

reel = {"title": "What should you do if you fall into a black hole?", "slug": "blackhole-fall", "handle": "@deepdot.facts",
        "look": "space", "theme": {"accent": "#ffb547", "accent-ink": "#1a0d00", "serif": "#ffd59a"},
        "sources": ["https://science.nasa.gov/universe/black-holes/", "https://science.nasa.gov/universe/black-holes/anatomy/"],
        "lines": lines}
(OUT / "reel.json").write_text(json.dumps(reel, indent=1, ensure_ascii=False))
print("written", len(lines), "lines ->", OUT / "reel.json")
