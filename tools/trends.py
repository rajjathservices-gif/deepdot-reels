"""Collect today's free trend signals so the topic rides what people are talking about right now.

  python3 tools/trends.py            # writes reels/_trends.txt and prints it

Sources (no keys needed): Reddit r/todayilearned + r/space + r/interestingasfuck top posts,
Wikipedia most-read articles yesterday, Google Trends daily searches (India + US),
plus trends/instagram.md (Instagram/TikTok outliers saved by the weekly vidIQ scan).
Any source that fails is skipped. Read the output, then pick a fact topic that connects to a live trend.
"""
import datetime, json, pathlib, re, urllib.request, xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = {"User-Agent": "deepdot-reels/1.0 (daily facts reel research)"}


def fetch(url, timeout=20):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()


def reddit(sub, t="day", n=12):
    data = json.loads(fetch(f"https://www.reddit.com/r/{sub}/top.json?t={t}&limit={n}"))
    return [f"{p['data']['score']:>6} ▲  {p['data']['title'][:180]}" for p in data["data"]["children"]]


def wikipedia(n=25):
    day = datetime.date.today() - datetime.timedelta(days=1)
    url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{day:%Y/%m/%d}"
    arts = json.loads(fetch(url))["items"][0]["articles"]
    skip = re.compile(r"^(Main_Page|Special:|Wikipedia:|Portal:|File:|Help:|Talk:)|_\(disambiguation\)$")
    out = [f"{a['views']:>8} views  {a['article'].replace('_', ' ')}" for a in arts if not skip.search(a["article"])]
    return out[:n]


def google_trends(geo):
    root = ET.fromstring(fetch(f"https://trends.google.com/trending/rss?geo={geo}"))
    ns = {"ht": "https://trends.google.com/trending/rss"}
    out = []
    for it in root.iter("item"):
        title = it.findtext("title")
        traffic = it.findtext("ht:approx_traffic", default="", namespaces=ns)
        out.append(f"{traffic:>8}  {title}")
    return out[:20]


def main():
    parts = [f"TREND SIGNALS for {datetime.date.today():%Y-%m-%d}\n"]
    jobs = [
        ("Reddit r/todayilearned (top today)", lambda: reddit("todayilearned", "day")),
        ("Reddit r/todayilearned (top this week)", lambda: reddit("todayilearned", "week", 10)),
        ("Reddit r/space (top today)", lambda: reddit("space", "day", 8)),
        ("Reddit r/interestingasfuck (top today)", lambda: reddit("interestingasfuck", "day", 8)),
        ("Wikipedia most-read yesterday", wikipedia),
        ("Google Trends India (today)", lambda: google_trends("IN")),
        ("Google Trends US (today)", lambda: google_trends("US")),
    ]
    for name, fn in jobs:
        try:
            rows = fn()
            parts.append(f"## {name}\n" + "\n".join(rows) + "\n")
        except Exception as e:  # a blocked or changed source is skipped, never fatal
            parts.append(f"## {name}\n(unavailable today: {type(e).__name__})\n")
    ig = ROOT / "trends" / "instagram.md"
    if ig.exists():
        parts.append("## Instagram / TikTok outliers (weekly vidIQ scan)\n" + ig.read_text())
    text = "\n".join(parts)
    (ROOT / "reels" / "_trends.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
