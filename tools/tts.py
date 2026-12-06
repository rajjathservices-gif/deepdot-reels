"""Free AI voiceover with exact word timing (Microsoft Edge neural voices, no account needed).

  python tools/tts.py reels/<slug>                       # default voice
  python tools/tts.py reels/<slug> --voice en-US-AndrewNeural --rate +6%

Writes voice.mp3 and timings.json into the reel folder, so render.py can run straight after.
reel.json may set "voice" and "rate" too. If a line has a "say" field, that text is spoken
instead of the caption text (use it for tricky pronunciations).
Good narrator voices: en-US-AndrewNeural, en-US-ChristopherNeural, en-US-GuyNeural, en-GB-RyanNeural
"""
import argparse, asyncio, json, pathlib, re, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from align import match_words, words_of  # noqa: E402


def clean(text):
    return re.sub(r"[*_]", "", text).strip()


async def synth(text, voice, rate, mp3):
    import edge_tts
    try:
        comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    except TypeError:  # edge-tts < 7 always sends word boundaries
        comm = edge_tts.Communicate(text, voice, rate=rate)
    words = []
    with open(mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = chunk["offset"] / 1e7
                words.append((chunk["text"], s, s + chunk["duration"] / 1e7))
    return words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel")
    ap.add_argument("--voice")
    ap.add_argument("--rate")
    a = ap.parse_args()
    reel = pathlib.Path(a.reel)
    data = json.loads((reel / "reel.json").read_text())
    voice = a.voice or data.get("voice") or "en-US-AndrewNeural"
    rate = a.rate or data.get("rate") or "+6%"
    lines = [l["text"] for l in data["lines"]]
    spoken = [clean(l.get("say") or l["text"]) for l in data["lines"]]
    # each line ends with punctuation so the voice pauses between lines
    text = " ".join(s if re.search(r"[.!?,]$", s) else s + "." for s in spoken)
    mp3 = reel / "voice.mp3"
    words = asyncio.run(synth(text, voice, rate, mp3))
    if not words:
        sys.exit("No word timings came back from the voice service.")
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                                 capture_output=True, text=True).stdout.strip())
    # match against what was actually spoken, then hand the timings to the caption words
    timing = match_words(spoken, words, total, "edge-tts")
    for li, (cap, spk) in enumerate(zip(lines, spoken)):
        if len(words_of(cap)) != len(words_of(spk)):  # "say" differs from captions: spread caption words over the line
            tl = timing["lines"][li]; n = len(words_of(cap)); s, e = tl["start"], tl["end"]
            tl["words"] = [{"start": round(s + (e - s) * k / n, 3), "end": round(s + (e - s) * (k + 1) / n, 3)} for k in range(n)]
    (reel / "timings.json").write_text(json.dumps(timing, indent=1))
    print(f"voice.mp3 + timings.json written ({voice}, {total:.1f}s, {len(words)} words)")


if __name__ == "__main__":
    main()
