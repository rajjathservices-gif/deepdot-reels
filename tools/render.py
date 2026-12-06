"""Render a reel to MP4.

  python tools/render.py reels/<slug>            # full 1080x1920, 30fps
  python tools/render.py reels/<slug> --draft    # half resolution, 15fps, fast check
  python tools/render.py reels/<slug> --preview  # only write preview.html (open it in a browser)
  python tools/render.py reels/<slug> --stills 0,3.5,10   # PNG frames at given seconds

Reads reel.json (+ timings.json from align.py, + voice.* , music.*, sounds/*.wav if present).
Writes out.mp4 (or draft.mp4), preview.html and sfx.wav in the reel folder.
"""
import argparse, json, pathlib, subprocess, sys, wave, shutil
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine"
SR = 48000
AUDIO_EXT = (".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac")


def find(folder, stem):
    for ext in AUDIO_EXT:
        p = folder / f"{stem}{ext}"
        if p.exists():
            return p
    return None


def load_data(reel):
    data = json.loads((reel / "reel.json").read_text())
    tp = reel / "timings.json"
    if tp.exists():
        data["timings"] = json.loads(tp.read_text())
    return data


def write_preview(reel, data, voice):
    html = (ENGINE / "player.html").read_text()
    rel = "../../engine/"
    html = html.replace('href="style.css"', f'href="{rel}style.css"').replace('src="runtime.js"', f'src="{rel}runtime.js"').replace('src="scenes.js"', f'src="{rel}scenes.js"')
    d = dict(data, base="")
    if voice:
        d["voiceUrl"] = voice.name
    html = html.replace("<script src=", f"<script>window.REEL_DATA={json.dumps(d)};</script>\n<script src=", 1)
    (reel / "preview.html").write_text(html)


def read_wav(p):
    with wave.open(str(p)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32767
        if w.getnchannels() > 1:
            x = x.reshape(-1, w.getnchannels()).mean(1)
        if w.getframerate() != SR:
            n = int(len(x) * SR / w.getframerate())
            x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    return x


def build_sfx(reel, cues, duration):
    lib = {}
    for folder in (ENGINE / "sfx", reel / "sounds"):
        if folder.exists():
            for p in folder.glob("*.wav"):
                lib[p.stem] = read_wav(p)
    out = np.zeros(int((duration + 2) * SR), np.float32)

    def put(name, t, g):
        s = lib.get(name)
        if s is None:
            return
        i = int(t * SR)
        if 0 <= i < len(out):
            seg = s[: len(out) - i]
            out[i : i + len(seg)] += seg * g

    for c in cues:
        if c["name"] == "tick":  # count-up: ticks that slow down
            n = max(4, int(c.get("dur", 1) * 14))
            for k in range(n):
                put("tick", c["t"] + c.get("dur", 1) * (1 - (1 - k / n) ** 2), c["gain"] * (0.6 + 0.4 * k / n))
        else:
            put(c["name"], c["t"], c["gain"])
    out = np.clip(out * 0.5, -1, 1)
    p = reel / "sfx.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--stills", default="")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--no-sfx", action="store_true")
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--end", type=float, default=None)
    a = ap.parse_args()

    reel = pathlib.Path(a.reel).resolve()
    data = load_data(reel)
    voice, music = find(reel, "voice"), find(reel, "music")
    write_preview(reel, data, voice)
    if a.preview:
        print("wrote", reel / "preview.html"); return
    if not (ENGINE / "sfx" / "whoosh.wav").exists():
        subprocess.run([sys.executable, str(ROOT / "tools" / "make_sfx.py")], check=True)

    from playwright.sync_api import sync_playwright
    scale = 0.5 if a.draft else 1
    fps = 15 if a.draft else a.fps
    d = dict(data, base=reel.as_uri() + "/")

    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--allow-file-access-from-files"])
        except Exception:
            browser = pw.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=scale)
        page.on("console", lambda m: m.type in ("warning", "error") and print("[page]", m.text))
        page.on("pageerror", lambda e: print("[page error]", e))
        page.goto((ENGINE / "player.html").as_uri())
        page.evaluate("document.fonts.ready")
        info = page.evaluate("d => loadReel(d)", d)
        page.evaluate("() => Promise.all([...document.querySelectorAll('video')].map(v => v.readyState >= 1 ? 0 : new Promise(r => { v.onloadedmetadata = r; setTimeout(r, 4000); })))")
        page.evaluate("() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 4000); })))")
        page.evaluate("() => Promise.all([...document.images].map(i => i.decode ? i.decode().catch(() => 0) : 0))")
        page.wait_for_timeout(300)
        dur = info["duration"]
        print(f"{info['scenes']} scenes, {dur:.1f}s" + ("  (ESTIMATED timing - run align.py once voice is in)" if info["estimated"] else ""))

        if a.stills:
            sd = reel / "stills"; sd.mkdir(exist_ok=True)
            for s in a.stills.split(","):
                page.evaluate(f"seek({float(s)})"); page.wait_for_timeout(50)
                page.screenshot(path=str(sd / f"t{float(s):06.2f}.png"))
            print("stills in", sd); browser.close(); return

        cues = page.evaluate("getCues()")
        t0, t1 = a.start, min(a.end or dur, dur)
        sfx = None if a.no_sfx else build_sfx(reel, cues, dur)
        out = reel / ("draft.mp4" if a.draft else "out.mp4")

        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-"]
        mix, n = [], 1
        if voice:
            cmd += ["-ss", str(t0), "-i", str(voice)]; mix.append(f"[{n}:a]volume=1.0[a{n}]"); n += 1
        if sfx:
            cmd += ["-ss", str(t0), "-i", str(sfx)]; mix.append(f"[{n}:a]volume={0.8 if voice else 1.0}[a{n}]"); n += 1
        if music:
            cmd += ["-ss", str(t0), "-stream_loop", "-1", "-i", str(music)]; mix.append(f"[{n}:a]volume={0.12 if voice else 0.5},afade=t=out:st={max(0, t1 - t0 - 1.5)}:d=1.5[a{n}]"); n += 1
        if n > 1:
            labels = "".join(f"[a{i}]" for i in range(1, n))
            cmd += ["-filter_complex", ";".join(mix) + f";{labels}amix=inputs={n - 1}:normalize=0:duration=first[aout]", "-map", "0:v", "-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", str(t1 - t0), str(out)]
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)

        frames = int((t1 - t0) * fps)
        for i in range(frames):
            page.evaluate(f"seek({t0 + i / fps})")
            ff.stdin.write(page.screenshot(type="jpeg", quality=92))
            if i % (fps * 5) == 0:
                print(f"  {i / fps:5.1f}s / {t1 - t0:.1f}s", flush=True)
        ff.stdin.close(); ff.wait(); browser.close()
    print("done:", out)


if __name__ == "__main__":
    main()
