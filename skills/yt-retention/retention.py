#!/usr/bin/env python3
"""retention.py - read a YouTube Studio audience-retention export and find the leaks.

    python3 retention.py retention.csv
    python3 retention.py retention.csv --duration 600                 # needed when the position is a percentage
    python3 retention.py retention.csv --transcript transcript.srt    # names what was said at each drop
    python3 retention.py retention.csv --json

Get the file from Studio: Analytics -> a video -> Engagement -> the audience-retention chart ->
the download icon -> "Audience retention". Two columns, a position and the share still watching.
Every shape seen in the wild is read, and the report says which one it assumed:
  position   seconds (42), a timestamp (0:42 or 1:02:03), a percentage of the video (0-100) or a
             ratio (0.00-1.00)
  retention  a percentage (87.5 or 87.5%) or a ratio (0.875 - the Analytics API's audienceWatchRatio)

It reports three things, because they are three different problems with three different fixes:
  HOOK LEAK    what you lost in the first 30 seconds
  CLIFFS       single drops much steeper than the video's own typical drop - a moment people left at
  SLIDE        the steady bleed across the middle, in % per minute
and then names the ONE biggest leak, because that is the one to fix first.

With --transcript it prints what you were saying at each cliff, which is the only version of this
report you can act on without scrubbing the video yourself.
"""
import csv, json, os, re, statistics, sys

TS = re.compile(r"^\d{1,2}(:\d{1,2}){1,2}(\.\d+)?$")

def num(cell):
    """A cell as (value, kind) - kind is 'ts' for a timestamp, 'pct' when it carried a % sign."""
    c = cell.strip().replace(" ", "").replace(" ", "")
    if TS.match(c):
        parts = [float(p) for p in c.split(":")]
        v = 0.0
        for p in parts: v = v * 60 + p
        return v, "ts"
    pct = c.endswith("%")
    c = c.rstrip("%")
    # 87,5 (decimal comma) vs 1,234 (thousands) - a comma followed by exactly 3 digits is thousands
    if re.match(r"^-?\d+,\d{3}$", c): c = c.replace(",", "")
    else: c = c.replace(",", ".")
    try: return float(c), ("pct" if pct else "num")
    except ValueError: return None, None

def load_csv(path):
    rows, kinds = [], set()
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        sample = fh.read(4096); fh.seek(0)
        try: dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error: dialect = csv.excel
        for r in csv.reader(fh, dialect):
            vals = [num(c) for c in r]
            vals = [v for v in vals if v[0] is not None]
            if len(vals) >= 2:
                rows.append((vals[0][0], vals[1][0]))
                kinds.add(vals[0][1])
    rows.sort()
    return rows, kinds

def normalise(rows, kinds, dur):
    """Return rows as (seconds-or-percent, retention %) plus a note on what was assumed."""
    xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
    notes = []
    if max(ys) <= 1.5:
        ys = [y * 100 for y in ys]; notes.append("retention read as a 0-1 ratio")
    if "ts" in kinds:
        axis = "seconds"; notes.append("position read as timestamps")
    elif max(xs) <= 1.0:
        xs = [x * 100 for x in xs]; axis = "percent"; notes.append("position read as a 0-1 ratio of the video")
    elif max(xs) <= 100.5 and not (dur and max(xs) >= dur * 0.9):
        axis = "percent"; notes.append("position read as % of the video")
    else:
        axis = "seconds"
    if axis == "percent" and dur:
        xs = [x / 100.0 * dur for x in xs]; axis = "seconds"; notes.append(f"converted with --duration {dur:g}s")
    return list(zip(xs, ys)), axis, notes

