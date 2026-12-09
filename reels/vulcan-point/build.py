import json, pathlib, sys, re, random
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from cartoon import svg, pill, pop, hidden, cue, wig
OUT = ROOT / "reels" / "vulcan-point"

T = [
 "An island, in a lake, on an island, in a lake, on an *island.*",
 "Sounds fake. It's *real.*",
 "Layer one: *Luzon,* the biggest island in the Philippines.",
 "Inside it: a huge lake called *Taal.*",
 "In that lake: a volcano that's *also* an island.",
 "Inside the volcano's crater: *another* lake.",
 "And in the middle of it… a tiny rock called *Vulcan Point.*",
 "Five layers. Nested like a *Russian doll.*",
 "Then in January 2020… the volcano *erupted.*",
 "Satellite images showed the crater lake was *gone.*",
 "Rain *refilled* it. Lake in a volcano, on an island, in a lake… *again.*",
 "Follow for more facts that sound _fake._",
]
HL = "<span style='background:var(--accent);color:var(--accent-ink);padding:0 .14em;border-radius:10px;text-shadow:none'>{}</span>"
DEF = """<defs>
<radialGradient id='land' cx='.5' cy='.4' r='.7'><stop offset='0' stop-color='#6fcf6a'/><stop offset='1' stop-color='#2f8a4a'/></radialGradient>
<radialGradient id='lake' cx='.5' cy='.4' r='.7'><stop offset='0' stop-color='#4fb8ff'/><stop offset='1' stop-color='#1b5fb8'/></radialGradient>
<radialGradient id='volc' cx='.5' cy='.4' r='.7'><stop offset='0' stop-color='#a08a6a'/><stop offset='1' stop-color='#5a4630'/></radialGradient>
<radialGradient id='crat' cx='.5' cy='.4' r='.7'><stop offset='0' stop-color='#7cf3ff'/><stop offset='1' stop-color='#1fa6c9'/></radialGradient>
<radialGradient id='rock' cx='.4' cy='.35' r='.7'><stop offset='0' stop-color='#d9d2c4'/><stop offset='1' stop-color='#6b6254'/></radialGradient>
<radialGradient id='dry' cx='.5' cy='.5' r='.7'><stop offset='0' stop-color='#8a6a4a'/><stop offset='1' stop-color='#4a3724'/></radialGradient>
<linearGradient id='cone' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#8c7355'/><stop offset='1' stop-color='#3d2f20'/></linearGradient>
<radialGradient id='lava' cx='.5' cy='.5' r='.6'><stop offset='0' stop-color='#fff1a8'/><stop offset='.5' stop-color='#ff8a2a'/><stop offset='1' stop-color='#ff4d1a' stop-opacity='0'/></radialGradient>
</defs>"""
CX, CY = 540, 900

def nest(show=5, pre=""):
    """top-down nested layers; classes L1..L5 (+ labels)."""
    L = [
     ("L1", 460, 370, "land"), ("L2", 340, 270, "lake"), ("L3", 230, 175, "volc"),
     ("L4", 135, 102, "crat"), ("L5", 36, 27, "rock")]
    o = ""
    for i, (c, rx, ry, g) in enumerate(L[:show]):
        extra = ""
        if c == "L5":
            extra = "<ellipse cx='%d' cy='%d' rx='58' ry='44' fill='none' stroke='#fff' stroke-width='4' opacity='.0' class='ring'/>" % (CX, CY)
        o += (f"<g class='{c}' style='transform-box:fill-box;transform-origin:50% 50%'>"
              f"<ellipse cx='{CX}' cy='{CY}' rx='{rx+14}' ry='{ry+12}' fill='#ffffff' opacity='.12'/>"
              f"<ellipse cx='{CX}' cy='{CY}' rx='{rx}' ry='{ry}' fill='url(#{g})' stroke='#ffffff66' stroke-width='3'/>"
              f"<ellipse cx='{CX-rx*.25:.0f}' cy='{CY-ry*.45:.0f}' rx='{rx*.45:.0f}' ry='{ry*.12:.0f}' fill='#fff' opacity='.12'/></g>")
    return o

