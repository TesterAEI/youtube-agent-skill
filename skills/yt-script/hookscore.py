#!/usr/bin/env python3
"""hookscore.py - score a YouTube hook before you waste a take on it.

Five properties, 0-100 each. Four are content (SPECIFICITY, ADDRESS, STAKES, CURIOSITY) and one is a
gate (BREVITY). The verdict is 75% the two strongest content properties and 25% the weakest one,
scaled by brevity, plus or minus 8 for whether the hook has a recognisable formula shape at all.

Why not the plain mean: real hooks win on two or three properties, not five. The Statistic rarely
says "you"; The Question rarely carries a number. Averaging all five scored this file's own worked
examples as WEAK. The weakest property still costs, because a hook with one DEAD property leaks
there - but it no longer cancels two strong ones.

    python3 hookscore.py hooks.txt            # one hook per line, ranked
    python3 hookscore.py --hook "one line"    # score a single hook
    python3 hookscore.py --json hooks.txt     # machine-readable

WHAT THIS CAN AND CANNOT TELL YOU. Measured against 74 real short-form hooks (first 15 seconds of
auto-captions, top-8 and bottom-8 by views across five channels): it separates deliberately bad
hooks from real ones well, and it separates a creator's own hits from their own misses barely at
all. Treat a low score as a reason to look again, never a high score as a promise.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "hooks.json"), encoding="utf-8") as _fh: FORMULAS = json.load(_fh)["hooks"]

FILLER = {"basically","actually","literally","just","really","very","so","kind","sort","like",
          "guys","hey","welcome","today","video","subscribe","channel","dive","let's","gonna"}
# "Welcome back" openers are their own failure: the click is not confirmed and nothing is at stake.
OPENER = re.compile(r"^\s*(hey|hi|hello|what'?s up|welcome|in today'?s video|today we|so today|this video is about|"
                    r"let'?s (dive|get|talk)|before we (start|begin|get)|don'?t forget)\b", re.I)
VAGUE = {"amazing","incredible","insane","crazy","huge","massive","game","changer","secret",
         "powerful","ultimate","best","revolutionary","mind","blowing","unbelievable","awesome","cool"}
NUMWORD = r"(one|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|thirty|fifty|hundred|thousand|million|billion|twice|half)"
CONCRETE = re.compile(r"(?<![\w.])(\.?\d[\d,.]*\s?(%|k|m|x|s|h|mph|km/h|m/s|°c|°f)?(?!\w)|\$\d|"
                      r"\d+\s?(milli)?(second|minute|hour|day|week|month|year|metre|meter|mile|degree|kilo\w*|times?)s?\b|"
                      r"\b" + NUMWORD + r"\b)", re.I)
YOU = re.compile(r"\b(you|your|you're|youre|you'd|you'll|you've|yourself|sen|senin|sana|seni|siz|sizin)\b", re.I)
# Stakes are what it costs - money and time for a how-to, and for science the visceral stake: what
# would break, burn, kill or be impossible.
STAKE = re.compile(r"\b(los[et]\w*|wast\w*|quit|fail\w*|broke|break\w*|shatter\w*|crush\w*|cost\w*|risk\w*|before|"
                   r"stop|never|die|dying|dead|kill\w*|surviv\w*|freez\w*|froze\w*|boil\w*|burn\w*|venom\w*|"
                   r"poison\w*|eaten|explod\w*|impossible|can'?t|cannot|wrong|concussion|escap\w*|"
                   r"kaybet\w*|öl\w*|kır\w*|asla|imkansız|zehir\w*)\b", re.I)
CURIOSITY = re.compile(r"\b(why|how|what|which|until|before|but|nobody|almost|except|reason|actually|"
                       r"turns out|weird|strange|twist|without|instead|still|only|wrong|here is|here's|"
                       r"neden|nasıl|ama|aslında|kimse|peki|meğer)\b", re.I)

def words(t): return re.findall(r"[\w'%$.]+", t.lower())

def specificity(t):
    w = words(t)
    if not w: return 0
    nums = len(CONCRETE.findall(t))
    vague = sum(1 for x in w if x in VAGUE)
    filler = sum(1 for x in w if x in FILLER)
    s = 34 + min(nums, 3) * 20 - vague * 16 - filler * 6
    # proper nouns that are not sentence-initial read as named things
    s += min(18, 6 * sum(1 for x in t.split()[1:] if x[:1].isupper()))
    # compound modifiers are specific things: high-speed footage, blue-ringed octopus, 12-line file
    s += min(12, 6 * len(re.findall(r"\w-\w", t)))
    if OPENER.search(t): s -= 30
    return max(0, min(100, s))

def address(t):
    n = len(YOU.findall(t))
    first = 30 if YOU.search(" ".join(t.split()[:6])) else 0
    # Not every good hook says "you" - The Statistic and The Receipt rarely do. Missing it costs,
    # but it is not the dead property that saying nothing at stake is.
    return max(0, min(100, 42 + n * 18 + first))

def stakes(t):
    n = len(STAKE.findall(t))
    return max(0, min(100, 30 + n * 24 + (14 if CONCRETE.search(t) else 0) - (20 if OPENER.search(t) else 0)))

def curiosity(t):
    n = len(CURIOSITY.findall(t))
    q = 18 if "?" in t else 0
    # a hook that resolves itself has no gap left
    closed = -18 if re.search(r"\b(because|so that|which means)\b", t, re.I) else 0
    return max(0, min(100, 30 + n * 16 + q + closed - (20 if OPENER.search(t) else 0)))

def brevity(t):
    n = len(words(t))
    if n == 0: return 0
    # 9-24 words is the band a spoken hook lands in at ~150wpm inside 10 seconds
    if 9 <= n <= 24: return 100
    if n < 9:  return max(30, 100 - (9 - n) * 11)
    return max(10, 100 - (n - 24) * 7)

PROPS = [("SPECIFICITY", specificity), ("ADDRESS", address), ("STAKES", stakes),
         ("CURIOSITY", curiosity), ("BREVITY", brevity)]

def classify(t):
    """Most patterns matched wins; a tie goes to the formula whose first match comes earliest,
    because a hook's shape is set by how it opens."""
    best, key = None, (0, 0)
    for f in FORMULAS:
        found = [m for m in (re.search(p, t, re.I) for p in f["match"]) if m]
        if not found: continue
        k = (len(found), -min(m.start() for m in found))
        if k > key: best, key = f, k
    return (best["name"] if best else "Unclassified"), key[0]

