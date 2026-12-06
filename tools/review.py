"""Turn a rendered reel into contact sheets + a scene list so Claude can watch it like a viewer.

  python3 tools/review.py reels/<slug>            # reads out.mp4
  python3 tools/review.py reels/<slug> --every 0.5

Writes reels/<slug>/review/sheet_01.jpg ... (12 frames each, labelled with time and the words being
spoken) and review/scenes.txt (scene, time range, spoken lines, scene type, effects).
Also reports silent gaps and loudness so pacing and audio problems are visible.
"""
import argparse, json, pathlib, re, subprocess, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = ROOT / "engine" / "fonts" / "Poppins-Bold.ttf"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel"); ap.add_argument("--every", type=float, default=0.75)
    a = ap.parse_args()
    reel = pathlib.Path(a.reel)
    video = reel / "out.mp4"
    data = json.loads((reel / "reel.json").read_text())
    tim = json.loads((reel / "timings.json").read_text())
    out = reel / "review"
    shutil.rmtree(out, ignore_errors=True); out.mkdir()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                               capture_output=True, text=True).stdout)

    # words spoken at each time, for labels
    words = []
    for line, tl in zip(data["lines"], tim["lines"]):
        ws = [re.sub(r"[*_]", "", w) for w in line["text"].split()]
        for w, t in zip(ws, tl["words"]):
            words.append((t["start"], w))

    def spoken(t):
        near = [w for s, w in words if t - 0.6 <= s <= t + 0.2]
        return re.sub(r"[^\w\s,.!?’-]", "", " ".join(near[-4:]).replace("'", "’"))

    times = [round(i * a.every, 2) for i in range(int(dur / a.every) + 1) if i * a.every < dur - 0.1]
    frames = []
    for i, t in enumerate(times):
        f = out / f"f{i:03d}.jpg"
        label = f"{t:5.2f}s  {spoken(t)}"
        vf = (f"scale=270:480,drawbox=y=ih-46:w=iw:h=46:color=black@0.75:t=fill,"
              f"drawtext=fontfile='{FONT}':text='{label}':fontcolor=white:fontsize=15:x=8:y=h-34")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(video), "-frames:v", "1", "-vf", vf, str(f)], check=True)
        if f.exists():
            frames.append(f)
    for k in range(0, len(frames), 12):
        group = frames[k:k + 12]
        lst = out / "l.txt"; lst.write_text("".join(f"file '{p.resolve()}'\n" for p in group))
        sheet = out / f"sheet_{k // 12 + 1:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", "tile=4x3:padding=4:color=white",
                        "-frames:v", "1", str(sheet)], check=True)
    for f in frames:
        f.unlink(missing_ok=True)
    (out / "l.txt").unlink(missing_ok=True)

    # scene list
    rows, si = [], 0
    for li, (line, tl) in enumerate(zip(data["lines"], tim["lines"])):
        if line.get("scene") or li == 0:
            si += 1
            sc = line.get("scene") or {}
            rows.append(f"\nScene {si} [{sc.get('type', 'blank')}] fx={[f.get('type') for f in sc.get('fx', [])]} starts {tl['start']:.2f}s")
        rows.append(f"   {tl['start']:5.2f}-{tl['end']:5.2f}s  line {li + 1}: {line['text']}")
    # audio: silences and loudness
    sil = subprocess.run(["ffmpeg", "-i", str(video), "-af", "silencedetect=noise=-38dB:d=0.6", "-f", "null", "-"], capture_output=True, text=True).stderr
    gaps = re.findall(r"silence_start: ([\d.]+)", sil)
    vol = subprocess.run(["ffmpeg", "-i", str(video), "-af", "volumedetect", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    mean = re.search(r"mean_volume: ([-\d.]+)", vol); peak = re.search(r"max_volume: ([-\d.]+)", vol)
    rows.append(f"\nDuration {dur:.1f}s. Dead-silent gaps (>0.6s): {', '.join(gaps) or 'none'}. "
                f"Loudness mean {mean.group(1) if mean else '?'} dB, peak {peak.group(1) if peak else '?'} dB.")
    (out / "scenes.txt").write_text("\n".join(rows).strip() + "\n")
    print(f"review/ ready: {len(times)} frames on {(len(frames) + 11) // 12} sheets, scenes.txt")


if __name__ == "__main__":
    main()
