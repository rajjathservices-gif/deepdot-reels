# Reel Kit

Animated, faceless 9:16 reels made with Claude Code. You give a topic, Claude writes and animates it, you record the voice, and it renders an MP4.

## Setup (once)
```bash
pip install playwright numpy
playwright install chromium
# ffmpeg must be installed: brew install ffmpeg  /  winget install ffmpeg  /  apt install ffmpeg
pip install faster-whisper     # optional, gives exact word-by-word sync
```

## Make a reel
Open this folder in Claude Code and say:

> Make a reel about how the Panama Canal lifts ships over a mountain

Claude then:
1. Researches the topic.
2. Writes `reels/<slug>/reel.json` and prints the script.
3. Checks the frames.

Record the script (or generate it in ElevenLabs) and save it as `reels/<slug>/voice.mp3`. Then say **"voice is in, render it"**.

Manual commands:
```bash
python tools/script.py  reels/<slug>            # script to record
python tools/align.py   reels/<slug>            # sync to voice.mp3
python tools/render.py  reels/<slug> --preview  # open reels/<slug>/preview.html to scrub
python tools/render.py  reels/<slug> --draft    # quick low-res check
python tools/render.py  reels/<slug>            # final out.mp4
```

Optional extras:
- Add `music.mp3` to a reel's folder; it plays quietly under the voice.
- Add files to `sounds/*.wav` to replace the built-in sound effects.
- Add Blender renders or clips to `assets/` and use them in `media` scenes.

The example is `reels/kola-borehole`. It's ready to render once you add the voice.

## Fully automatic mode
See **SETUP.md**: GitHub Actions runs Claude Code every morning to research, write, voice (free Edge neural
voice via `tools/tts.py`) and render a reel, then publishes it as a GitHub Release. The kola-borehole example
keeps its script and drawings; its photos and voice were left out of this public package.