def hd(t, top=230, size=92, cls="hk"):
    return (f"<div class='{cls} glow' style='position:absolute;left:50px;right:50px;top:{top}px;text-align:center;font-size:{size}px;"
            f"font-weight:700;line-height:1.08;letter-spacing:-2px'>{t}</div>")

def tag(cls, text, top):
    return pill(text, top, 54, cls)

lines = []
def S(i, scene): lines.append({"text": T[i], "scene": dict({"type": "html", "label": None}, **scene)})

# 0 hook: everything visible frame 0
S(0, {"transition": "fade",
  "html": svg(DEF + "<g class='zz' style='transform-box:view-box;transform-origin:540px 900px'>" + nest(5) + "</g>")
        + hd(f"ISLAND IN A LAKE<br>ON AN ISLAND IN A<br>LAKE ON AN {HL.format('ISLAND')}", 200, 84),
  "anims": [{"sel": ".zz", "at": 0, "dur": 6, "ease": "inOut", "from": {"scale": 1}, "to": {"scale": 1.08}},
            {"sel": ".L5", "at": "w:island#2", "dur": .5, "ease": "back", "from": {"scale": 3}, "to": {"scale": 1}}]})

# 1 sounds fake, real: stamp
S(1, {"html": svg(DEF + "<g style='transform-box:view-box;transform-origin:540px 900px;transform:scale(1.0)'>" + nest(5) + "</g>")
      + "<div class='st' style='position:absolute;left:0;right:0;top:760px;text-align:center'><span class='pill' style='font-size:120px;padding:10px 40px;background:#7cf3ff;color:#00222a;display:inline-block;transform:rotate(-8deg)'>100% REAL</span></div>"
      + "<div class='sf' style='position:absolute;left:0;right:0;top:300px;text-align:center;font-size:110px;font-weight:700;opacity:.9'>🤨 SOUNDS FAKE</div>",
  "anims": [hidden(".st"), {"sel": ".st", "at": "w:real", "dur": .35, "ease": "back", "from": {"opacity": 0, "scale": 2.4}, "to": {"opacity": 1, "scale": 1}},
            {"sel": ".L1,.L2,.L3,.L4,.L5", "at": 0, "dur": 2, "from": {"rotate": -3}, "to": {"rotate": 3}}],
  "sfx": [{"at": "w:real", "name": "thud", "gain": .5}]})

# 2 Luzon
S(2, {"html": svg(DEF + "<g class='zz' style='transform-box:view-box;transform-origin:540px 900px'>" + nest(1) + "</g>")
      + tag("t1", "1 · LUZON 🇵🇭", 330),
  "anims": [{"sel": ".L1", "at": 0, "dur": .6, "ease": "back", "from": {"scale": .3, "opacity": 0}, "to": {"scale": 1, "opacity": 1}},
            {"sel": ".zz", "at": 0, "dur": 4, "from": {"scale": .95}, "to": {"scale": 1.08}}, pop(".t1", "w:luzon")]})

def deep(show, labels, cuew, zoom):
    h = svg(DEF + "<g class='zz' style='transform-box:view-box;transform-origin:540px 900px'>" + nest(show) + "</g>")
    h += "".join(f"<div class='tg{k}' style='position:absolute;left:0;right:0;top:{330 + 0}px;text-align:center;font-size:1px'></div>" for k in range(0))
    return h

# 3 Taal lake
S(3, {"html": svg(DEF + "<g class='zz' style='transform-box:view-box;transform-origin:540px 900px'>" + nest(2) + "</g>")
      + tag("t1", "2 · TAAL LAKE 💧", 330),
  "anims": [{"sel": ".L1", "at": 0, "dur": 3.5, "from": {"scale": 1.0}, "to": {"scale": 1.0}},
            {"sel": ".zz", "at": 0, "dur": 4, "from": {"scale": 1.0}, "to": {"scale": 1.15}},
            {"sel": ".L2", "at": 0, "dur": .6, "ease": "back", "from": {"scale": .3, "opacity": 0}, "to": {"scale": 1, "opacity": 1}}, pop(".t1", "w:taal")],
  "sfx": [{"at": 0.05, "name": "pop", "gain": .35}]})

