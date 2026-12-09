import json, pathlib, sys, re, random, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "tools"))
from cartoon import svg, pill, pop, hidden, cue, wig, HL

OUT = pathlib.Path(__file__).resolve().parent
T = [
    "You're looking at 47,000 trees. But it's actually *one.*",
    "It's called Pando. Utah.",
    "Every trunk shares one *root system.*",
    "DNA tests in 2008: every stem is *identical.*",
    "106 acres. About 80 football *fields.*",
    "6,000 tons. Like 1,000 *elephants.*",
    "Trunks live 150 years. The roots keep *regrowing.*",
    "Those roots may be 9,000 years old. Older than the *pyramids.*",
    "But now it's *dying.* Elk eat the young shoots.",
    "So people built *fences.*",
    "47,000 trunks. Still just *one* tree.",
    "Follow for more facts that sound _fake._",
]
DEF = """<defs>
<linearGradient id='bark' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#d9d6c8'/><stop offset='.5' stop-color='#fbfaf3'/><stop offset='1' stop-color='#bdb9a8'/></linearGradient>
<radialGradient id='leaf' cx='.4' cy='.35' r='.75'><stop offset='0' stop-color='#fff0a0'/><stop offset='.5' stop-color='#ffd166'/><stop offset='1' stop-color='#e09a2a'/></radialGradient>
<linearGradient id='soil' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#5a3d28'/><stop offset='1' stop-color='#1d120b'/></linearGradient>
<radialGradient id='glow'><stop offset='0' stop-color='#fff2b8'/><stop offset='.4' stop-color='#ffd166' stop-opacity='.7'/><stop offset='1' stop-color='#ffd166' stop-opacity='0'/></radialGradient>
<linearGradient id='grass' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#7ccf5a'/><stop offset='1' stop-color='#3f8a3a'/></linearGradient>
</defs>"""

