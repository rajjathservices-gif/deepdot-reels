import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "tools"))
from cartoon import *

OUT = pathlib.Path(__file__).resolve().parent
TEXTS = [
    "What should you do if you fall into *quicksand?*",
    "Most people *thrash* and panic. That's a *mistake.*",
    "The more you struggle, the *deeper* you sink.",
    "Step one: *relax.* You can't go under.",
    "Quicksand is twice as dense as you, so you *float* higher than in water.",
    "Step two: lean back and spread your *arms.*",
    "Step three: never *yank.* Pulling one foot out takes the force of lifting a *car.*",
    "So wiggle *slowly* and paddle to solid ground.",
    "Now *he's* the one stuck.",
]
_n = [0]
def sand(top, p, extra=""):
    _n[0] += 1
    return (f"<defs><linearGradient id='{p}sg' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#e8bf72'/><stop offset='1' stop-color='#9a6a30'/></linearGradient></defs>"
            f"<g class='{p}sd'><rect x='-100' y='{top}' width='1280' height='{1980-top}' fill='url(#{p}sg)'/>"
            f"<ellipse cx='540' cy='{top}' rx='640' ry='26' fill='#f3d38f'/>"
            f"<ellipse cx='260' cy='{top+70}' rx='150' ry='12' fill='#c89a52' opacity='.7'/><ellipse cx='800' cy='{top+130}' rx='190' ry='14' fill='#c89a52' opacity='.7'/>{extra}</g>")
def ripple(p, cx, cy):
    return "".join(f"<ellipse class='{p}-rp{i}' cx='{cx}' cy='{cy}' rx='90' ry='18' fill='none' stroke='#fff3cf' stroke-width='5' opacity='0'/>" for i in range(3))
def ripples(p, t0, n=6, per=.7):
    out = []
    for i in range(3):
        for k in range(n):
            out.append({"sel": f".{p}-rp{i}", "at": cue(t0, k * per + i * per / 3), "dur": per, "ease": "out",
                        "from": {"opacity": .9, "scaleX": .4, "scaleY": .4}, "to": {"opacity": 0, "scaleX": 2.4, "scaleY": 2.4}})
    return out
def hook(txt, top=230, size=94):
    return f"<div class='hook glow' style='position:absolute;left:50px;right:50px;top:{top}px;text-align:center;font-size:{size}px;font-weight:700;line-height:1.08;letter-spacing:-2px'>{txt}</div>"
def S(**k):
    d = {"type": "html", "label": None}; d.update(k); return d

lines = []
# 1 hook
lines.append({"text": TEXTS[0], "scene": S(transition="fade", fx=[{"type":"dust","at":0}], sfx=[{"at":0.05,"name":"boom","gain":.35}],
  html=svg(person("g1", 540, 760, 1.45, "shock") + sand(930, "a", ripple("a", 540, 935))) + hook(f"FALLING INTO<br>{HL.format('QUICKSAND?')}"),
  anims=[{"sel": ".g1", "at": 0, "dur": 3.4, "ease": "linear", "from": {"y": 0, "rotate": -4}, "to": {"y": 120, "rotate": 5}},
         *wig(".g1-al", 0, 3.4, 40, .5, 25), *wig(".g1-ar", 0, 3.4, 40, .5, -25), *ripples("a", 0, 5)])})
# 2 panic mistake
lines.append({"text": TEXTS[1], "scene": S(shake=["mistake"], fx=[{"type":"red","at":"w:mistake"}],
  html=svg(person("g2", 540, 800, 1.8, "shock") + sand(1010, "b", ripple("b", 540, 1015)))
  + "<div class='stamp' style='position:absolute;left:0;right:0;top:330px;text-align:center'><span style='display:inline-block;transform:rotate(-9deg);border:12px solid #ff3b3b;color:#ff3b3b;background:rgba(10,0,0,.55);font-size:130px;font-weight:700;padding:4px 40px;border-radius:24px;letter-spacing:4px'>MISTAKE</span></div>",
  anims=[*face_init("g2", "shock"), *face_to("g2", "scream", "w:thrash"),
         *wig(".g2-al", "w:thrash", 6, 45, .26, 60), *wig(".g2-ar", "w:thrash", 6, 45, .26, -60), *wig(".g2", "w:thrash", 6, 4, .2, 0),
         *ripples("b", "w:thrash", 8, .5),
         {"sel": ".stamp", "at": 0, "dur": .01, "from": {"opacity": 0}},
         {"sel": ".stamp", "at": "w:mistake", "dur": .22, "ease": "out", "from": {"opacity": 0, "scale": 2.4}, "to": {"opacity": 1, "scale": 1}}],
  sfx=[{"at": "w:mistake", "name": "thud", "gain": .6}])})
