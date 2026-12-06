"""Time every scripted word against the recorded voice.

  python tools/align.py reels/<slug>              # uses voice.mp3/.wav/.m4a in that folder
  python tools/align.py reels/<slug> --estimate   # no voice yet: estimated timing for previews

Best: if `faster-whisper` (or `openai-whisper`) is installed, real word timestamps are used and
matched to the script. Otherwise it falls back to pause detection (ffmpeg silencedetect):
line breaks snap to the pauses in your read, and words are spread by length inside each line.
Tip for the fallback: leave a short beat between script lines when recording.
Writes timings.json next to reel.json.
"""
import argparse, json, pathlib, re, subprocess, difflib, sys

AUDIO_EXT = (".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac")


def words_of(text):
    return [w.strip("*_") for w in text.split() if w.strip("*_")]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def duration(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return float(out.stdout.strip())


def speech_segments(p, noise="-35dB", d=0.16):
    r = subprocess.run(["ffmpeg", "-i", str(p), "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"], capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    total = duration(p)
    sil = list(zip(starts, ends + [total] * (len(starts) - len(ends))))
    segs, cur = [], 0.0
    for s, e in sil:
        if s - cur > 0.05:
            segs.append([cur, s])
        cur = e
    if total - cur > 0.05:
        segs.append([cur, total])
    return segs, total


def weight(w):
    # rough spoken length: numbers are said as words ("12,262" -> "twelve thousand two hundred...")
    letters = len(re.sub(r"[^A-Za-z]", "", w))
    digits = len(re.sub(r"[^0-9]", "", w))
    return 2.0 + letters + 5 * digits + (14 if "°" in w else 0) + (7 if "%" in w else 0)


def by_pauses(lines, voice):
    segs, total = speech_segments(voice)
    if not segs:
        sys.exit("No speech found in the voice file.")
    # "speech clock": maps cumulative speaking time <-> real time, skipping pauses
    clock, acc = [], 0.0
    for s, e in segs:
        clock.append((acc, s, e)); acc += e - s
    speech = acc

    def real(c):
        for a, s, e in clock:
            if c <= a + (e - s) + 1e-9:
                return s + (c - a)
        return segs[-1][1]

    W = [[weight(w) for w in words_of(l)] for l in lines]
    tot = sum(map(sum, W))
    # target boundary for each line end, then snap to the nearest unused pause
    gaps = [(segs[i][1], segs[i + 1][0]) for i in range(len(segs) - 1)]
    gap_clock = []
    for i, (gs, ge) in enumerate(gaps):
        gap_clock.append(sum(e - s for s, e in segs[: i + 1]))
    bounds, cum, last_gap = [], 0.0, -1
    for li in range(len(lines) - 1):
        cum += sum(W[li]); target = cum / tot * speech
        best, bd = None, 1e9
        for gi in range(last_gap + 1, len(gaps)):
            dd = abs(gap_clock[gi] - target)
            if dd < bd:
                best, bd = gi, dd
        if best is not None and bd < 0.22 * speech / max(1, len(lines)) + 0.6:
            bounds.append((gaps[best][0], gaps[best][1])); last_gap = best
        else:
            t = real(target); bounds.append((t, t))
    out = []
    starts = [segs[0][0]] + [b[1] for b in bounds]
    ends = [b[0] for b in bounds] + [segs[-1][1]]
    for li, l in enumerate(lines):
        s, e = starts[li], max(ends[li], starts[li] + 0.2)
        # speaking time inside [s,e]
        inner = [(max(a, s), min(b, e)) for a, b in segs if b > s and a < e] or [(s, e)]
        span = sum(b - a for a, b in inner)
        ws, c, w = [], 0.0, W[li]
        for k, wt in enumerate(w):
            c0, c1 = c, c + wt / sum(w) * span; c = c1

            def loc(x):
                for a, b in inner:
                    if x <= b - a + 1e-9:
                        return a + x
                    x -= b - a
                return inner[-1][1]
            ws.append({"start": round(loc(c0), 3), "end": round(loc(c1), 3)})
        out.append({"start": ws[0]["start"], "end": ws[-1]["end"], "words": ws})
    return {"duration": round(total, 3), "lines": out, "method": "pauses"}


def match_words(lines, words, total, method):
    """Map spoken words [(text, start, end), ...] onto the script's words, line by line."""
    script = [(li, w) for li, l in enumerate(lines) for w in words_of(l)]
    a = [norm(w) for _, w in script]; b = [norm(w[0]) for w in words]
    times = [None] * len(script)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (words[blk.b + k][1], words[blk.b + k][2])
    # fill gaps (numbers like "12,262" vs "twelve thousand...") by interpolation
    known = [i for i, t in enumerate(times) if t]
    if not known:
        raise RuntimeError("spoken words did not match the script")
    for i in range(len(times)):
        if times[i] is None:
            p = max([k for k in known if k < i], default=None); n = min([k for k in known if k > i], default=None)
            s = times[p][1] if p is not None else 0.0
            e = times[n][0] if n is not None else s + 0.4
            lo = p if p is not None else -1; hi = n if n is not None else len(times)
            f0 = (i - lo) / (hi - lo); f1 = (i - lo + 1) / (hi - lo)
            times[i] = (s + (e - s) * f0 - 0.0, s + (e - s) * min(1, f1))
    out = [{"words": []} for _ in lines]
    for (li, _), (s, e) in zip(script, times):
        out[li]["words"].append({"start": round(s, 3), "end": round(e, 3)})
    for o in out:
        o["start"], o["end"] = o["words"][0]["start"], o["words"][-1]["end"]
    return {"duration": round(total, 3), "lines": out, "method": method}


def by_whisper(lines, voice):
    words = []
    try:
        from faster_whisper import WhisperModel
        m = WhisperModel("base.en", compute_type="int8")
        segs, _ = m.transcribe(str(voice), word_timestamps=True)
        for s in segs:
            for w in s.words:
                words.append((w.word.strip(), w.start, w.end))
    except ImportError:
        import whisper
        r = whisper.load_model("base.en").transcribe(str(voice), word_timestamps=True)
        for s in r["segments"]:
            for w in s.get("words", []):
                words.append((w["word"].strip(), w["start"], w["end"]))
    return match_words(lines, words, duration(voice), "whisper")



def estimate(lines):
    t, out = 0.4, []
    for l in lines:
        ws = []
        for w in words_of(l):
            d = 0.12 + 0.055 * len(w); ws.append({"start": round(t, 3), "end": round(t + d, 3)}); t += d + 0.03
            if re.search(r"[,;:]$", w):
                t += 0.12
        out.append({"start": ws[0]["start"], "end": ws[-1]["end"], "words": ws}); t += 0.3
    return {"duration": round(t + 0.3, 3), "lines": out, "method": "estimate", "estimated": True}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel"); ap.add_argument("--estimate", action="store_true"); ap.add_argument("--pauses", action="store_true", help="skip whisper even if installed")
    a = ap.parse_args()
    reel = pathlib.Path(a.reel)
    lines = [l["text"] for l in json.loads((reel / "reel.json").read_text())["lines"]]
    voice = next((reel / f"voice{e}" for e in AUDIO_EXT if (reel / f"voice{e}").exists()), None)
    if a.estimate or not voice:
        if not a.estimate:
            print("No voice.* found - writing estimated timing.")
        t = estimate(lines)
    else:
        t = None
        if not a.pauses:
            try:
                t = by_whisper(lines, voice)
            except Exception as e:
                print(f"(whisper unavailable: {type(e).__name__}) -> using pause detection")
        if t is None:
            t = by_pauses(lines, voice)
    (reel / "timings.json").write_text(json.dumps(t, indent=1))
    print(f"timings.json written ({t['method']}), {len(lines)} lines, {t['duration']:.1f}s")
    for l, tl in zip(lines, t["lines"]):
        print(f"  {tl['start']:6.2f}-{tl['end']:6.2f}  {l[:60]}")


if __name__ == "__main__":
    main()