def mmss(t):
    t = int(round(t)); return f"{t // 60}:{t % 60:02d}"

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    tr = a[a.index("--transcript") + 1] if "--transcript" in a else None
    dur = float(a[a.index("--duration") + 1]) if "--duration" in a else None
    files = [x for x in a if not x.startswith("--") and x != tr and not re.match(r"^[\d.]+$", x)]
    if not files or not os.path.exists(files[0]): print(__doc__); sys.exit(1)
    raw, kinds = load_csv(files[0])
    if len(raw) < 8: print("could not read at least 8 data points from that csv"); sys.exit(1)
    rows, axis, notes = normalise(raw, kinds, dur)
    xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
    secs = axis == "seconds"
    unit = "s" if secs else "%"
    start = ys[0] or 100.0
    # HOOK: the first 30 seconds; on a percent axis with no duration, the first 10% of the video
    cutoff = 30.0 if secs else 10.0
    hook_end = min((y for x, y in rows if x <= cutoff), default=start)
    hook_leak = start - hook_end

    steps = [(ys[i - 1] - ys[i], xs[i - 1], xs[i]) for i in range(1, len(rows))]
    body = [s for s in steps if s[1] >= cutoff]
    typical = statistics.median([max(0, d) for d, _, _ in body]) if body else 0
    # a cliff is a drop clearly out of line with this video's own normal step, and big enough to matter
    bar = max(1.0, typical * 3)
    cliffs = sorted([s for s in body if s[0] >= bar], reverse=True)[:5]
    cliffs = [{"from": round(x0, 1), "to": round(x1, 1), "lost": round(d, 2),
               "label": (f"{mmss(x0)}-{mmss(x1)}" if secs else f"{x0:.0f}-{x1:.0f}%")} for d, x0, x1 in cliffs]

    # SLIDE: the bleed across the middle with the cliffs taken out, per minute (or per 10% of the video)
    mid = [s for s in body if s[0] < bar]
    span = sum(x1 - x0 for _, x0, x1 in mid) or 1
    lost_mid = sum(max(0, d) for d, _, _ in mid)
    slide = lost_mid / span * (60 if secs else 10)
    slide_unit = "% per minute" if secs else "% per tenth of the video"

    said = {}
    if tr and os.path.exists(tr) and secs:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-edit"))
        from deadair import load as load_cues
        cues = load_cues(tr)
        for c in cliffs:
            near = [q[2] for q in cues if q[0] <= c["to"] + 1 and q[1] >= c["from"] - 2]
            said[c["label"]] = " ".join(near)[:160]
    elif tr and not secs:
        notes.append("--transcript needs seconds: pass --duration so the percent axis can be converted")

    # the ONE leak to fix first
    biggest_cliff = cliffs[0]["lost"] if cliffs else 0
    candidates = [("HOOK LEAK", hook_leak if hook_leak >= 25 else hook_leak * 0.4),
                  ("CLIFF", biggest_cliff * 1.5),
                  ("SLIDE", lost_mid * 0.5)]
    first = max(candidates, key=lambda c: c[1])[0]
    if hook_leak < 25 and biggest_cliff < 3 and (not secs or slide < 3):
        first = "NONE"

    out = {"points": len(rows), "axis": axis, "assumed": notes, "start": round(start, 2),
           "end": round(ys[-1], 2), "hook_leak": round(hook_leak, 2), "typical_step": round(typical, 3),
           "cliffs": cliffs, "slide": round(slide, 3), "slide_unit": slide_unit, "said": said,
           "fix_first": first}
    if as_json: print(json.dumps(out, indent=1)); return

    print(f"\n  {files[0]}   {len(rows)} points   {start:.1f}% -> {ys[-1]:.1f}%   axis: {axis}")
    for n in notes: print(f"  assumed: {n}")
    verdict = "healthy" if hook_leak < 25 else "leaking" if hook_leak < 40 else "severe"
    print(f"\n  HOOK LEAK   {hook_leak:.1f}% lost in the first {'30s' if secs else '10% of the video'}   [{verdict}]")
    print(f"              under 25 is healthy. Over it, fix the first line before anything else.\n")
    print(f"  CLIFFS      drops of {bar:.1f}% or more in one step (this video's typical step is {typical:.2f}%)")
    for c in cliffs:
        line = f"    -{c['lost']:5.1f}%  at {c['label']:>11}"
        if c["label"] in said: line += f'   "{said[c["label"]]}"'
        print(line)
    if not cliffs: print("    none - the loss is all slide, not moments")
    print(f"\n  SLIDE       {slide:.2f}{slide_unit} across the middle, cliffs taken out")
    print( "              a steady slide is pacing, not content. Cut the middle, do not rewrite it.\n")
    advice = {
        "HOOK LEAK": "the opening. Rewrite the first 15 seconds - /yt-script, and score it with hookscore.py.",
        "CLIFF": f"the cliff at {cliffs[0]['label'] if cliffs else ''}. Signpost or cut what is said there.",
        "SLIDE": "the slide. Tighten the middle - /yt-edit finds the dead air and retakes.",
        "NONE": "nothing in the video. Retention is healthy, so the problem is packaging - /yt-package.",
    }
    print(f"  FIX FIRST   {advice[first]}\n")

if __name__ == "__main__":
    main()
