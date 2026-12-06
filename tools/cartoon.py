"""Cartoon skit kit: drawing helpers for 'what should you do if...' skit reels.

Use from a builder script:  import sys; sys.path.insert(0, "tools"); from cartoon import *
See SKIT.md and examples/skit_blackhole.py.

person(p, x, y, s, face, shirt, pants, skin, hair, rot) -> SVG of a cartoon guy.
    Animate with selectors: .p (whole body), .p-al/.p-ar (arms, rotate at shoulder),
    .p-ll/.p-lr (legs), .p-hd (head), .p-f-<face> (faces: shock scream calm smile cool).
    Raise an arm: .p-ar rotate -150 (right) / .p-al rotate 150 (left). Arms behind head: +-165.
bh(p, cx, cy, r, disk) -> glowing black hole with accretion disk. swirl(p) animates it.
wig(sel, t0, length, amp, per, base) -> wiggle/flail/wave anims; t0 may be a word cue. cue('w:x', -0.5) shifts cues.
face_init(p, face) + face_to(p, face, at) -> switch expressions (always call face_init first).
pill(text, top) / pop(sel, at) / hidden(sel) -> on-screen labels.
"""

def svg(inner):
    return f"<svg width='1080' height='1920' style='position:absolute;inset:0;overflow:visible'>{inner}</svg>"


FB = "transform-box:fill-box;transform-origin:{}"


def faces(p, on):
    eyes = ("<circle cx='-24' cy='-148' r='{r}' fill='#fff'/><circle cx='24' cy='-148' r='{r}' fill='#fff'/>"
            "<circle cx='-24' cy='-146' r='{q}' fill='#1b1b22'/><circle cx='24' cy='-146' r='{q}' fill='#1b1b22'/>")
    F = {
        "shock": eyes.format(r=18, q=5) +
                 "<path d='M-42 -178 q16 -12 32 -2 M10 -180 q16 -10 32 2' stroke='#5a3a24' stroke-width='6' fill='none' stroke-linecap='round'/>"
                 "<ellipse cx='0' cy='-104' rx='14' ry='18' fill='#3a0a0a'/>",
        "scream": eyes.format(r=20, q=4) +
                  "<path d='M-44 -170 l30 8 M44 -170 l-30 8' stroke='#5a3a24' stroke-width='7' stroke-linecap='round'/>"
                  "<ellipse cx='0' cy='-100' rx='30' ry='34' fill='#3a0a0a'/><rect x='-20' y='-132' width='40' height='9' rx='4' fill='#fff'/>"
                  "<ellipse cx='0' cy='-80' rx='17' ry='10' fill='#e0505a'/>",
        "calm": "<path d='M-38 -146 q14 10 28 0 M10 -146 q14 10 28 0' stroke='#1b1b22' stroke-width='6' fill='none' stroke-linecap='round'/>"
                "<path d='M-20 -114 q20 16 40 0' stroke='#3a0a0a' stroke-width='6' fill='none' stroke-linecap='round'/>",
        "smile": eyes.format(r=16, q=8) +
                 "<path d='M-24 -116 q24 24 48 0' stroke='#3a0a0a' stroke-width='7' fill='none' stroke-linecap='round'/>",
        "cool": "<rect x='-52' y='-164' width='44' height='28' rx='12' fill='#111'/><rect x='8' y='-164' width='44' height='28' rx='12' fill='#111'/>"
                "<rect x='-10' y='-156' width='20' height='6' fill='#111'/><rect x='-44' y='-160' width='14' height='6' rx='3' fill='rgba(255,255,255,.35)'/>"
                "<path d='M-14 -112 q18 10 34 -4' stroke='#3a0a0a' stroke-width='6' fill='none' stroke-linecap='round'/>",
    }
    return "".join(f"<g class='{p}-f-{k}' opacity='{1 if k == on else 0}'>{v}</g>" for k, v in F.items())


def person(p, x, y, s, face="shock", shirt="#f4f4f4", pants="#3d5a8a", skin="#f1c7a1", hair=None, rot=0):
    hairp = (f"<path d='M-68 -146 q0 -76 68 -78 q68 2 68 78 q-24 -34 -68 -36 q-44 2 -68 36z' fill='{hair}'/>" if hair else "")
    body = (
        f"<g class='{p}-ll' style='{FB.format('50% 0%')}'><rect x='-36' y='45' width='30' height='125' rx='14' fill='{pants}'/><ellipse cx='-24' cy='172' rx='24' ry='13' fill='#22222a'/></g>"
        f"<g class='{p}-lr' style='{FB.format('50% 0%')}'><rect x='6' y='45' width='30' height='125' rx='14' fill='{pants}'/><ellipse cx='24' cy='172' rx='24' ry='13' fill='#22222a'/></g>"
        f"<rect x='-14' y='-82' width='28' height='26' fill='{skin}'/>"
        f"<rect x='-52' y='-62' width='104' height='124' rx='34' fill='{shirt}' stroke='rgba(0,0,0,.12)' stroke-width='3'/>"
        f"<g class='{p}-al' style='{FB.format('50% 6%')}'><rect x='-78' y='-56' width='28' height='112' rx='14' fill='{shirt}' stroke='rgba(0,0,0,.1)' stroke-width='3'/><circle cx='-64' cy='62' r='17' fill='{skin}'/></g>"
        f"<g class='{p}-ar' style='{FB.format('50% 6%')}'><rect x='50' y='-56' width='28' height='112' rx='14' fill='{shirt}' stroke='rgba(0,0,0,.1)' stroke-width='3'/><circle cx='64' cy='62' r='17' fill='{skin}'/></g>"
        f"<g class='{p}-hd' style='{FB.format('50% 95%')}'>"
        f"<circle cx='-64' cy='-138' r='13' fill='{skin}'/><circle cx='64' cy='-138' r='13' fill='{skin}'/>"
        f"<circle cx='0' cy='-140' r='66' fill='{skin}'/>{hairp}{faces(p, face)}</g>")
    return (f"<g transform='translate({x} {y}) scale({s}) rotate({rot})'>"
            f"<g class='{p}' style='{FB.format('50% 50%')}'>{body}</g></g>")


