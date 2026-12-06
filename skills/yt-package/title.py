#!/usr/bin/env python3
"""title.py - lint a YouTube title and thumbnail pairing before you publish it.

    python3 title.py --title "..." --thumb "AI RAN IT"
    python3 title.py titles.txt            # one per line, ranked
    python3 title.py --title "..." --json
    python3 title.py titles.txt --name "Mantis Shrimp"   # a subject that is a name counts as specific

The pairing is the unit, not the title. A title that repeats the thumbnail text wastes half the
click surface, and that is the single most common mistake this checks for.

Length: YouTube truncates around 60 characters on desktop search and around 40 on a mobile home
feed. Both limits are reported because they are different failures - a desktop truncation loses the
tail, a mobile one can lose the subject.
"""
import json, re, sys, os

DESKTOP, MOBILE, HARD = 60, 40, 100
VAGUE = {"amazing","incredible","insane","crazy","huge","massive","ultimate","best","powerful",
         "secret","revolutionary","mindblowing","epic","perfect","complete","everything","shocking",
         "unbelievable","explained","craziest","wildest","coolest"}
STOP = {"the","a","an","of","for","to","in","on","and","or","is","are","with","your","you","my","i",
        "this","that","it","how","what","why","its","it's","as","at","by","from"}
# Words that turn a topic into a promise: a question, a contradiction, a mechanism, a stake.
TENSION = re.compile(r"\b(why|how|what happens|never|without|can'?t|doesn'?t|don'?t|won'?t|isn'?t|only|"
                     r"actually|really|twice|survives?|breaks?|kills?|impossible|instead|vs\.?|versus|"
                     r"until|before|after|inside|secretly|wrong|lie|myth)\b", re.I)
ACRONYM = {"DNA","RNA","NASA","USA","UK","AI","CO2","UV","LED","GPS","MRI","ATP","PH"}

# How much each issue costs. Not all issues are equal: a duplicated thumbnail wastes half the click
# surface, a mobile cut is only a warning.
WEIGHT = {"length": 14, "mobile": 5, "shouting": 16, "hype-caps": 12, "vague": 14, "no-number": 10,
          "front-load": 10, "flat": 10, "duplicate": 18, "thumb-length": 12, "thumb-empty": 18}

def words(t): return re.findall(r"[^\W_][\w']*", t.lower())

def sentence_case_names(t):
    """In a sentence-case title, a capitalised word that is not the first is a name."""
    small = {"a","an","the","of","in","on","to","for","and","or","vs","at","by","with","as","from","is"}
    toks = [w for w in t.split() if re.match(r"[^\W\d_]", w)]
    content = [w for w in toks[1:] if w.lower() not in small]
    if content and all(w[:1].isupper() for w in content): return []   # Title Case - capitals say nothing
    return [re.sub(r"[^\w-]", "", w) for w in content if w[:1].isupper() and not w.isupper()]

def check(title, thumb=None, names=()):
    t = title.strip()
    n = len(t)
    issues, good = [], []
    if n > HARD: issues.append(("length", f"{n} characters - YouTube's hard limit is {HARD}"))
    elif n > DESKTOP: issues.append(("length", f"{n} characters - desktop search cuts near {DESKTOP}"))
    else: good.append(f"{n} characters, inside the {DESKTOP}-character desktop cut")
    if n > MOBILE:
        head = t[:MOBILE].rsplit(" ", 1)[0]
        issues.append(("mobile", f'a mobile feed shows about "{head}..." - check the subject survives'))
    caps = [w.strip(".,:;!?") for w in t.split() if len(w.strip(".,:;!?")) > 2 and w.strip(".,:;!?").isupper()
            and not re.search(r"\d", w)]
    caps = [w for w in caps if w not in ACRONYM]
    if len(caps) > 2: issues.append(("shouting", f"{len(caps)} all-caps words - two is the ceiling before it reads as spam"))
    hype = [w for w in caps if w.lower() in VAGUE]
    if hype: issues.append(("hype-caps", f"{', '.join(hype)} in capitals - shouting an adjective is the clickbait tell"))
    v = [w for w in words(t) if w in VAGUE]
    if v: issues.append(("vague", f"{', '.join(sorted(set(v)))} - swap for a number, a name or a date"))
    nums = re.findall(r"\d[\d,.]*%?", t)
    named = [x for x in names if x.lower() in t.lower()] or sentence_case_names(t)
    if nums: good.append(f"carries a concrete figure ({', '.join(nums[:3])})")
    if named: good.append(f"carries a name ({', '.join(named[:2])})")
    if not nums and not named:
        issues.append(("no-number", "no number, date or name - the most reliable single fix "
                                    "(pass --name \"Mantis Shrimp\" if the subject is a name)"))
    q = t.endswith("?")
    if q: good.append("open question in the title")
    tense = TENSION.findall(t)
    if tense and not q: good.append(f"tension word ({tense[0]}) - a promise, not just a topic")
    if not q and not tense:
        issues.append(("flat", "names a topic but promises nothing - add the question, the contradiction or the stake"))
    front = [w for w in words(t)[:3] if w not in STOP]
    if not front: issues.append(("front-load", "the first three words are all filler - move the subject forward"))
    if thumb is not None:
        tw = set(words(thumb))
        if not [w for w in tw if len(w) >= 3] and not re.search(r"\d", thumb):
            issues.append(("thumb-empty", f'"{thumb}" is not thumbnail text - one to three real words, or none at all'))
        hw = set(words(t)) - STOP
        shared = (tw - STOP) & hw
        if shared:
            issues.append(("duplicate", f"thumbnail repeats the title on {', '.join(sorted(shared))} - "
                                        "the thumbnail should say what the title does not"))
        elif [w for w in tw if len(w) >= 3]:
            good.append("thumbnail and title carry different words")
        if len(words(thumb)) > 3:
            issues.append(("thumb-length", f"{len(words(thumb))} words on the thumbnail - three is the ceiling at feed size"))
    score = max(0, min(100, 100 - sum(WEIGHT[k] for k, _ in issues) + len(good)))
    return {"title": t, "chars": n, "score": score, "issues": issues, "good": good}

def show(r):
    print(f'\n  "{r["title"]}"')
    print(f"  {r['chars']} chars   score {r['score']}/100")
    for k, m in r["issues"]: print(f"    x  {k:<12} {m}")
    for m in r["good"]:      print(f"    ok              {m}")

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    thumb = a[a.index("--thumb") + 1] if "--thumb" in a else None
    names = [a[i + 1] for i, x in enumerate(a) if x == "--name" and i + 1 < len(a)]
    if "--title" in a:
        rows = [check(a[a.index("--title") + 1], thumb, names)]
    elif a and os.path.exists(a[0]):
        rows = [check(l, thumb, names) for l in open(a[0]).read().splitlines() if l.strip()]
    else:
        print(__doc__); sys.exit(1)
    rows.sort(key=lambda r: -r["score"])
    if as_json: print(json.dumps(rows, indent=1)); return
    for r in rows: show(r)
    print()

if __name__ == "__main__":
    main()
