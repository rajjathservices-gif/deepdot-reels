"""AI voiceover with exact word timing, voiced line by line so pauses can be placed for drama.

  python tools/tts.py reels/<slug>
  python tools/tts.py reels/<slug> --voice en-US-AndrewNeural --rate +8%

Voices:
  - ElevenLabs (most human): used automatically when the ELEVENLABS_API_KEY environment variable is set.
    Optional ELEVENLABS_VOICE_ID (default: Adam, pNInz6obpgDQGcFmaJgB) and ELEVENLABS_MODEL.
  - Otherwise Microsoft Edge neural voices (free, no account). reel.json "voice"/"rate" override the default.

Per line in reel.json:
  "pause": 0.7   seconds of silence BEFORE this line (use before the twist / payoff)
  "say":  "..."  text to speak instead of the caption text (tricky pronunciations)
Writes voice.mp3 + timings.json into the reel folder.
"""
import argparse, asyncio, base64, json, os, pathlib, re, subprocess, sys, tempfile, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from align import match_words, words_of  # noqa: E402

SR = 44100


def clean(text):
    return re.sub(r"[*_]", "", text).strip()


def to_wav(src, dst):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ar", str(SR), "-ac", "1", str(dst)], check=True)


def dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return float(out.stdout.strip())


async def edge_line(text, voice, rate, mp3):
    import edge_tts
    try:
        comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    except TypeError:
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


def eleven_line(text, mp3, key):
    voice = os.environ.get("ELEVENLABS_VOICE_ID") or "pNInz6obpgDQGcFmaJgB"
    model = os.environ.get("ELEVENLABS_MODEL") or "eleven_multilingual_v2"
    body = json.dumps({"text": text, "model_id": model,
                       "voice_settings": {"stability": 0.38, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        res = json.loads(r.read())
    pathlib.Path(mp3).write_bytes(base64.b64decode(res["audio_base64"]))
    al = res.get("alignment") or res.get("normalized_alignment")
    words, cur, s0, e0 = [], "", None, None
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur: words.append((cur, s0, e0)); cur = ""
            continue
        if not cur: s0 = s
        cur += ch; e0 = e
    if cur: words.append((cur, s0, e0))
    return words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel"); ap.add_argument("--voice"); ap.add_argument("--rate")
    a = ap.parse_args()
    reel = pathlib.Path(a.reel)
    data = json.loads((reel / "reel.json").read_text())
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    voice = a.voice or data.get("voice") or "en-US-AndrewNeural"
    rate = a.rate or data.get("rate") or "+8%"
    lines = data["lines"]
    captions = [l["text"] for l in lines]
    spoken = [clean(l.get("say") or l["text"]) for l in lines]
    spoken = [s if re.search(r"[.!?,…]$", s) else s + "." for s in spoken]

    tmp = pathlib.Path(tempfile.mkdtemp())

    def synth(use_key):
        """Voice every line with ONE engine. Raises if ElevenLabs fails, so the whole reel can be redone."""
        pieces, all_words, cursor = [], [], 0.0
        for i, (line, text) in enumerate(zip(lines, spoken)):
            gap = float(line.get("pause", 0.12 if i else 0.15))
            if gap > 0:
                sil = tmp / f"sil{i}.wav"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{gap:.3f}", str(sil)], check=True)
                pieces.append(sil); cursor += gap
            mp3 = tmp / f"l{i}.mp3"
            ws = eleven_line(text, mp3, use_key) if use_key else asyncio.run(edge_line(text, voice, rate, mp3))
            wav = tmp / f"l{i}.wav"; to_wav(mp3, wav)
            d = dur(wav)
            all_words += [(w, s + cursor, e + cursor) for w, s, e in ws]
            pieces.append(wav); cursor += d
        return pieces, all_words

    engine = "elevenlabs" if key else "edge-tts"
    try:
        pieces, all_words = synth(key)
    except Exception as e:
        if not key:
            raise
        # ElevenLabs failed (e.g. out of characters): redo the WHOLE reel with the free voice, so voices never mix
        print(f"ElevenLabs failed ({e}); voicing the whole reel with the free voice instead")
        engine = "edge-tts"
        pieces, all_words = synth("")
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in pieces))
    out = reel / "voice.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "libmp3lame", "-b:a", "192k", str(out)], check=True)
    total = dur(out)

    timing = match_words(spoken, all_words, total, engine)
    for li, (cap, spk) in enumerate(zip(captions, spoken)):
        if len(words_of(cap)) != len(words_of(spk)):  # "say" differs from captions: spread caption words over the line
            tl = timing["lines"][li]; n = len(words_of(cap)); s, e = tl["start"], tl["end"]
            tl["words"] = [{"start": round(s + (e - s) * k / n, 3), "end": round(s + (e - s) * (k + 1) / n, 3)} for k in range(n)]
    (reel / "timings.json").write_text(json.dumps(timing, indent=1))
    print(f"voice.mp3 + timings.json written ({engine}, {total:.1f}s, {len(all_words)} words)")


if __name__ == "__main__":
    main()