def bh(p, cx, cy, r, disk=2.1):
    rx, ry, w = disk * r, .42 * r, .22 * r
    return (f"<defs><radialGradient id='{p}gl'><stop offset='.35' stop-color='#ff8a2a' stop-opacity='.55'/><stop offset='1' stop-color='#ff8a2a' stop-opacity='0'/></radialGradient>"
            f"<linearGradient id='{p}dk' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#ff5a00' stop-opacity='.2'/><stop offset='.5' stop-color='#fff0c8'/><stop offset='1' stop-color='#ff5a00' stop-opacity='.2'/></linearGradient></defs>"
            f"<circle cx='{cx}' cy='{cy}' r='{r * 2.4:.0f}' fill='url(#{p}gl)'/>"
            f"<ellipse cx='{cx}' cy='{cy}' rx='{rx:.0f}' ry='{ry:.0f}' fill='none' stroke='url(#{p}dk)' stroke-width='{w:.0f}'/>"
            f"<circle cx='{cx}' cy='{cy}' r='{r * 1.16:.0f}' fill='none' stroke='#ffb24a' stroke-width='{r * .1:.0f}' opacity='.75' style='filter:blur({r * .03:.0f}px)'/>"
            f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='#000'/>"
            f"<circle cx='{cx}' cy='{cy}' r='{r * 1.03:.0f}' fill='none' stroke='#ffe7bf' stroke-width='5' style='filter:drop-shadow(0 0 10px #ffb24a)'/>"
            f"<path d='M {cx - rx:.0f} {cy} A {rx:.0f} {ry:.0f} 0 0 0 {cx + rx:.0f} {cy}' fill='none' stroke='url(#{p}dk)' stroke-width='{w:.0f}'/>"
            f"<path class='{p}-sw' d='M {cx - rx:.0f} {cy} A {rx:.0f} {ry:.0f} 0 0 0 {cx + rx:.0f} {cy}' fill='none' stroke='#fff6e0' stroke-width='{w * .25:.0f}' stroke-dasharray='40 70' opacity='.55'/>")


def swirl(p, d=10):
    return {"sel": f".{p}-sw", "at": 0, "dur": d, "ease": "linear", "from": {"@stroke-dashoffset": 0}, "to": {"@stroke-dashoffset": -110 * d}}


def cue(c, off=0.0):
    """shift a cue: cue('w:freeze', -1.5) -> 'w:freeze-1.500'; numbers stay numbers"""
    if isinstance(c, (int, float)):
        return round(c + off, 3)
    import re
    m = re.match(r"^(w:[^#+\-]+(?:#\d+)?)([+-][\d.]+)?$", c)
    if not m:
        raise ValueError(c)
    o = float(m.group(2) or 0) + off
    return f"{m.group(1)}{o:+.3f}"


def wig(sel, t0, length, amp=25, per=.32, base=0, prop="rotate"):
    """wiggle for `length` seconds starting at t0 (seconds or a word cue like 'w:panic')"""
    out, t, k = [], 0.0, 0
    while t < length:
        out.append({"sel": sel, "at": cue(t0, t), "dur": per / 2, "ease": "inOut",
                    "to": {prop: base + (amp if k % 2 == 0 else -amp)}})
        t += per / 2; k += 1
    return out


def face_to(p, f, at, all_faces=("shock", "scream", "calm", "smile", "cool")):
    return [{"sel": f".{p}-f-{k}", "at": at, "dur": .06, "to": {"opacity": 1 if k == f else 0}} for k in all_faces]


def face_init(p, f, all_faces=("shock", "scream", "calm", "smile", "cool")):
    return [{"sel": f".{p}-f-{k}", "at": 0, "dur": .01, "from": {"opacity": 1 if k == f else 0}} for k in all_faces]


def pill(text, top, size=56, cls="pl", bg=None, color=None):
    st = f"font-size:{size}px;padding:8px 30px" + (f";background:{bg}" if bg else "") + (f";color:{color}" if color else "")
    return f"<div class='{cls}' style='position:absolute;left:0;right:0;top:{top}px;text-align:center'><span class='pill' style='{st}'>{text}</span></div>"


def pop(sel, at, dur=.4):
    return {"sel": sel, "at": at, "dur": dur, "ease": "back", "from": {"opacity": 0, "scale": .4}, "to": {"opacity": 1, "scale": 1}}


def hidden(sel):
    return {"sel": sel, "at": 0, "dur": .01, "from": {"opacity": 0}}


HL = "<span style='background:var(--accent);color:var(--accent-ink);padding:0 .14em;border-radius:10px;text-shadow:none'>{}</span>"
