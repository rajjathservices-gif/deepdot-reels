"""Download real stock footage or photos (free to use) from Pexels into a reel's assets folder.

  python3 tools/fetch_media.py reels/<slug> "storm clouds lightning" --name storm
  python3 tools/fetch_media.py reels/<slug> "venus planet" --kind photo --name venus
  python3 tools/fetch_media.py reels/<slug> "lava flow" --name lava --pick 2 --seconds 5

Needs the PEXELS_API_KEY environment variable (free key from https://www.pexels.com/api/).
Videos are cut to --seconds, cropped to 9:16 and converted to WebM so the renderer can play them.
Each download also saves <name>.jpg (a preview frame): Read it to check the shot shows what you want;
if not, run again with --pick 2, 3... or a different query.
Credits are added to reels/<slug>/credits.json. Footage scene: {"type":"footage","src":"assets/<name>.webm"}.
"""
import argparse, json, os, pathlib, subprocess, sys, urllib.parse, urllib.request

UA = {"User-Agent": "deepdot-reels/1.0"}


def get(url, key):
    req = urllib.request.Request(url, headers={**UA, "Authorization": key})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def download(url, dst):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=180) as r, open(dst, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel"); ap.add_argument("query")
    ap.add_argument("--kind", choices=["video", "photo"], default="video")
    ap.add_argument("--name", required=True)
    ap.add_argument("--pick", type=int, default=1, help="1 = best match, 2 = second ...")
    ap.add_argument("--seconds", type=float, default=6)
    ap.add_argument("--start", type=float, default=0, help="start this many seconds into the clip")
    a = ap.parse_args()
    key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not key:
        sys.exit("No PEXELS_API_KEY set: real footage unavailable this run. Use drawn SVG illustrations instead.")
    assets = pathlib.Path(a.reel) / "assets"; assets.mkdir(parents=True, exist_ok=True)
    q = urllib.parse.quote(a.query)
    if a.kind == "video":
        res = get(f"https://api.pexels.com/videos/search?query={q}&orientation=portrait&size=medium&per_page=15", key)
        items = res.get("videos", [])
        if not items:
            res = get(f"https://api.pexels.com/videos/search?query={q}&per_page=15", key); items = res.get("videos", [])
        if len(items) < a.pick:
            sys.exit(f"Only {len(items)} results for '{a.query}'. Try another query or --kind photo.")
        v = items[a.pick - 1]
        files = [f for f in v["video_files"] if f.get("file_type") == "video/mp4" and f.get("width") and f.get("height")]
        # prefer portrait around 1080 wide, then the largest under 2160
        files.sort(key=lambda f: (f["height"] < f["width"], abs(min(f["width"], f["height"]) - 1080)))
        src = files[0]
        raw = assets / f"{a.name}_src.mp4"; out = assets / f"{a.name}.webm"
        download(src["link"], raw)
        vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.start), "-t", str(a.seconds), "-i", str(raw), "-vf", vf, "-an",
                        "-c:v", "libvpx-vp9", "-b:v", "3M", "-deadline", "realtime", "-cpu-used", "8", "-row-mt", "1", str(out)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(min(1.0, a.seconds / 2)), "-i", str(out), "-frames:v", "1", "-vf", "scale=360:-1",
                        str(assets / f"{a.name}.jpg")], check=True)
        raw.unlink()
        credit = {"file": f"assets/{a.name}.webm", "author": v["user"]["name"], "url": v["url"], "source": "Pexels"}
        print(f"saved {out} ({a.seconds:.0f}s, from {src['width']}x{src['height']}, {v.get('duration')}s clip by {v['user']['name']})")
    else:
        res = get(f"https://api.pexels.com/v1/search?query={q}&orientation=portrait&per_page=15", key)
        items = res.get("photos", [])
        if len(items) < a.pick:
            sys.exit(f"Only {len(items)} results for '{a.query}'. Try another query.")
        p = items[a.pick - 1]
        out = assets / f"{a.name}.jpg"
        download(p["src"].get("large2x") or p["src"]["original"], out)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                        "-q:v", "3", str(out)], check=False)
        credit = {"file": f"assets/{a.name}.jpg", "author": p["photographer"], "url": p["url"], "source": "Pexels"}
        print(f"saved {out} (photo by {p['photographer']}). Preview: Read {out}")
    cf = pathlib.Path(a.reel) / "credits.json"
    credits = json.loads(cf.read_text()) if cf.exists() else []
    credits = [c for c in credits if c["file"] != credit["file"]] + [credit]
    cf.write_text(json.dumps(credits, indent=1))


if __name__ == "__main__":
    main()
