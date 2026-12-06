#!/usr/bin/env python3
"""shorts.py - find the Shorts already inside a long video, from its transcript.

    python3 shorts.py transcript.srt              # or .vtt / whisper .json
    python3 shorts.py transcript.srt --top 5 --min 20 --max 55 --json

A Short is not the best moment of the video. It is a moment that SURVIVES WITHOUT THE VIDEO AROUND IT.
Every span between --min and --max seconds that starts and ends on a cue boundary is scored on the
three things that decide that:

  OPENS     the first line is a complete thought - it does not lean on the previous minute
            ("so", "and", "now", "this", "it", "here is the weird part" all lean)
  TURNS     there is a claim and then something that complicates or proves it
            ("but", "turns out", "instead", "twice", "which means", a question then its answer)
  LANDS     it ends on a full sentence, not a trail-off, and not in the middle of a thought

It also scores the span's first line with ../yt-script/hookscore.py, and says when the line has to be
replaced (it almost always does - the long video's line assumes context this viewer does not have).
Overlapping candidates are dropped in favour of the better one, so the list is five different Shorts.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "yt-edit"))
sys.path.insert(0, os.path.join(HERE, "..", "yt-script"))
from deadair import load, FILLER_ONLY  # noqa: E402
from hookscore import score as hook_score, band  # noqa: E402

LEAN = re.compile(r"^\s*(so|and|but|or|now|then|also|because|this|that|these|those|it|its|it's|they|their|"
                  r"he|she|which|here is the|here's the|which is why|anyway|okay|ok|well|as i said|"
                  r"like i said|remember|again|ve|ama|yani|işte|bu|şu|o)\b", re.I)
TURN = re.compile(r"(, not\b|\bnever\b|\b(but|turns out|instead|actually|twice|which means|except|until|so the|that is why|"
                  r"the trick|the reason|the answer|here is why|why|how|ama|aslında|meğer)\b)", re.I)
BACKREF = re.compile(r"\b(those|these|that|this|it|they|them|the same|again)\b", re.I)
SECTION_GAP = 1.2   # a pause this long inside a span is a section break - the span is two thoughts
ENDS = re.compile(r"[.!?…]['\"”)]?\s*$")

def mmss(t):
    t = int(t); return f"{t // 60}:{t % 60:02d}"

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    def opt(k, d): return float(a[a.index(k) + 1]) if k in a else d
    top, lo, hi = int(opt("--top", 5)), opt("--min", 20), opt("--max", 55)
    a = [x for x in a if not x.startswith("--") and not re.match(r"^[\d.]+$", x)]
    if not a or not os.path.exists(a[0]): print(__doc__); sys.exit(1)
    raw = load(a[0])
    # a pause is measured against ANY previous cue - an "um" between two lines is not silence
    gaps = [raw[k][0] - raw[k - 1][1] if k else 9.0 for k in range(len(raw))]
    cues = [(c[0], c[1], c[2], g) for c, g in zip(raw, gaps) if c[2].strip() and not FILLER_ONLY.match(c[2])]
    # drop the first take of a retake - the Short uses the take the speaker kept
    def head(t): return re.sub(r"[^\w ]", "", t.lower()).split()[:5]
    cues = [c for k, c in enumerate(cues)
            if not (k + 1 < len(cues) and len(head(c[2])) >= 3 and head(c[2]) == head(cues[k + 1][2]))]
    if len(cues) < 3: print("too few spoken cues to cut Shorts from"); sys.exit(1)

    cands = []
    for i in range(len(cues)):
        gap_before = cues[i][3]
        for j in range(i, len(cues)):
            dur = cues[j][1] - cues[i][0]
            if dur > hi: break
            if dur < lo: continue
            first, last = cues[i][2], cues[j][2]
            body = " ".join(c[2] for c in cues[i:j + 1])
            opens = 100 - (55 if LEAN.match(first) else 0) + (10 if gap_before >= 0.8 else 0)
            opens -= 20 if len(first.split()) < 5 else 0
            opens -= 25 if BACKREF.search(" ".join(first.split()[1:5])) else 0
            breaks = sum(1 for k in range(i + 1, j + 1) if cues[k][3] >= SECTION_GAP)
            turns = min(100, 40 + 25 * len(TURN.findall(" ".join(c[2] for c in cues[i + 1:j + 1])))
                        + (20 if "?" in body else 0))
            if j + 1 == len(cues):
                lands = 100 if ENDS.search(last) else 60
            else:
                gap_after = cues[j + 1][3]
                lands = (60 if ENDS.search(last) else 0) + (25 if gap_after >= 0.8 else 0)
                # the next line continuing the thought means this one did not finish it
                lands += 15 if not LEAN.match(cues[j + 1][2]) else 0
            sweet = 100 - abs(dur - 38) * 1.5     # 30-45s is where a Short is finished, not abandoned
            total = 0.35 * max(0, opens) + 0.25 * turns + 0.3 * lands + 0.1 * sweet - 30 * breaks
            cands.append({"start": round(cues[i][0], 2), "end": round(cues[j][1], 2), "seconds": round(dur, 1),
                          "label": f"{mmss(cues[i][0])}-{mmss(cues[j][1])}", "score": max(0, min(100, round(total))),
                          "section_breaks": breaks,
                          "opens": max(0, min(100, opens)), "turns": turns, "lands": min(100, lands),
                          "first_line": first, "last_line": last})
    cands.sort(key=lambda c: -c["score"])
    picked = []
    for c in cands:
        if all(c["end"] <= p["start"] or c["start"] >= p["end"] for p in picked):
            parts, verdict, formula, _ = hook_score(c["first_line"])
            c["first_line_hook"] = verdict
            c["first_line_band"] = band(verdict)
            c["needs_new_first_line"] = bool(LEAN.match(c["first_line"])) or verdict < 55
            picked.append(c)
        if len(picked) == top: break
    if as_json: print(json.dumps(picked, indent=1, ensure_ascii=False)); return
    print(f"\n  {a[0]}   {len(cues)} spoken cues   Shorts of {lo:g}-{hi:g}s\n")
    for n, c in enumerate(picked, 1):
        print(f"  {n}. {c['label']}  ({c['seconds']}s)   score {c['score']}   "
              f"opens {c['opens']}  turns {c['turns']}  lands {c['lands']}")
        print(f"     first: \"{c['first_line'][:90]}\"")
        print(f"     last:  \"{c['last_line'][:90]}\"")
        if c["section_breaks"]: print(f"     crosses {c['section_breaks']} section break(s) - check it is one thought")
        flag = "WRITE A NEW FIRST LINE" if c["needs_new_first_line"] else "first line can stay"
        print(f"     hook {c['first_line_hook']} {c['first_line_band']} - {flag}\n")
    if not picked: print("  no span between those lengths starts and ends on a cue - try --min/--max\n")
    print("  Rank is a shortlist, not a verdict. Watch each one with the sound off before cutting it.\n")

if __name__ == "__main__":
    main()