CONTENT = ("SPECIFICITY", "ADDRESS", "STAKES", "CURIOSITY")

def score(t):
    parts = {n: fn(t) for n, fn in PROPS}
    c = sorted(parts[k] for k in CONTENT)
    v = 0.75 * (c[-1] + c[-2]) / 2 + 0.25 * c[0]
    v *= 0.6 + 0.4 * parts["BREVITY"] / 100
    name, hits = classify(t)
    v += 8 if hits else -8          # no formula shape is usually a summary, not a hook
    return parts, max(0, min(100, round(v))), name, hits

def band(v): return "STRONG" if v >= 72 else "WORKABLE" if v >= 55 else "WEAK"

def report(t, parts, verdict, name, hits):
    print(f"\n  {t.strip()}")
    print(f"  {'-' * min(72, max(20, len(t.strip())))}")
    for k, v in parts.items():
        print(f"    {k:<12} {v:3d}  {'#' * (v // 5)}")
    print(f"    {'VERDICT':<12} {verdict:3d}  {band(verdict)}")
    print(f"    formula      {name}" + (f"  ({hits} pattern{'s' if hits != 1 else ''} matched)" if hits else "  (no formula matched - that is usually a summary, not a hook)"))
    low = min(parts, key=parts.get)
    print(f"    weakest      {low} - {FIX[low]}")

FIX = {
 "SPECIFICITY": "swap one adjective for a number, a name or a date",
 "ADDRESS": "say 'you' in the first six words",
 "STAKES": "name what it costs them to keep doing it the current way",
 "CURIOSITY": "cut the half of the sentence that answers itself",
 "BREVITY": "9 to 24 words. Read it out loud and stop where you run out of breath",
}

def main():
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    if "--hook" in a:
        lines = [a[a.index("--hook") + 1]]
    elif a and os.path.exists(a[0]):
        lines = [l for l in open(a[0]).read().splitlines() if l.strip()]
    else:
        print(__doc__); sys.exit(1 if not a else 0)
    out = []
    for t in lines:
        parts, verdict, name, hits = score(t)
        out.append({"hook": t.strip(), "properties": parts, "verdict": verdict,
                    "band": band(verdict), "formula": name, "matched": hits})
    out.sort(key=lambda r: -r["verdict"])
    if as_json:
        print(json.dumps([{k: v for k, v in r.items() if k != "matched"} for r in out], indent=1)); return
    for r in out:
        report(r["hook"], r["properties"], r["verdict"], r["formula"], r["matched"])
    if len(out) > 1:
        print(f"\n  winner: {out[0]['hook'].strip()}  ({out[0]['verdict']}, {out[0]['band']})\n")

if __name__ == "__main__":
    main()
