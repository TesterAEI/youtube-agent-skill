#!/usr/bin/env python3
"""swipe.py - rank collected videos by how far each beat its OWN channel, then name the formula.

    python3 swipe.py collected.json
    python3 swipe.py collected.json --min 2.0 --json

Input is a list you collected - one object per video:

    [{"channel":"Some Channel","title":"...","views":412000,"url":"...","duration":613}, ...]

or yt-dlp's own output, as is - one file per channel or several concatenated, flat or full:

    yt-dlp --flat-playlist -J "https://www.youtube.com/@SomeChannel/shorts" > ch1.json
    python3 swipe.py ch1.json ch2.json ch3.json

    --shorts / --long   keep only videos up to / over 60 seconds, so Shorts and long videos are
                        never compared against each other's median

Raw view counts rank channel size, not ideas. A 400k video on a 2M-subscriber channel is a normal
Tuesday; a 400k video on a channel whose median is 30k is the thing worth studying. So every video
is scored as a MULTIPLE OF ITS OWN CHANNEL'S MEDIAN, which needs at least four videos per channel
to mean anything - the tool says so rather than quietly ranking on noise.

The formula comes from skills/yt-script/hooks.json, matched against the TITLE. It is a judgement
about the words on screen, not a claim about why the video worked.
"""
import json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "..", "yt-script", "hooks.json"), encoding="utf-8") as _fh: FORMULAS = json.load(_fh)["hooks"]

sys.path.insert(0, os.path.join(HERE, "..", "yt-script"))
from hookscore import classify as _classify  # noqa: E402  (one classifier, one tie-break rule)

def classify(title):
    return _classify(title)[0]

def from_ytdlp(d, fallback_channel="?"):
    """yt-dlp -J output (a playlist with entries, or a single video) -> our rows."""
    if isinstance(d, dict) and "entries" in d:
        ch = d.get("channel") or d.get("uploader") or d.get("title") or fallback_channel
        out = []
        for e in d.get("entries") or []:
            if not e: continue
            if "entries" in e: out += from_ytdlp(e, ch); continue
            out.append(one(e, ch))
        return out
    if isinstance(d, dict) and ("view_count" in d or "views" in d): return [one(d, fallback_channel)]
    return []

def one(e, ch):
    return {"channel": e.get("channel") or e.get("uploader") or e.get("playlist_uploader") or ch,
            "title": e.get("title", ""), "views": e.get("view_count", e.get("views", 0)) or 0,
            "url": e.get("url") or e.get("webpage_url") or "", "duration": e.get("duration")}

def load_rows(path):
    d = json.load(open(path, encoding="utf-8"))
    if isinstance(d, list) and d and isinstance(d[0], dict) and "entries" in d[0]:
        return [r for x in d for r in from_ytdlp(x)]
    if isinstance(d, list): return [one(r, r.get("channel", "?")) if "view_count" in r else r for r in d]
    if "entries" in d or "view_count" in d: return from_ytdlp(d)
    return d.get("videos", [])

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    lo = float(a[a.index("--min") + 1]) if "--min" in a else 1.5
    files = [x for x in a if not x.startswith("--") and not re.match(r"^[\d.]+$", x)]
    if not files or not all(os.path.exists(f) for f in files): print(__doc__); sys.exit(1)
    rows = [r for f in files for r in load_rows(f)]
    if "--shorts" in a: rows = [r for r in rows if r.get("duration") and float(r["duration"]) <= 60]
    if "--long" in a:   rows = [r for r in rows if not r.get("duration") or float(r["duration"]) > 60]
    by = {}
    for r in rows: by.setdefault(r.get("channel", "?"), []).append(r)
    out, thin = [], []
    for ch, vids in by.items():
        views = [float(v.get("views", 0) or 0) for v in vids]
        med = statistics.median(views) if views else 0
        if len(vids) < 4:
            thin.append((ch, len(vids)))
            continue
        for v in vids:
            m = (float(v.get("views", 0) or 0) / med) if med else 0
            out.append({"channel": ch, "title": v.get("title", ""), "views": int(v.get("views", 0) or 0),
                        "median": int(med), "multiple": round(m, 2),
                        "formula": classify(v.get("title", "")), "url": v.get("url", "")})
    out = [r for r in out if r["multiple"] >= lo]
    out.sort(key=lambda r: -r["multiple"])
    if as_json: print(json.dumps({"outliers": out, "skipped_thin_channels": thin}, indent=1)); return
    print(f"\n  {len(rows)} videos across {len(by)} channels, outliers at {lo}x or better\n")
    for r in out[:25]:
        print(f"    {r['multiple']:5.2f}x  {r['views']:>9,}  vs {r['median']:>9,} median   {r['channel'][:22]:<22} {r['title'][:52]}")
        print(f"            {r['formula']}")
    if not out: print("    nothing cleared the threshold - collect more per channel or lower --min")
    if thin:
        print(f"\n  skipped {len(thin)} channel(s) with under 4 videos collected - a median off one or")
        print( "  two videos is not a median: " + ", ".join(f"{c} ({n})" for c, n in thin[:6]))
    counts = {}
    for r in out: counts[r["formula"]] = counts.get(r["formula"], 0) + 1
    if counts:
        print("\n  formulas among the outliers")
        for f, n in sorted(counts.items(), key=lambda x: -x[1]):
            print(f"    {n:2d}x  {f}")
    print()

if __name__ == "__main__":
    main()
