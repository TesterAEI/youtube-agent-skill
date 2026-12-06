#!/usr/bin/env python3
"""chapters.py - YouTube chapters from a timestamped transcript.

    python3 chapters.py transcript.srt            # or .vtt / whisper .json
    python3 chapters.py transcript.srt --target 8 --json

Prints a description block you can paste straight under a video. YouTube's own rules, enforced here
rather than assumed: the list must start at 00:00, needs at least three entries, and each chapter
must be at least 10 seconds long. A block that breaks any of those silently does not become
chapters, which is why this checks instead of trusting.

Boundaries come from the gaps - the pauses you actually took between sections - scored by how long
the pause was and how much the vocabulary changes across it. It is a first draft you retitle, not a
summariser.
"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-edit"))
from deadair import load, parse_ts  # noqa: E402  (same parser, one implementation)

STOP = set("the a an of for to in on and or is are was were be been with this that it as at by from "
           "you your i my we our they them he she but so if then than there here what which who how "
           "when where why not no yes do does did just really very like about into over out up down "
           "can could will would should have has had get got make made go going went one two".split())

# Turkish function words, so a Turkish transcript is chaptered on content words too.
STOP |= set("bir bu şu ve ile için ama çok daha gibi kadar sonra önce olan oldu olarak değil var yok "
            "ben sen biz siz onlar onu bunu şunu neden nasıl peki yani şey işte hani kendi içinde".split())

WORD = re.compile(r"[^\W\d_][\w']{3,}")   # any alphabet - Turkish ç ğ ı ö ş ü included

def keywords(text):
    return {w for w in WORD.findall(text.lower()) if w not in STOP}

def words_in(text):
    return [w for w in WORD.findall(text.lower()) if w not in STOP]

def cap(w, turkish=False):
    if turkish and w[:1] == "i": return "İ" + w[1:]
    return w[:1].upper() + w[1:]

def distinctive(chapter_text, other_text, n=3):
    """Words frequent HERE and rare in the rest of the video - what makes this section this section."""
    here, rest = words_in(chapter_text), words_in(other_text)
    scores = {}
    for w in set(here):
        scores[w] = here.count(w) / (1 + rest.count(w))
    picked = []
    for w in sorted(scores, key=lambda w: (-scores[w], here.index(w))):
        if any(w[:5] == p[:5] for p in picked): continue   # punch / punches
        picked.append(w)
        if len(picked) == n: break
    return picked

def mmss(t):
    t = int(t); h, m, s = t // 3600, (t % 3600) // 60, t % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    target = int(a[a.index("--target") + 1]) if "--target" in a else 7
    a = [x for x in a if not x.startswith("--") and not x.isdigit()]
    if not a or not os.path.exists(a[0]): print(__doc__); sys.exit(1)
    cues = load(a[0])
    if len(cues) < 6: print("too few cues to chapter"); sys.exit(1)
    dur = cues[-1][1]
    cand = []
    for i in range(1, len(cues)):
        gap = cues[i][0] - cues[i - 1][1]
        before = " ".join(c[2] for c in cues[max(0, i - 12):i])
        after = " ".join(c[2] for c in cues[i:i + 12])
        kb, ka = keywords(before), keywords(after)
        shift = 1 - (len(kb & ka) / len(kb | ka)) if (kb | ka) else 0
        cand.append((gap * 1.6 + shift * 3.2, cues[i][0], i))
    cand.sort(reverse=True)
    picked, MIN = [0.0], 10.0
    for _, t, i in cand:
        if len(picked) >= target: break
        if all(abs(t - p) >= MIN for p in picked) and dur - t >= MIN:
            picked.append(t)
    picked.sort()
    turkish = any(ch in " ".join(c[2] for c in cues).lower() for ch in "çğışöü")
    chapters = []
    for n, t in enumerate(picked):
        end = picked[n + 1] if n + 1 < len(picked) else dur
        inside = [c for c in cues if c[0] >= t and c[1] <= end]
        text = " ".join(c[2] for c in inside)
        other = " ".join(c[2] for c in cues if not (c[0] >= t and c[1] <= end))
        kw = distinctive(text, other)
        title = " ".join(cap(w, turkish) for w in kw) or "Section"
        opening = next((c[2] for c in inside if len(c[2].split()) >= 4), inside[0][2] if inside else "")
        chapters.append({"start": round(t, 2), "label": mmss(t), "draft_title": title,
                         "opening": opening[:90], "seconds": round(end - t, 2)})
    ok = len(chapters) >= 3 and chapters[0]["start"] == 0 and all(c["seconds"] >= MIN for c in chapters)
    if as_json:
        print(json.dumps({"valid": ok, "chapters": chapters}, indent=1)); return
    print()
    for c in chapters:
        print(f"  {c['label']} {c['draft_title']}")
        print(f"        opens: \"{c['opening']}\"")
    print(f"\n  {len(chapters)} chapters"
          f"{'' if ok else '  -- INVALID: YouTube needs 3+, a 00:00 first entry and 10s minimum each'}")
    print("  Retitle every line before pasting. The draft is the words that make each section")
    print("  different from the rest; the 'opens' line is what the viewer hears first.\n")

if __name__ == "__main__":
    main()
