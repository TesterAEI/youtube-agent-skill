#!/usr/bin/env python3
"""seo.py - the query test, run instead of eyeballed.

    python3 seo.py --title "..." --desc description.txt --query "mantis shrimp punch" --query "..."
    python3 seo.py --title "..." --desc description.txt --query "..." --tags "a, b, c" --json

For each query a real person would type, it checks that the words of the query are in the title and
the first two lines of the description - the only text that shows above "...more" and in the search
snippet. A query that is missing from both is a TITLE problem, not a description problem, and the
report says so.

It also checks the things that fail silently:
  - the first two lines run past ~150 characters, so the snippet cuts the promise
  - more than 60 hashtags, which makes YouTube ignore every hashtag on the video
    (https://support.google.com/youtube/answer/6390658)
  - tags over the 500-character box, or more than 15 of them (a wall of tags is not a strategy)
  - the description says nothing about the video in its first line (a link or a sponsor first)
"""
import json, os, re, sys

STOP = {"the","a","an","of","for","to","in","on","and","or","is","are","with","your","you","my","i",
        "this","that","it","how","what","why","does","do","its","it's","as","at","by","from","can",
        "doesn't","don't","isn't","can't","won't","not","so","be","there","when","who","which"}
SNIPPET = 150

def stem(w):
    w = w.lower().strip("'")
    for suf in ("ies", "es", "s", "ing", "ed"):
        if len(w) > 4 and w.endswith(suf) and not w.endswith(("ss", "is", "us")): return w[: -len(suf)]
    return w

def terms(t): return [stem(w) for w in re.findall(r"[^\W_][\w'-]*", t.lower()) if w not in STOP]

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    def opt(k): return a[a.index(k) + 1] if k in a else None
    title = opt("--title") or ""
    desc = opt("--desc") or ""
    if desc and os.path.exists(desc): desc = open(desc, encoding="utf-8").read()
    queries = [a[i + 1] for i, x in enumerate(a) if x == "--query" and i + 1 < len(a)]
    tags = [t.strip() for t in (opt("--tags") or "").split(",") if t.strip()]
    if not title or not queries: print(__doc__); sys.exit(1)

    lines = [l for l in desc.splitlines() if l.strip()]
    above = " ".join(lines[:2])
    t_terms, a_terms = set(terms(title)), set(terms(above))
    report, issues = [], []
    for q in queries:
        qw = [w for w in re.findall(r"[^\W_][\w'-]*", q.lower()) if w not in STOP]
        in_title = [w for w in qw if stem(w) in t_terms]
        in_above = [w for w in qw if stem(w) in a_terms]
        missing = [w for w in qw if stem(w) not in t_terms and stem(w) not in a_terms]
        verdict = "WINS" if not missing and in_title else "PARTIAL" if not missing else "MISSING"
        fix = ("" if verdict == "WINS" else
               "put the subject words in the title" if verdict == "PARTIAL" else
               f"add {', '.join(missing)} - to the TITLE if it is the main query, else the first line")
        report.append({"query": q, "verdict": verdict, "in_title": in_title, "above_fold": in_above,
                       "missing": missing, "fix": fix})
    if len(above) > SNIPPET:
        issues.append(f"the first two lines are {len(above)} characters - the snippet cuts near {SNIPPET}, "
                      f"so the promise has to be in the first {SNIPPET}")
    if lines and re.match(r"^\s*(https?://|www\.|this video is sponsored|sponsored by|#)", lines[0], re.I):
        issues.append("the first line is a link, a sponsor or hashtags - it should say what the video gives them")
    tags_in_desc = re.findall(r"(?<!\w)#\w+", desc)
    if len(tags_in_desc) > 60:
        issues.append(f"{len(tags_in_desc)} hashtags - over 60 and YouTube ignores all of them")
    elif len(tags_in_desc) > 3:
        issues.append(f"{len(tags_in_desc)} hashtags - only the first three show above the title; the rest do little")
    if tags:
        chars = sum(len(t) for t in tags) + 2 * (len(tags) - 1)
        if chars > 500: issues.append(f"tags are {chars} characters - the box takes 500")
        if len(tags) > 15: issues.append(f"{len(tags)} tags - fifteen is plenty; tags are a weak signal")
    out = {"title": title, "above_fold": above[:SNIPPET], "queries": report, "issues": issues}
    if as_json: print(json.dumps(out, indent=1, ensure_ascii=False)); return
    print(f"\n  title       {title}")
    print(f"  above fold  {above[:SNIPPET]}{'...' if len(above) > SNIPPET else ''}\n")
    for r in report:
        print(f"  {r['verdict']:<8} \"{r['query']}\"")
        if r["fix"]: print(f"           {r['fix']}")
    if issues: print()
    for i in issues: print(f"  x  {i}")
    wins = sum(r["verdict"] == "WINS" for r in report)
    print(f"\n  {wins}/{len(report)} queries covered by the title and the first two lines.\n")

if __name__ == "__main__":
    main()