# 4 volcano island
S(4, {"html": svg(DEF + "<g class='zz' style='transform-box:view-box;transform-origin:540px 900px'>" + nest(3) + "</g>")
      + tag("t1", "3 · VOLCANO ISLAND 🌋", 330),
  "anims": [{"sel": ".zz", "at": 0, "dur": 4, "from": {"scale": 1.1}, "to": {"scale": 1.35}},
            {"sel": ".L3", "at": 0, "dur": .6, "ease": "back", "from": {"scale": .3, "opacity": 0}, "to": {"scale": 1, "opacity": 1}}, pop(".t1", "w:volcano")],
  "sfx": [{"at": 0.05, "name": "pop", "gain": .35}]})

# 5 crater lake
S(5, {"html": svg(DEF + "<g class='zz' style='transform-box:view-box;transform-origin:540px 900px'>" + nest(4) + "</g>")
      + tag("t1", "4 · CRATER LAKE 🌊", 330),
  "anims": [{"sel": ".zz", "at": 0, "dur": 4, "from": {"scale": 1.3}, "to": {"scale": 1.8}},
            {"sel": ".L4", "at": 0, "dur": .6, "ease": "back", "from": {"scale": .3, "opacity": 0}, "to": {"scale": 1, "opacity": 1}}, pop(".t1", "w:another")],
  "sfx": [{"at": 0.05, "name": "pop", "gain": .35}]})

# 6 Vulcan Point: big close rock in water
rocks = ("<g class='vp' style='transform-box:fill-box;transform-origin:50% 100%'>"
         "<ellipse cx='540' cy='1070' rx='210' ry='40' fill='#0e4a66' opacity='.5'/>"
         "<path d='M360 1060 Q380 880 470 850 Q520 780 590 840 Q690 860 720 1060 Z' fill='url(#rock)' stroke='#fff6' stroke-width='3'/>"
         "<path d='M440 960 q40 -50 80 -10 M560 940 q50 -30 70 20' stroke='#6b6254' stroke-width='5' fill='none'/>"
         "<g fill='#4f9f4f'><circle cx='470' cy='852' r='18'/><circle cx='500' cy='835' r='16'/><circle cx='590' cy='842' r='17'/><circle cx='620' cy='858' r='15'/></g></g>")
water = "<rect x='0' y='1020' width='1080' height='300' fill='url(#crat)' opacity='.85'/>"
S(6, {"html": svg(DEF + "<rect class='bgw' x='0' y='700' width='1080' height='620' fill='url(#crat)' opacity='.0'/>" + water + rocks)
      + tag("t1", "5 · VULCAN POINT 🪨", 330)
      + "<div class='tn' style='position:absolute;left:0;right:0;top:1190px;text-align:center;font-size:48px;opacity:.85'>a tiny rock in a crater lake</div>",
  "anims": [{"sel": ".vp", "at": 0, "dur": .6, "ease": "back", "from": {"scale": .2, "opacity": 0}, "to": {"scale": 1, "opacity": 1}},
            {"sel": ".vp", "at": .7, "dur": 3, "from": {"y": 0}, "to": {"y": -14}}, pop(".t1", "w:vulcan"), hidden(".tn"), pop(".tn", "w:rock")],
  "sfx": [{"at": "w:vulcan", "name": "pop", "gain": .4}]})

# 7 five layers russian doll: stacked rings w/ numbers
rows = ""
names = ["LUZON", "TAAL LAKE", "VOLCANO", "CRATER LAKE", "VULCAN POINT"]
cols = ["#6fcf6a", "#4fb8ff", "#a08a6a", "#7cf3ff", "#d9d2c4"]
for i, (n, c) in enumerate(zip(names, cols)):
    w = 900 - i * 100
    rows += (f"<div class='r{i}' style='position:absolute;left:{(1080-w)//2}px;top:{560 + i*118}px;width:{w}px;height:104px;border-radius:52px;background:{c};"
             f"color:#06121a;font-size:50px;font-weight:700;text-align:center;line-height:104px;box-shadow:0 0 30px #0008'>{i+1} · {n}</div>")