# 3 deeper
lines.append({"text": TEXTS[2], "scene": S(fx=[{"type":"red","at":"w:deeper"}],
  html=svg("<g class='sk'>" + person("g3", 540, 740, 1.6, "scream") + "</g>" + sand(960, "c", ripple("c", 540, 965)))
  + pill("DEEPER ⬇", 1130, 70, "dp"),
  anims=[*wig(".g3-al", 0, 4, 45, .26, 60), *wig(".g3-ar", 0, 4, 45, .26, -60),
         {"sel": ".sk", "at": 0, "dur": 3.4, "ease": "inOut", "from": {"y": 0}, "to": {"y": 250}},
         hidden(".dp"), pop(".dp", "w:deeper"), *ripples("c", 0, 6, .6)],
  sfx=[{"at": "w:deeper", "name": "riser", "gain": .25}])})
# 4 relax
lines.append({"text": TEXTS[3], "scene": S(
  html=svg(person("g4", 540, 770, 1.6, "scream") + sand(1000, "d", ripple("d", 540, 1005))) + pill("STEP 1", 230, 70, "stp") + pill("can't go under ✓", 1150, 56, "cu"),
  anims=[pop(".stp", 0), *face_init("g4", "scream"), *face_to("g4", "calm", "w:relax"),
         {"sel": ".g4-al", "at": 0, "dur": .5, "from": {"rotate": 60}, "to": {"rotate": 8}}, {"sel": ".g4-ar", "at": 0, "dur": .5, "from": {"rotate": -60}, "to": {"rotate": -8}},
         {"sel": ".g4", "at": 0, "dur": 1.5, "ease": "out", "from": {"y": 80}, "to": {"y": 0}},
         hidden(".cu"), pop(".cu", "w:under")])})
# 5 float: density bars
lines.append({"text": TEXTS[4], "scene": S(fx=[{"type":"dust","at":0}],
  html=svg("<g class='fl'>" + person("g5", 540, 830, 1.2, "smile") + "</g>" + sand(900, "e")
  + "<rect x='230' y='1180' width='140' height='20' rx='8' fill='#fff' class='b1'/><rect x='710' y='1180' width='140' height='20' rx='8' fill='#ffb547' class='b2'/>"),
  anims=[{"sel": ".fl", "at": 0, "dur": 3.5, "ease": "inOut", "from": {"y": 40}, "to": {"y": -10}},
         *wig(".fl", 0, 4, 2, 1.4, 0),
         hidden(".t1"), hidden(".t2")],
  extra=None)})
lines[-1]["scene"].pop("extra")
lines[-1]["scene"]["html"] += ("<div class='t1' style='position:absolute;left:150px;width:300px;top:1215px;text-align:center;font-size:48px'>you<br><b>1</b></div>"
  "<div class='t2' style='position:absolute;left:630px;width:300px;top:1215px;text-align:center;font-size:48px'>quicksand<br><b>2</b></div>")
lines[-1]["scene"]["anims"] += [
  {"sel": ".b1", "at": "w:twice", "dur": .5, "from": {"@height": 20}, "to": {"@height": 20}},
  {"sel": ".t1", "at": "w:dense-0.3", "dur": .3, "from": {"opacity": 0}, "to": {"opacity": 1}},
  {"sel": ".t2", "at": "w:twice", "dur": .3, "from": {"opacity": 0}, "to": {"opacity": 1}},
  {"sel": ".b2", "at": "w:twice", "dur": .6, "ease": "back", "from": {"scaleX": .5}, "to": {"scaleX": 1}}]
lines[-1]["scene"]["sfx"] = [{"at": "w:float", "name": "pop", "gain": .4}]
# 6 lean back
lines.append({"text": TEXTS[5], "scene": S(
  html=svg(person("g6", 540, 880, 1.3, "calm") + sand(1000, "f")) + pill("STEP 2", 230, 70, "stp") + pill("spread out = more float", 1130, 54, "sp"),
  anims=[pop(".stp", 0), {"sel": ".g6", "at": "w:lean-0.1", "dur": .9, "ease": "inOut", "from": {"rotate": 0, "y": 0}, "to": {"rotate": -62, "y": 90}},
         {"sel": ".g6-al", "at": "w:spread", "dur": .5, "ease": "back", "from": {"rotate": 0}, "to": {"rotate": 95}},
         {"sel": ".g6-ar", "at": "w:spread", "dur": .5, "ease": "back", "from": {"rotate": 0}, "to": {"rotate": -95}},
         hidden(".sp"), pop(".sp", "w:arms")])})
