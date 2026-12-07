"""EXAMPLE fact-reel builder with hand-drawn SVG scenes in the space look (the style the owner likes).
Copy to reels/<slug>/build.py, change TEXTS, drawings and OUT, then run it to write reel.json.
All times are word cues ("w:word") or seconds from the scene start: the voice is made later.
Gradient ids are made unique per scene at the end (required: a hidden scene's <defs> breaks later scenes).
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from cartoon import svg, pill, pop, hidden, cue, wig

OUT = pathlib.Path(__file__).resolve().parent.parent / "reels" / "cold-welding-v2"
OUT.mkdir(parents=True, exist_ok=True)

TEXTS = [
    "If two pieces of metal touch in space… they can *fuse* into one.",
    "No glue. No heat. No *welder.*",
    "It's called *cold welding.*",
    "On Earth, every metal hides under a thin layer of *oxide.*",
    "That layer keeps the atoms *apart.*",
    "But in space, there's no *air* to rebuild it.",
    "So clean metal touches clean metal… and the atoms can't tell where one piece *ends.*",
    "In *1991,* NASA's Galileo probe tried to open its giant antenna.",
    "*Three* of its eighteen ribs stayed stuck.",
    "Engineers suspect the metal had *cold-welded.*",
    "It never opened… on the way to *Jupiter.*",
    "So in space… a metal handshake could last *forever.*",
    "Follow for more facts that sound _fake._",
]

HL = "<span style='background:var(--accent);color:var(--accent-ink);padding:0 .14em;border-radius:10px;text-shadow:none'>{}</span>"
DEF = """<defs>
<linearGradient id='steel' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#f4f7fb'/><stop offset='.35' stop-color='#aeb9c8'/><stop offset='.6' stop-color='#e3e9f1'/><stop offset='1' stop-color='#7f8ba0'/></linearGradient>
<linearGradient id='steelE' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ffffff' stop-opacity='.9'/><stop offset='1' stop-color='#ffffff' stop-opacity='0'/></linearGradient>
<radialGradient id='atom' cx='.35' cy='.3' r='.75'><stop offset='0' stop-color='#ffffff'/><stop offset='.35' stop-color='#c9d3e2'/><stop offset='1' stop-color='#5b6880'/></radialGradient>
<radialGradient id='glow'><stop offset='0' stop-color='#ffffff'/><stop offset='.3' stop-color='#d9c6ff' stop-opacity='.9'/><stop offset='1' stop-color='#9b6bff' stop-opacity='0'/></radialGradient>
<linearGradient id='oxide' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#c4502a'/><stop offset='.5' stop-color='#ff8a3d'/><stop offset='1' stop-color='#c4502a'/></linearGradient>
<linearGradient id='jup' x1='0' y1='0' x2='0' y2='1'>
 <stop offset='0' stop-color='#c9a27a'/><stop offset='.12' stop-color='#efe0c8'/><stop offset='.2' stop-color='#b9865b'/><stop offset='.3' stop-color='#f3e6d0'/>
 <stop offset='.42' stop-color='#a86c43'/><stop offset='.5' stop-color='#e9d3b1'/><stop offset='.6' stop-color='#c08a5c'/><stop offset='.7' stop-color='#f1e3cb'/>
 <stop offset='.82' stop-color='#b07a50'/><stop offset='1' stop-color='#d9bc96'/></linearGradient>