S(7, {"html": rows + hd(f"{HL.format('5')} LAYERS", 250, 120),
  "anims": [*[hidden(f".r{i}") for i in range(5)],
            *[{"sel": f".r{i}", "at": cue("w:five", .15 * i), "dur": .4, "ease": "back", "from": {"opacity": 0, "scale": .5, "y": -40}, "to": {"opacity": 1, "scale": 1, "y": 0}} for i in range(5)],
            {"sel": ".r0,.r1,.r2,.r3,.r4", "at": "w:russian", "dur": .5, "ease": "inOut", "to": {"scale": 1.0}}],
  "sfx": [{"at": "w:five", "name": "riser", "gain": .2}]})

# 8 eruption (side view volcano)
smoke = "".join(f"<circle class='sm sm{i}' style='transform-box:fill-box;transform-origin:50% 50%' cx='{540 + random.randint(-60,60)}' cy='{800}' r='{random.randint(60,110)}' fill='#5b5560' opacity='0'/>" for i in range(9))
sparks = "".join(f"<circle class='lv lv{i}' style='transform-box:fill-box;transform-origin:50% 50%' cx='540' cy='820' r='{random.randint(8,16)}' fill='#ff9a2e' opacity='0'/>" for i in range(16))
vol = ("<path d='M60 1260 L430 840 Q540 800 650 840 L1020 1260 Z' fill='url(#cone)' stroke='#fff3' stroke-width='3'/>"
       "<ellipse cx='540' cy='838' rx='125' ry='26' fill='url(#lava)'/>"
       "<path class='flow' d='M520 850 L500 960 L470 1060 L440 1260 L520 1260 L560 1050 Z' fill='#ff6a1a' opacity='0'/>")
random.seed(8)
an8 = [hidden(".yr")] + [pop(".yr", 0)]
for i in range(9):
    an8.append({"sel": f".sm{i}", "at": cue("w:erupted", .05 * i), "dur": 2.4, "ease": "out", "from": {"opacity": .9, "y": 0, "scale": .3}, "to": {"opacity": .0, "y": random.randint(-520, -300), "x": random.randint(-190, 190), "scale": 2.4}})
for i in range(16):
    an8.append({"sel": f".lv{i}", "at": cue("w:erupted", .02 * i), "dur": 1.6, "ease": "out", "from": {"opacity": 1, "x": 0, "y": 0},
                "to": {"opacity": 0, "x": random.randint(-380, 380), "y": random.randint(-640, -240)}})
an8.append({"sel": ".flow", "at": "w:erupted", "dur": 1.2, "from": {"opacity": 0}, "to": {"opacity": .95}})
S(8, {"fx": [{"type": "sparks", "at": "w:erupted"}, {"type": "red", "at": "w:erupted"}], "shake": ["erupted"],
  "html": svg(DEF + smoke + sparks + vol) + hd(HL.format("JANUARY 2020"), 250, 100, "yr")
        + "<div style='position:absolute;left:0;right:0;top:420px;text-align:center;font-size:56px;opacity:.9'>Taal Volcano</div>",
  "anims": an8, "sfx": [{"at": "w:erupted", "name": "boom", "gain": .6}]})

# 9 lake gone: crater top-down, lake ellipse drains
S(9, {"html": svg(DEF + "<g class='zz' style='transform-box:view-box;transform-origin:540px 900px'>"
      + nest(3) + "<ellipse cx='540' cy='900' rx='135' ry='102' fill='url(#dry)' stroke='#fff4' stroke-width='3'/>"
      + "<g class='cr' stroke='#2a1c10' stroke-width='5' fill='none' stroke-linecap='round'><path d='M460 860 l40 30 l-10 40 l50 30'/><path d='M620 850 l-30 40 l30 40'/><path d='M500 960 l-30 30'/></g>"
      + "<g class='L4' style='transform-box:fill-box;transform-origin:50% 50%'><ellipse cx='540' cy='900' rx='135' ry='102' fill='url(#crat)' stroke='#ffffff66' stroke-width='3'/></g>"
      + "<g class='L5' style='transform-box:fill-box;transform-origin:50% 50%'><ellipse cx='540' cy='900' rx='36' ry='27' fill='url(#rock)'/></g></g>")
      + tag("t1", "CRATER LAKE: GONE 🛰️", 330),
  "fx": [{"type": "dust"}],
  "anims": [{"sel": ".zz", "at": 0, "dur": 4, "from": {"scale": 1.5}, "to": {"scale": 1.9}},
            hidden(".cr"),
            {"sel": ".L4", "at": cue("w:crater", .3), "dur": 1.4, "ease": "inOut", "from": {"scale": 1, "opacity": 1}, "to": {"scale": .05, "opacity": 0}},
            {"sel": ".cr", "at": cue("w:crater", 1.0), "dur": .5, "from": {"opacity": 0}, "to": {"opacity": 1}},
            pop(".t1", "w:gone")],
  "sfx": [{"at": cue("w:crater", .3), "name": "whoosh", "gain": .35}, {"at": "w:gone", "name": "thud", "gain": .4}]})