# 7 car
car = ("<g class='car'><rect x='-190' y='-60' width='380' height='80' rx='26' fill='#e84a5f'/><path d='M-110 -60 l40 -60 h140 l50 60z' fill='#e84a5f'/>"
       "<path d='M-90 -64 l28 -42 h60 v42z M10 -64 v-42 h60 l32 42z' fill='#bfe6ff'/><circle cx='-110' cy='22' r='38' fill='#222'/><circle cx='110' cy='22' r='38' fill='#222'/><circle cx='-110' cy='22' r='16' fill='#999'/><circle cx='110' cy='22' r='16' fill='#999'/></g>")
lines.append({"text": TEXTS[6], "scene": S(shake=["car"],
  html=svg(person("g7", 330, 930, 1.1, "shock") + sand(1060, "g") + f"<g transform='translate(750 560)'><g class='cr'>{car}</g></g>")
  + pill("STEP 3", 230, 70, "stp") + pill("don't pull ✋", 1150, 56, "np"),
  anims=[pop(".stp", 0), *wig(".g7-al", 0, 5, 35, .4, 40), *wig(".g7-ar", 0, 5, 35, .4, -40),
         {"sel": ".g7", "at": "w:yank", "dur": .3, "from": {"rotate": 0}, "to": {"rotate": -10}},
         hidden(".cr"), {"sel": ".cr", "at": "w:lifting", "dur": .6, "ease": "back", "from": {"opacity": 0, "y": -300, "scale": .6}, "to": {"opacity": 1, "y": 0, "scale": 1}},
         {"sel": ".cr", "at": "w:car", "dur": .4, "ease": "inOut", "to": {"y": -40}},
         hidden(".np"), pop(".np", "w:yank")],
  sfx=[{"at": "w:car", "name": "thud", "gain": .5}])})
# 8 slow wiggle to solid ground
lines.append({"text": TEXTS[7], "scene": S(
  html=svg("<rect x='-100' y='980' width='1280' height='1000' fill='#7c5426'/>" + sand(1000, "h") + "<rect x='760' y='900' width='400' height='1000' fill='#6a8f3c'/><ellipse cx='960' cy='900' rx='200' ry='30' fill='#86b04a'/>"
           + "<g class='sw'>" + person("g8", 300, 960, 1.2, "calm", rot=-60) + "</g>")
  + pill("slow ✓", 230, 70, "slw") + pill("SOLID GROUND", 1150, 54, "sol"),
  anims=[pop(".slw", 0), {"sel": ".sw", "at": 0, "dur": 3.6, "ease": "inOut", "from": {"x": 0}, "to": {"x": 360}},
         *wig(".g8-ll", 0, 4, 10, 1.1, 0), *wig(".g8-lr", 0, 4, 10, 1.1, 0), hidden(".sol"), pop(".sol", "w:ground")])})
# 9 twist
lines.append({"text": TEXTS[8], "scene": S(shake=["stuck"],
  html=svg(sand(1000, "i", ripple("i", 760, 1005)) + "<rect x='-100' y='1000' width='400' height='1000' fill='#6a8f3c'/><ellipse cx='100' cy='1000' rx='200' ry='28' fill='#86b04a'/>"
           + person("g9", 190, 820, 1.0, "cool") + "<g class='fb'>" + person("fb", 760, 740, 1.3, "smile", shirt="#3ecfb2", pants="#2b2f3a", hair="#3a2416") + "</g>"
           + sand(1000, "j").replace("<rect x='-100'", "<rect x='480'").replace("width='1280'", "width='700'")),
  anims=[*face_init("fb", "smile"), *face_to("fb", "shock", cue("w:he", -.1)), *face_to("fb", "scream", "w:stuck"),
         {"sel": ".fb", "at": cue("w:he", .1), "dur": 1.6, "ease": "out", "from": {"y": -60}, "to": {"y": 120}},
         *wig(".fb-al", "w:stuck", 3, 45, .24, 70), *wig(".fb-ar", "w:stuck", 3, 45, .24, -70), *ripples("i", "w:he", 4, .6)],
  sfx=[{"at": "w:stuck", "name": "glitch", "gain": .3}])})

reel = {"title": "What should you do if you fall into quicksand?", "slug": "quicksand-escape", "handle": "@deepdot.facts",
        "look": "space", "theme": {"accent": "#b6ff6b", "accent-ink": "#0d1a00", "serif": "#d8ffa8"},
        "sources": ["https://www.livescience.com/9373-quicksand-myth-debunked-float-free.html",
                    "https://www.nature.com/news/2005/050926/full/news050926-9.html",
                    "https://zmescience.com/other/science-abc/how-quicksand-works-escape",
                    "https://www.nationalgeographic.com/science/article/quicksand-science-why-it-traps-how-to-escape/"],
        "lines": lines}
(OUT / "reel.json").write_text(json.dumps(reel, indent=1, ensure_ascii=False))
print("ok", len(lines))