<radialGradient id='jshade' cx='.35' cy='.35' r='.75'><stop offset='.55' stop-color='#000' stop-opacity='0'/><stop offset='1' stop-color='#000' stop-opacity='.65'/></radialGradient>
<linearGradient id='foil' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#ffe08a'/><stop offset='.5' stop-color='#c8902e'/><stop offset='1' stop-color='#f5c75a'/></linearGradient>
</defs>"""


def block(cls, x, y, w=300, h=300):
    return (f"<g class='{cls}'><rect x='{x}' y='{y}' width='{w}' height='{h}' rx='22' fill='url(#steel)' stroke='#ffffff55' stroke-width='3'/>"
            f"<rect x='{x+14}' y='{y+12}' width='{w-28}' height='{h*.28:.0f}' rx='16' fill='url(#steelE)' opacity='.55'/>"
            f"<path d='M{x+30} {y+h-40} l{w*.5:.0f} 0' stroke='#ffffff66' stroke-width='5' stroke-linecap='round'/></g>")


def lattice(cls, x0, y0, cols, rows, gap=92, r=30, oxide=None):
    pts = [(x0 + c * gap, y0 + rr * gap) for rr in range(rows) for c in range(cols)]
    bonds = "".join(f"<line x1='{x}' y1='{y}' x2='{x+gap}' y2='{y}' stroke='#9fb0c8' stroke-width='6' opacity='.5'/>" for x, y in pts if x < x0 + (cols - 1) * gap)
    bonds += "".join(f"<line x1='{x}' y1='{y}' x2='{x}' y2='{y+gap}' stroke='#9fb0c8' stroke-width='6' opacity='.5'/>" for x, y in pts if y < y0 + (rows - 1) * gap)
    atoms = "".join(f"<circle cx='{x}' cy='{y}' r='{r}' fill='url(#atom)'/>" for x, y in pts)
    ox = ""
    if oxide == "top":
        ox = f"<g class='{cls}-ox'><rect x='{x0-r-10}' y='{y0-r-36}' width='{(cols-1)*gap+2*r+20}' height='30' rx='14' fill='url(#oxide)' style='filter:drop-shadow(0 0 12px #ff7a30)'/></g>"
    if oxide == "bottom":
        yb = y0 + (rows - 1) * gap + r + 6
        ox = f"<g class='{cls}-ox'><rect x='{x0-r-10}' y='{yb}' width='{(cols-1)*gap+2*r+20}' height='30' rx='14' fill='url(#oxide)' style='filter:drop-shadow(0 0 12px #ff7a30)'/></g>"
    return f"<g class='{cls}'>{bonds}{atoms}{ox}</g>"


def jupiter(cx, cy, r, cls="jp"):
    return (f"<g class='{cls}'><circle cx='{cx}' cy='{cy}' r='{r*1.08:.0f}' fill='#e7c08a' opacity='.18' style='filter:blur(30px)'/>"
            f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='url(#jup)'/>"
            f"<ellipse cx='{cx + r*.28:.0f}' cy='{cy + r*.28:.0f}' rx='{r*.17:.0f}' ry='{r*.09:.0f}' fill='#c0573b' opacity='.9'/>"
            f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='url(#jshade)'/></g>")


def probe(cls, cx, cy, s=1.0, antenna="closed"):
    # simple Galileo silhouette: foil body, booms, RTGs, umbrella antenna on top
    if antenna == "closed":
        ant = "<path d='M0 -120 L-26 -330 L26 -330 Z' fill='#e8ecf4' stroke='#ffffff' stroke-width='3'/><rect x='-5' y='-345' width='10' height='30' fill='#cfd6e2'/>"
    else:  # lopsided, half open
        ribs = ""
        import math
        for i in range(18):
            a = -math.pi / 2 + (i - 8.5) * (math.pi / 17) * 1.0
            L = 120 if i not in (2, 3, 4) else 40
            ribs += f"<line x1='0' y1='-150' x2='{L*math.cos(a)*1.6:.0f}' y2='{-150 + L*math.sin(a):.0f}' stroke='{'#ff5a5a' if i in (2,3,4) else '#e8ecf4'}' stroke-width='6' stroke-linecap='round'/>"
        ant = f"<path d='M-190 -190 Q0 -330 190 -190 L60 -170 Q0 -200 -60 -170 Z' fill='#e8ecf4' opacity='.18'/>{ribs}"
    return (f"<g transform='translate({cx} {cy}) scale({s})'><g class='{cls}' style='transform-box:fill-box;transform-origin:50% 50%'>"
            f"<line x1='0' y1='0' x2='0' y2='-150' stroke='#cfd6e2' stroke-width='10'/>"
            f"<line x1='-40' y1='40' x2='-260' y2='120' stroke='#cfd6e2' stroke-width='7'/><line x1='40' y1='40' x2='260' y2='120' stroke='#cfd6e2' stroke-width='7'/>"
            f"<rect x='-290' y='105' width='60' height='34' rx='8' fill='#8b93a3'/><rect x='230' y='105' width='60' height='34' rx='8' fill='#8b93a3'/>"
            f"<line x1='0' y1='80' x2='0' y2='320' stroke='#cfd6e2' stroke-width='5'/><circle cx='0' cy='322' r='10' fill='#cfd6e2'/>"
            f"<polygon points='-70,-40 70,-40 90,20 70,80 -70,80 -90,20' fill='url(#foil)' stroke='#ffe9a8' stroke-width='3'/>"
            f"<rect x='-40' y='-10' width='80' height='40' rx='6' fill='#2a2f3a' opacity='.6'/>{ant}</g></g>")


def antenna_top(cls, cx, cy, R=330, stuck=(13, 14, 15)):
    import math
    mesh, ribs = "", ""
    for i in range(18):
        a = 2 * math.pi * i / 18 - math.pi / 2
        b = 2 * math.pi * (i + 1) / 18 - math.pi / 2
        if i not in stuck and (i + 1) % 18 not in stuck:
            mesh += (f"<path d='M{cx} {cy} L{cx+R*math.cos(a):.0f} {cy+R*math.sin(a):.0f} L{cx+R*math.cos(b):.0f} {cy+R*math.sin(b):.0f} Z' "
                     f"fill='#dfe6f2' opacity='{.16 if i % 2 else .10}'/>")
        st = i in stuck
        L = R * (.28 if st else 1)
        ribs += (f"<g class='{cls}-r{i}' style='transform-box:view-box;transform-origin:{cx}px {cy}px'>"
                 f"<line x1='{cx}' y1='{cy}' x2='{cx+L*math.cos(a):.0f}' y2='{cy+L*math.sin(a):.0f}' stroke='{'#ff4d4d' if st else '#f2f5fa'}' "
                 f"stroke-width='{12 if st else 8}' stroke-linecap='round' style='{'filter:drop-shadow(0 0 14px #ff3b3b)' if st else ''}'/></g>")
    return f"<g class='{cls}'><g class='{cls}-mesh'>{mesh}</g>{ribs}<circle cx='{cx}' cy='{cy}' r='34' fill='url(#foil)'/></g>"


def hd(text, top=230, size=92, cls="hk"):
    return (f"<div class='{cls} glow' style='position:absolute;left:50px;right:50px;top:{top}px;text-align:center;font-size:{size}px;"
            f"font-weight:700;line-height:1.08;letter-spacing:-2px'>{text}</div>")


lines = []

# 1 hook: two blocks slide together and fuse (on screen from frame 0)
lines.append({"text": TEXTS[0], "scene": {
    "type": "html", "label": None, "transition": "fade",
    "html": svg(DEF + "<circle class='fz' cx='540' cy='1000' r='260' fill='url(#glow)' opacity='0'/>"
                + block("bl", 150, 850) + block("br", 630, 850)
                + "<rect class='seam' x='532' y='850' width='16' height='300' rx='8' fill='#fff' opacity='0' style='filter:drop-shadow(0 0 24px #c9a7ff)'/>")
    + hd(f"IN SPACE, METAL<br>{HL.format('FUSES')} ON TOUCH"),
    "anims": [{"sel": ".bl", "at": 0, "dur": 1.0, "from": {"x": 0, "rotate": -4}, "to": {"x": 20, "rotate": -2}},
              {"sel": ".br", "at": 0, "dur": 1.0, "from": {"x": 0, "rotate": 4}, "to": {"x": -20, "rotate": 2}},
              {"sel": ".bl", "at": "w:touch", "dur": .7, "ease": "in", "to": {"x": 90, "rotate": 0}},
              {"sel": ".br", "at": "w:touch", "dur": .7, "ease": "in", "to": {"x": -90, "rotate": 0}},
              {"sel": ".seam", "at": cue("w:touch", .7), "dur": .15, "from": {"opacity": 0}, "to": {"opacity": 1}},
              {"sel": ".fz", "at": cue("w:touch", .7), "dur": .3, "from": {"opacity": 0, "scale": .6}, "to": {"opacity": .9, "scale": 1}},
              {"sel": ".seam", "at": "w:fuse", "dur": .9, "to": {"opacity": 0}},
              {"sel": ".fz", "at": "w:fuse", "dur": 1.2, "to": {"opacity": 0, "scale": 1.6}}],
    "sfx": [{"at": cue("w:touch", .7), "name": "thud", "gain": .5}, {"at": "w:fuse", "name": "riser", "gain": .2}]}})

# 2 no glue / heat / welder
rows = [("🧴", "glue", 620), ("🔥", "heat", 840), ("🔧", "welder", 1060)]
html2 = ""
an2 = []
for i, (em, w, top) in enumerate(rows):
    html2 += (f"<div class='r{i}' style='position:absolute;left:0;right:0;top:{top}px;text-align:center;font-size:120px;font-weight:700'>"
              f"<span style='position:relative;display:inline-block'>{em} {w}"
              f"<span class='x{i}' style='position:absolute;left:-20px;right:-20px;top:50%;height:16px;margin-top:-8px;background:#ff4d4d;border-radius:8px;transform-origin:0 50%;box-shadow:0 0 20px #ff4d4d'></span></span></div>")
    an2 += [hidden(f".r{i}"), pop(f".r{i}", f"w:{w}" if w != "welder" else "w:welder", .35),
            {"sel": f".x{i}", "at": 0, "dur": .01, "from": {"scaleX": 0}},
            {"sel": f".x{i}", "at": cue(f"w:{w}", .3), "dur": .25, "ease": "out", "from": {"scaleX": 0}, "to": {"scaleX": 1}}]
lines.append({"text": TEXTS[1], "scene": {"type": "html", "label": None, "html": html2, "anims": an2,
              "sfx": [{"at": cue("w:glue", .3), "name": "tick", "gain": .4}, {"at": cue("w:heat", .3), "name": "tick", "gain": .4}]}})

# 3 cold welding title
lines.append({"text": TEXTS[2], "scene": {
    "type": "html", "label": None, "fx": [{"type": "cold"}],
    "html": svg(DEF + block("cb", 390, 1080, 300, 170))
    + "<div class='cwt' style='position:absolute;left:0;right:0;top:640px;text-align:center'>"
      "<div style='font-size:150px;font-weight:700;letter-spacing:-4px;line-height:1;color:#dff6ff;text-shadow:0 0 30px #7fd8ff,0 0 80px #3aa8ff'>COLD<br>WELDING</div>"
      "<div style='font-size:46px;opacity:.8;margin-top:24px'>no heat · no glue · just touch</div></div>",
    "anims": [hidden(".cwt"), {"sel": ".cwt", "at": "w:cold", "dur": .5, "ease": "back", "from": {"opacity": 0, "scale": 1.4}, "to": {"opacity": 1, "scale": 1}},
              {"sel": ".cb", "at": 0, "dur": 3, "from": {"y": 30}, "to": {"y": 0}}]}})

# 4 oxide layer on earth
lines.append({"text": TEXTS[3], "scene": {
    "type": "html", "label": None,
    "html": svg(DEF + lattice("la", 310, 900, 6, 4, oxide="top"))
    + pill("ON EARTH 🌍", 300, 60, "pe")
    + "<div class='oxl' style='position:absolute;left:0;right:0;top:760px;text-align:center'><span class='pill' style='font-size:52px;padding:6px 26px;background:#ff8a3d;color:#2a0d00'>OXIDE LAYER</span></div>",
    "anims": [pop(".pe", 0), {"sel": ".la", "at": 0, "dur": 3, "from": {"scale": .9}, "to": {"scale": 1.02}},
              {"sel": ".la-ox", "at": 0, "dur": .01, "from": {"opacity": 0}},
              {"sel": ".la-ox", "at": cue("w:thin", -.1), "dur": .6, "from": {"opacity": 0, "y": -40}, "to": {"opacity": 1, "y": 0}},
              hidden(".oxl"), pop(".oxl", "w:oxide")]}})

# 5 keeps atoms apart
lines.append({"text": TEXTS[4], "scene": {
    "type": "html", "label": None, "shake": ["apart"],
    "html": svg(DEF + lattice("lt", 310, 480, 6, 3, oxide="bottom") + lattice("lb", 310, 960, 6, 3, oxide="top"))
    + "<div class='nx' style='position:absolute;left:0;right:0;top:770px;text-align:center;font-size:110px;font-weight:700;color:#ff4d4d;text-shadow:0 0 24px #ff4d4d'>✕</div>",
    "anims": [{"sel": ".lt", "at": 0, "dur": .9, "ease": "in", "from": {"y": -120}, "to": {"y": 0}},
              {"sel": ".lb", "at": 0, "dur": .9, "ease": "in", "from": {"y": 120}, "to": {"y": 0}},
              {"sel": ".lt", "at": "w:apart", "dur": .4, "ease": "out", "to": {"y": -70}},
              {"sel": ".lb", "at": "w:apart", "dur": .4, "ease": "out", "to": {"y": 70}},
              hidden(".nx"), pop(".nx", "w:apart", .3)],
    "sfx": [{"at": "w:apart", "name": "thud", "gain": .45}]}})

# 6 in space: oxide scraped off, no air to rebuild
import random
random.seed(4)
specks = "".join(f"<circle class='sp sp{i}' cx='{random.randint(300,780)}' cy='{random.choice([720,960])+random.randint(-8,8)}' r='{random.randint(7,13)}' fill='#ff8a3d'/>" for i in range(26))
an6 = [pop(".ps", 0), hidden(".na"), pop(".na", "w:air"),
       {"sel": ".lt-ox", "at": cue("w:space", .1), "dur": .3, "from": {"opacity": 1}, "to": {"opacity": 0}},
       {"sel": ".lb-ox", "at": cue("w:space", .1), "dur": .3, "from": {"opacity": 1}, "to": {"opacity": 0}}]
for i in range(26):
    an6 += [{"sel": f".sp{i}", "at": 0, "dur": .01, "from": {"opacity": 0}},
            {"sel": f".sp{i}", "at": cue("w:space", .1), "dur": 2.2, "ease": "out", "from": {"opacity": 1, "x": 0, "y": 0},
             "to": {"opacity": 0, "x": random.randint(-420, 420), "y": random.randint(-260, 260)}}]
lines.append({"text": TEXTS[5], "scene": {
    "type": "html", "label": None,
    "html": svg(DEF + lattice("lt", 310, 500, 6, 3, oxide="bottom") + lattice("lb", 310, 1010, 6, 3, oxide="top") + specks)
    + pill("IN SPACE 🚀", 300, 60, "ps")
    + "<div class='na' style='position:absolute;left:0;right:0;top:810px;text-align:center;font-size:58px;font-weight:700'>no air = no new layer</div>",
    "anims": an6, "sfx": [{"at": cue("w:space", .1), "name": "whoosh", "gain": .4}]}})

# 7 atoms join: two lattices become one
lines.append({"text": TEXTS[6], "scene": {
    "type": "html", "label": None,
    "html": svg(DEF + "<ellipse class='jg' cx='540' cy='862' rx='420' ry='120' fill='url(#glow)' opacity='0'/>"
                + lattice("lt", 310, 540, 6, 3) + lattice("lb", 310, 1092, 6, 3)
                + "".join(f"<line class='nb' x1='{310+c*92}' y1='{816}' x2='{310+c*92}' y2='{908}' stroke='#d9c6ff' stroke-width='8' opacity='0'/>" for c in range(6)))
    + pill("WHERE'S THE SEAM? 🤯", 300, 60, "ws"),
    "anims": [{"sel": ".lt", "at": 0, "dur": 1.6, "ease": "inOut", "from": {"y": -160}, "to": {"y": 0}},
              {"sel": ".lb", "at": 0, "dur": 1.6, "ease": "inOut", "from": {"y": 160}, "to": {"y": -92}},
              {"sel": ".lb", "at": "w:atoms", "dur": .8, "ease": "out", "to": {"y": -184}},
              {"sel": ".lt", "at": "w:atoms", "dur": .8, "ease": "out", "to": {"y": 92}},
              {"sel": ".nb", "at": cue("w:atoms", .6), "dur": .4, "from": {"opacity": 0}, "to": {"opacity": .9}},
              {"sel": ".jg", "at": cue("w:atoms", .6), "dur": .5, "from": {"opacity": 0}, "to": {"opacity": .8}},
              {"sel": ".jg", "at": "w:ends", "dur": 1.2, "to": {"opacity": .25}},
              hidden(".ws"), pop(".ws", "w:ends")],
    "sfx": [{"at": cue("w:atoms", .6), "name": "pop", "gain": .35}]}})

# 8 1991 Galileo
lines.append({"text": TEXTS[7], "scene": {
    "type": "html", "label": None,
    "html": svg(DEF + jupiter(930, 1650, 520) + probe("pr", 470, 1020, .95))
    + hd(f"{HL.format('1991')}", 250, 150, "yr")
    + "<div class='gl' style='position:absolute;left:0;right:0;top:450px;text-align:center;font-size:52px;opacity:.85'>NASA's Galileo, bound for Jupiter</div>",
    "anims": [{"sel": ".pr", "at": 0, "dur": 5, "from": {"rotate": -6, "x": -20}, "to": {"rotate": 4, "x": 30}},
              {"sel": ".jp", "at": 0, "dur": 5, "from": {"scale": 1}, "to": {"scale": 1.06}},
              {"sel": ".yr", "at": 0, "dur": .45, "ease": "back", "from": {"scale": 1.5, "opacity": 0}, "to": {"scale": 1, "opacity": 1}},
              hidden(".gl"), pop(".gl", "w:galileo")]}})

# 9 3 of 18 ribs stuck
an9 = [{"sel": ".an", "at": 0, "dur": 4, "from": {"rotate": -10}, "to": {"rotate": 6}}, hidden(".ct"), pop(".ct", "w:three", .35),
       {"sel": ".an-mesh", "at": 0, "dur": .01, "from": {"opacity": 0}},
       {"sel": ".an-mesh", "at": .1, "dur": 1.0, "to": {"opacity": 1}}]
for i in range(18):
    an9 += [{"sel": f".an-r{i}", "at": 0, "dur": 1.0, "ease": "out", "from": {"scale": .15}, "to": {"scale": 1}}]
lines.append({"text": TEXTS[8], "scene": {
    "type": "html", "label": None, "shake": ["stuck"],
    "html": svg(DEF + antenna_top("an", 540, 900))
    + "<div class='ct' style='position:absolute;left:0;right:0;top:300px;text-align:center'><span class='pill' style='font-size:76px;padding:8px 36px;background:#ff4d4d;color:#fff'>3 / 18 STUCK</span></div>",
    "anims": an9, "sfx": [{"at": "w:stuck", "name": "thud", "gain": .55}]}})

# 10 engineers suspect cold welding: pulse at stuck ribs
import math
pts = [(540 + 330 * .28 * math.cos(2 * math.pi * i / 18 - math.pi / 2), 900 + 330 * .28 * math.sin(2 * math.pi * i / 18 - math.pi / 2)) for i in (13, 14, 15)]
pulses = "".join(f"<circle class='pu' cx='{x:.0f}' cy='{y:.0f}' r='60' fill='url(#glow)' style='transform-box:fill-box;transform-origin:center'/>" for x, y in pts)
lines.append({"text": TEXTS[9], "scene": {
    "type": "html", "label": None,
    "html": svg(DEF + "<g class='zm' style='transform-box:view-box;transform-origin:450px 905px'>" + antenna_top("an", 540, 900) + pulses + "</g>")
    + "<div class='cq' style='position:absolute;left:0;right:0;top:300px;text-align:center'><span class='pill' style='font-size:64px;padding:8px 32px'>COLD-WELDED? 🔩</span></div>",
    "anims": [{"sel": ".zm", "at": 0, "dur": 2.4, "ease": "inOut", "from": {"scale": 1}, "to": {"scale": 1.6}},
              *wig(".pu", 0, 4, .35, .7, 1, "scale"),
              hidden(".cq"), pop(".cq", "w:cold")]}})

# 11 never opened, on the way to Jupiter
lines.append({"text": TEXTS[10], "scene": {
    "type": "html", "label": None,
    "html": svg(DEF + jupiter(780, 1500, 640) + probe("pr", 420, 760, .85, antenna="broken")),
    "anims": [{"sel": ".pr", "at": 0, "dur": 4, "ease": "inOut", "from": {"x": -60, "y": -30, "rotate": -8}, "to": {"x": 60, "y": 40, "rotate": 6}},
              {"sel": ".jp", "at": 0, "dur": 4, "from": {"scale": .96}, "to": {"scale": 1.04}}]}})

# 12 handshake forever
lines.append({"text": TEXTS[11], "scene": {
    "type": "html", "label": None,
    "html": svg(DEF + "<circle class='fg' cx='540' cy='1000' r='300' fill='url(#glow)' opacity='.35'/>"
                + block("bl", 240, 870, 300, 260) + block("br", 540, 870, 300, 260))
    + "<div class='inf' style='position:absolute;left:0;right:0;top:420px;text-align:center;font-size:130px;font-weight:700;letter-spacing:-3px;text-shadow:0 0 40px #c9a7ff'>FOREVER ∞</div>",
    "anims": [{"sel": ".fg", "at": 0, "dur": 4, "from": {"scale": .9, "opacity": .25}, "to": {"scale": 1.15, "opacity": .55}},
              {"sel": ".bl", "at": 0, "dur": 4, "from": {"rotate": -2}, "to": {"rotate": 2}},
              {"sel": ".br", "at": 0, "dur": 4, "from": {"rotate": -2}, "to": {"rotate": 2}},
              hidden(".inf"), {"sel": ".inf", "at": "w:forever", "dur": .5, "ease": "back", "from": {"opacity": 0, "scale": .5}, "to": {"opacity": 1, "scale": 1}}],
    "sfx": [{"at": "w:forever", "name": "boom", "gain": .35}]}})

# 13 CTA
lines.append({"text": TEXTS[12], "scene": {"type": "cta", "label": None, "pre": "follow for more", "word": "@deepdot.facts", "size": 100, "sub": "facts that sound *fake*"}})

import re
IDS = re.findall(r"id='([a-zA-Z]+)'", DEF)
for k, l in enumerate(lines):
    h = l["scene"].get("html")
    if not h:
        continue
    for name in IDS:
        h = h.replace(f"id='{name}'", f"id='{name}{k}'").replace(f"url(#{name})", f"url(#{name}{k})")
    l["scene"]["html"] = h

reel = {"title": "In space, metal fuses on touch", "slug": "cold-welding-v2", "handle": "@deepdot.facts",
        "look": "space", "theme": {"accent": "#c9a7ff", "accent-ink": "#14082a", "serif": "#e6dcff"},
        "sources": ["https://en.wikipedia.org/wiki/Cold_welding",
                    "https://www.jpl.nasa.gov/news/galileo-antenna-deployment-problem-under-analysis/",
                    "https://appel.nasa.gov/2011/05/13/galileos-rocky-road-to-jupiter/"],
        "lines": lines}
(OUT / "reel.json").write_text(json.dumps(reel, indent=1, ensure_ascii=False))
print("written", len(lines))