# 10 rain refills (pause 0.6)
drops = "".join(f"<line class='dr dr{i}' x1='{(xx:=random.randint(60,1020))}' y1='400' x2='{xx-10}' y2='460' stroke='#9fdcff' stroke-width='6' stroke-linecap='round' opacity='0'/>" for i in range(24))
random.seed(3)
an10 = [{"sel": ".zz", "at": 0, "dur": 4, "from": {"scale": 1.8}, "to": {"scale": 1.2}},
        {"sel": ".L4", "at": 0, "dur": .01, "from": {"opacity": 0, "scale": .05}},
        {"sel": ".L4", "at": "w:rain", "dur": 2.2, "ease": "inOut", "from": {"opacity": 0, "scale": .05}, "to": {"opacity": 1, "scale": 1}},
        pop(".t1", "w:refilled")]
for i in range(24):
    for k in range(3):
        an10.append({"sel": f".dr{i}", "at": round(0.2 + k * .7 + random.random() * .4, 2), "dur": .55, "ease": "in",
                     "from": {"opacity": .9, "y": 0}, "to": {"opacity": 0, "y": random.randint(500, 800)}})
S(10, {"fx": [{"type": "cold"}],
  "html": svg(DEF + "<g class='zz' style='transform-box:view-box;transform-origin:540px 900px'>" + nest(3)
      + "<g class='L4' style='transform-box:fill-box;transform-origin:50% 50%'><ellipse cx='540' cy='900' rx='135' ry='102' fill='url(#crat)' stroke='#ffffff66' stroke-width='3'/></g>"
      + "<ellipse cx='540' cy='900' rx='36' ry='27' fill='url(#rock)'/></g>" + drops)
      + tag("t1", "REFILLED 🌧️", 330),
  "anims": an10, "sfx": [{"at": 0.1, "name": "tick", "gain": .3}, {"at": "w:refilled", "name": "pop", "gain": .4}]})
lines[-1]["pause"] = 0.6

lines.append({"text": T[11], "scene": {"type": "cta", "label": None, "pre": "follow for more", "word": "@deepdot.facts", "size": 100, "sub": "facts that sound *fake*"}})

IDS = re.findall(r"id='([a-zA-Z]+)'", DEF)
for k, l in enumerate(lines):
    h = l["scene"].get("html")
    if not h: continue
    for n in IDS:
        h = h.replace(f"id='{n}'", f"id='{n}{k}'").replace(f"url(#{n})", f"url(#{n}{k})")
    l["scene"]["html"] = h

reel = {"title": "An island in a lake on an island in a lake on an island", "slug": "vulcan-point", "handle": "@deepdot.facts",
        "look": "space", "theme": {"accent": "#7cf3ff", "accent-ink": "#00222a", "serif": "#d4fbff"},
        "sources": ["https://en.wikipedia.org/wiki/Taal_Volcano_Main_Crater_Lake",
                    "https://www.livescience.com/planet-earth/geology/taal-lake-the-volcanic-crater-that-has-an-island-within-a-lake-within-an-island-within-a-lake-within-an-island",
                    "https://www.amusingplanet.com/2016/12/the-island-in-lake-on-island-in-lake-on.html",
                    "https://jsis.washington.edu/csead/resources/educators/where-in-southeast-asia/vulcan-point/"],
        "lines": lines}
(OUT / "reel.json").write_text(json.dumps(reel, indent=1, ensure_ascii=False))
print("written", len(lines))