def aspen(cls, x, base, h=300, w=34, leaf=1.0):
    marks = "".join(f"<ellipse cx='{x+random.randint(-w//3,w//3)}' cy='{base-random.randint(20,h-30)}' rx='{random.randint(4,8)}' ry='2.5' fill='#3a3530' opacity='.7'/>" for _ in range(max(3, h // 45)))
    cy = base - h
    r = 70 * leaf
    return (f"<g class='{cls}' style='transform-box:fill-box;transform-origin:50% 100%'>"
            f"<rect x='{x-w/2}' y='{cy}' width='{w}' height='{h}' rx='{w/3}' fill='url(#bark)'/>{marks}"
            f"<circle cx='{x}' cy='{cy-r*.3}' r='{r}' fill='url(#leaf)'/><circle cx='{x-r*.7}' cy='{cy+r*.2}' r='{r*.7}' fill='url(#leaf)'/>"
            f"<circle cx='{x+r*.7}' cy='{cy+r*.2}' r='{r*.7}' fill='url(#leaf)'/></g>")

def roots(cls, xs, y0, depth=300):
    random.seed(5)
    out = ""
    for i, x in enumerate(xs):
        out += f"<path class='{cls}' d='M{x} {y0} Q{x+random.randint(-40,40)} {y0+depth*.5} {x+random.randint(-60,60)} {y0+depth}' stroke='#ffd166' stroke-width='6' fill='none' stroke-linecap='round'/>"
    out += f"<path class='{cls}' d='M{xs[0]} {y0+90} " + " ".join(f"Q{(xs[i]+xs[i+1])//2} {y0+60+(i%2)*120} {xs[i+1]} {y0+90+((i+1)%2)*40}" for i in range(len(xs)-1)) + f"' stroke='#ffd166' stroke-width='10' fill='none' stroke-linecap='round' style='filter:drop-shadow(0 0 10px #ffd166)'/>"
    return out

def hd(text, top=230, size=92, cls="hk"):
    return (f"<div class='{cls} glow' style='position:absolute;left:50px;right:50px;top:{top}px;text-align:center;font-size:{size}px;"
            f"font-weight:700;line-height:1.08;letter-spacing:-2px'>{text}</div>")

def ground(y=900):
    return (f"<rect x='-20' y='{y}' width='1120' height='{1500-y}' fill='url(#soil)'/><rect x='-20' y='{y-14}' width='1120' height='26' rx='10' fill='url(#grass)'/>")

XS = [150, 290, 430, 570, 710, 850, 960]
lines = []

# 1 hook: forest, then roots revealed
random.seed(1)
trees = "".join(aspen(f"t{i}", x, 900, 230 + (i % 3) * 40, 34) for i, x in enumerate(XS))
lines.append({"text": T[0], "scene": {"type": "html", "label": None, "transition": "fade",
    "html": svg(DEF + ground() + roots("rt", XS, 915, 260) + trees)
    + hd(f"47,000 TREES?<br>OR JUST {HL.format('ONE')}?", 220, 96),
    "anims": [{"sel": ".rt", "at": 0, "dur": .01, "from": {"opacity": 0}},
              {"sel": ".rt", "at": "w:one", "dur": .8, "from": {"opacity": 0}, "to": {"opacity": 1}},
              *[{"sel": f".t{i}", "at": 0, "dur": 3, "from": {"rotate": -1.2}, "to": {"rotate": 1.2}} for i in range(7)]],
    "sfx": [{"at": "w:one", "name": "riser", "gain": .25}]}})

# 2 Utah map
utah = "M180 640 L560 640 L560 760 L900 760 L900 1240 L180 1240 Z"
lines.append({"text": T[1], "scene": {"type": "html", "label": None,
    "html": svg(DEF + f"<path d='{utah}' fill='#c46a3a' stroke='#ffd9b0' stroke-width='6' stroke-linejoin='round'/>"
                f"<text x='540' y='960' text-anchor='middle' font-size='90' font-weight='700' fill='#ffffff55'>UTAH</text>"
                f"<circle class='pr' cx='560' cy='1050' r='90' fill='url(#glow)'/><circle cx='560' cy='1050' r='16' fill='#fff'/>"
                f"<g class='pin' style='transform-box:fill-box;transform-origin:50% 100%'><path d='M560 1040 C510 960 520 900 560 890 C600 900 610 960 560 1040Z' fill='#ff4d4d' stroke='#fff' stroke-width='5'/><circle cx='560' cy='940' r='16' fill='#fff'/></g>")
    + pill("PANDO 🌳", 400, 80, "pn") + hd("", 0),
    "anims": [hidden(".pin"), {"sel": ".pin", "at": "w:utah", "dur": .6, "ease": "back", "from": {"opacity": 0, "y": -300}, "to": {"opacity": 1, "y": 0}},
              {"sel": ".pr", "at": "w:utah", "dur": 1.5, "from": {"scale": .3, "opacity": 1}, "to": {"scale": 1.6, "opacity": 0}},
              hidden(".pn"), pop(".pn", "w:pando")],
    "sfx": [{"at": "w:utah", "name": "thud", "gain": .4}]}})

# 3 root system cutaway
random.seed(3)
XS3 = [180, 320, 460, 600, 740, 880]
t3 = "".join(aspen(f"t{i}", x, 800, 280 + (i % 2) * 60, 34) for i, x in enumerate(XS3))
lines.append({"text": T[2], "scene": {"type": "html", "label": None,
    "html": svg(DEF + ground(800) + roots("rt", XS3, 815, 330) + t3
                + "<circle class='pu' cx='180' cy='905' r='28' fill='url(#glow)'/>")
    + pill("ONE ROOT SYSTEM", 1180, 62, "rs"),
    "anims": [{"sel": ".rt", "at": 0, "dur": 1.2, "from": {"opacity": 0}, "to": {"opacity": 1}},
              {"sel": ".pu", "at": "w:root", "dur": 1.6, "ease": "inOut", "from": {"x": 0}, "to": {"x": 700}},
              hidden(".rs"), pop(".rs", "w:root")]}})

# 4 DNA identical
def helix(cls, cx, y0, n=9):
    s = ""
    for i in range(n):
        y = y0 + i * 62
        a = i * .7
        xl, xr = cx + 70 * math.sin(a), cx - 70 * math.sin(a)
        s += f"<line x1='{xl:.0f}' y1='{y}' x2='{xr:.0f}' y2='{y}' stroke='#7cf3ff' stroke-width='6' opacity='.7'/><circle cx='{xl:.0f}' cy='{y}' r='16' fill='#ffd166'/><circle cx='{xr:.0f}' cy='{y}' r='16' fill='#ff8fd1'/>"
    return f"<g class='{cls}'>{s}</g>"
mini = "".join(aspen(f"m{i}", x, 740, 200, 26, .7) for i, x in enumerate([180, 540, 900]))
lines.append({"text": T[3], "scene": {"type": "html", "label": None, "shake": ["identical"],
    "html": svg(DEF + mini + helix("h1", 180, 790, 8) + helix("h2", 540, 790, 8) + helix("h3", 900, 790, 8)
                + "<text class='eq' x='360' y='1010' font-size='100' font-weight='700' fill='#fff' text-anchor='middle'>=</text><text class='eq' x='720' y='1010' font-size='100' font-weight='700' fill='#fff' text-anchor='middle'>=</text>")
    + pill("SAME DNA 🧬", 280, 70, "dn") + hd("", 0),
    "anims": [{"sel": f".h{i}", "at": 0, "dur": 4, "from": {"y": -20}, "to": {"y": 20}} for i in (1, 2, 3)]
             + [hidden(".eq"), pop(".eq", "w:identical", .3), hidden(".dn"), pop(".dn", "w:dna" if False else "w:2008")],
    "sfx": [{"at": "w:identical", "name": "pop", "gain": .4}]}})

# 5 football fields
random.seed(8)
cells = ""
for i in range(80):
    r, c = divmod(i, 10)
    cells += f"<rect class='ff ff{i}' x='{110+c*86}' y='{600+r*78}' width='78' height='70' rx='8' fill='url(#grass)' stroke='#ffffff88' stroke-width='3'/>"
an5 = [hidden(f".ff{i}") for i in range(80)] + [{"sel": f".ff{i}", "at": .15 + i * .018, "dur": .25, "ease": "back", "from": {"opacity": 0, "scale": .3}, "to": {"opacity": 1, "scale": 1}} for i in range(80)]
lines.append({"text": T[4], "scene": {"type": "html", "label": None,
    "html": svg(DEF + cells) + hd(f"{HL.format('106')} ACRES", 240, 120)
    + "<div class='sb' style='position:absolute;left:0;right:0;top:1240px;text-align:center;font-size:54px;font-weight:700'>🏈 = 1 football field</div>",
    "anims": an5 + [hidden(".sb"), pop(".sb", "w:football")], "sfx": [{"at": "w:acres", "name": "tick", "gain": .3}]}})

# 6 elephants
els = "".join(f"<div class='el el{i}' style='position:absolute;left:{140+(i%8)*100}px;top:{560+(i//8)*108}px;font-size:84px'>🐘</div>" for i in range(48))
an6 = [hidden(f".el{i}") for i in range(48)] + [{"sel": f".el{i}", "at": .15 + i * .03, "dur": .25, "ease": "back", "from": {"opacity": 0, "scale": .3}, "to": {"opacity": 1, "scale": 1}} for i in range(48)]
lines.append({"text": T[5], "scene": {"type": "html", "label": None, "shake": ["elephants"],
    "html": els + hd(f"{HL.format('6,000')} TONS", 230, 120)
    + "<div class='eq6' style='position:absolute;left:0;right:0;top:1200px;text-align:center;font-size:62px;font-weight:700'>≈ 1,000 ELEPHANTS</div>",
    "anims": an6 + [hidden(".eq6"), pop(".eq6", "w:1,000")], "sfx": [{"at": "w:elephants", "name": "thud", "gain": .45}]}})

# 7 trunks die, roots regrow
random.seed(7)
t7 = "".join(aspen(f"o{i}", x, 800, 320, 34) for i, x in enumerate([250, 540, 830])) + "".join(aspen(f"n{i}", x, 800, 220, 28, .7) for i, x in enumerate([180, 400, 690, 900]))
lines.append({"text": T[6], "scene": {"type": "html", "label": None,
    "html": svg(DEF + ground(800) + roots("rt", [180, 400, 540, 690, 900], 815, 320) + t7)
    + pill("TRUNK LIFE ≈ 150 YEARS", 1080, 56, "tl"),
    "anims": [hidden(".tl"), pop(".tl", 0.3)] + [{"sel": f".o{i}", "at": cue("w:150", .6 + i * .15), "dur": .9, "ease": "in", "from": {"rotate": 0, "opacity": 1, "y": 0}, "to": {"rotate": 70 if i % 2 else -70, "opacity": 0, "y": 80}} for i in range(3)]
             + [hidden(f".n{i}") for i in range(4)]
             + [{"sel": f".n{i}", "at": cue("w:roots", .0 + i * .2), "dur": .7, "ease": "back", "from": {"opacity": 0, "scaleY": .1}, "to": {"opacity": 1, "scaleY": 1}} for i in range(4)]}})

# 8 age bars
def bar(cls, top, w, label, col, extra=0, ec="#ffffff55"):
    return (f"<div class='{cls}' style='position:absolute;left:90px;top:{top}px;transform-origin:0 50%'>"
            f"<div style='font-size:50px;font-weight:700;margin-bottom:10px'>{label}</div>"
            f"<div style='display:flex;height:96px'><div style='width:{w}px;background:{col};border-radius:20px {'0 0' if extra else '20px 20px'} 20px'></div>"
            + (f"<div style='width:{extra}px;background:{ec};border-radius:0 20px 20px 0'></div>" if extra else "") + "</div></div>")
lines.append({"text": T[7], "scene": {"type": "html", "label": None,
    "html": hd(f"{HL.format('9,000+')} YEARS", 240, 110)
    + bar("b1", 620, 900 * 4500 // 16000, "GREAT PYRAMID · 4,500 yrs", "#e0b070")
    + bar("b2", 860, 900 * 9000 // 16000, "PANDO ROOTS · 9,000 – 16,000 yrs", "#ffd166", 900 * 7000 // 16000),
    "anims": [{"sel": ".b1", "at": 0.3, "dur": .9, "ease": "out", "from": {"scaleX": .02, "opacity": 0}, "to": {"scaleX": 1, "opacity": 1}},
              hidden(".b2"), {"sel": ".b2", "at": cue("w:9,000", -.2), "dur": 1.2, "ease": "out", "from": {"scaleX": .02, "opacity": 0}, "to": {"scaleX": 1, "opacity": 1}}],
    "sfx": [{"at": "w:pyramids", "name": "thud", "gain": .5}]}})

# 9 dying, deer eats shoots
def deer(cls, x, y):
    return (f"<g class='{cls}' style='transform-box:fill-box;transform-origin:50% 100%'><g transform='translate({x} {y})'>"
            "<rect x='-90' y='-20' width='24' height='110' rx='10' fill='#8a5a34'/><rect x='-40' y='-20' width='24' height='110' rx='10' fill='#8a5a34'/>"
            "<rect x='40' y='-20' width='24' height='110' rx='10' fill='#8a5a34'/><rect x='90' y='-20' width='24' height='110' rx='10' fill='#8a5a34'/>"
            "<ellipse cx='0' cy='-30' rx='140' ry='70' fill='#a8703f'/>"
            "<g class='nk' style='transform-box:fill-box;transform-origin:20% 100%'><path d='M110 -60 L150 -150 L190 -130 L150 -40Z' fill='#a8703f'/><ellipse cx='210' cy='-125' rx='48' ry='30' fill='#b9804c'/><circle cx='222' cy='-135' r='7' fill='#111'/>"
            "<path d='M185 -150 l-10 -60 m10 40 l30 -40 m-20 20 l-40 -20' stroke='#e8d8b0' stroke-width='9' stroke-linecap='round' fill='none'/></g></g></g>")
shoots = "".join(f"<g class='sh sh{i}' style='transform-box:fill-box;transform-origin:50% 100%'><rect x='{480+i*70}' y='1000' width='14' height='80' rx='6' fill='#fbfaf3'/><circle cx='{487+i*70}' cy='990' r='24' fill='url(#leaf)'/></g>" for i in range(3))
lines.append({"text": T[8], "scene": {"type": "html", "label": None, "fx": [{"type": "red", "at": "w:dying"}], "shake": ["dying"],
    "html": svg(DEF + "<rect x='-20' y='1075' width='1120' height='300' fill='url(#soil)'/><rect x='-20' y='1062' width='1120' height='26' rx='10' fill='url(#grass)'/>"
                + shoots + deer("dr", 270, 985))
    + hd(f"IT'S {HL.format('DYING')}", 260, 120),
    "anims": [{"sel": ".dr", "at": 0, "dur": 5, "from": {"x": -40}, "to": {"x": 130}}]
             + [{"sel": f".sh{i}", "at": cue("w:elk", .3 + i * .9), "dur": .3, "ease": "in", "to": {"scale": .05, "opacity": 0}} for i in range(3)]
             + wig(".nk", 0, 5, 12, .6, 0)}})

# 10 fences
fence = "".join(f"<rect x='{70+i*100}' y='940' width='16' height='260' rx='6' fill='#c9a36a'/>" for i in range(11)) + "<rect class='fr' x='70' y='990' width='1010' height='18' rx='8' fill='#c9a36a'/><rect class='fr' x='70' y='1100' width='1010' height='18' rx='8' fill='#c9a36a'/>"
lines.append({"text": T[9], "scene": {"type": "html", "label": None,
    "html": svg(DEF + ground(1200) + "".join(aspen(f"q{i}", x, 1200, 330, 34) for i, x in enumerate([240, 540, 840])) + f"<g class='fn'>{fence}</g>")
    + hd(f"{HL.format('FENCES')} UP 🛡️", 230, 100),
    "anims": [hidden(".fn"), {"sel": ".fn", "at": "w:fences", "dur": .7, "ease": "back", "from": {"opacity": 0, "scaleY": .1}, "to": {"opacity": 1, "scaleY": 1}}],
    "sfx": [{"at": "w:fences", "name": "pop", "gain": .4}]}})

# 11 ending: one glowing tree
t11 = "".join(aspen(f"e{i}", x, 960, 260 + (i % 3) * 50, 30) for i, x in enumerate(XS))
lines.append({"text": T[10], "pause": 0.6, "scene": {"type": "html", "label": None,
    "html": svg(DEF + "<ellipse class='ag' cx='540' cy='760' rx='560' ry='360' fill='url(#glow)' opacity='0'/>" + ground(960) + roots("rt", XS, 975, 260) + t11)
    + hd(f"1 TREE<br>{HL.format('∞')} STORY", 230, 104),
    "anims": [{"sel": ".ag", "at": "w:still", "dur": 1.0, "from": {"opacity": 0, "scale": .6}, "to": {"opacity": .9, "scale": 1}}],
    "sfx": [{"at": "w:still", "name": "boom", "gain": .3}]}})

lines.append({"text": T[11], "scene": {"type": "cta", "label": None, "pre": "follow for more", "word": "@deepdot.facts", "size": 100, "sub": "facts that sound *fake*"}})

IDS = re.findall(r"id='([a-zA-Z]+)'", DEF)
for k, l in enumerate(lines):
    h = l["scene"].get("html")
    if not h: continue
    for n in IDS:
        h = h.replace(f"id='{n}'", f"id='{n}{k}'").replace(f"url(#{n})", f"url(#{n}{k})")
    l["scene"]["html"] = h

reel = {"title": "The forest that is secretly one tree", "slug": "pando-tree", "handle": "@deepdot.facts", "look": "space",
        "theme": {"accent": "#ffd166", "accent-ink": "#2a1a00", "serif": "#fff0c8"},
        "sources": ["https://en.wikipedia.org/wiki/Pando_(tree)", "https://www.fs.usda.gov/r04/fishlake", "https://www.friendsofpando.org/"],
        "lines": lines}
(OUT / "reel.json").write_text(json.dumps(reel, indent=1, ensure_ascii=False))
print("written", len(lines))
