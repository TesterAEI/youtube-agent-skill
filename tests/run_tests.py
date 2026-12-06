#!/usr/bin/env python3
"""Regression tests for the eight tools. Standard library only.

    python3 tests/run_tests.py          # or: python3 -m unittest discover tests

The fixtures are one 131-second faceless animal-science video (a mantis shrimp explainer) in three
transcript formats, a Turkish snippet, three retention exports in different shapes, a hand-collected
niche file and a yt-dlp playlist. Every number asserted here was checked by hand against the input.
"""
import json, os, subprocess, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.environ.get("YT_SKILLS_DIR") or os.path.join(ROOT, "skills")   # point at another copy to compare
F = os.path.join(ROOT, "tests", "fixtures")

def run(tool, *args):
    r = subprocess.run([sys.executable, os.path.join(S, tool), *args], capture_output=True, text=True)
    if r.returncode: raise AssertionError(f"{tool} failed:\n{r.stdout}\n{r.stderr}")
    return r.stdout

def js(tool, *args): return json.loads(run(tool, *args, "--json"))

def f(name): return os.path.join(F, name)

sys.path.insert(0, os.path.join(S, "yt-script"))
import hookscore  # noqa: E402

BAD_OPENERS = [
    "Hey guys, welcome back to the channel, today we are looking at a really amazing shrimp.",
    "In today's video we are going to talk about the mantis shrimp and why it is so cool.",
    "This video is about the mantis shrimp.",
    "Let's dive into this incredible topic, it is honestly insane.",
    "Before we start, don't forget to like and subscribe to the channel.",
]

class Edit(unittest.TestCase):
    def test_finds_every_planted_problem(self):
        for name in ("tr.srt", "tr.vtt", "tr.json"):
            cuts = js("yt-edit/deadair.py", f(name))["cuts"]
            kinds = [c["kind"] for c in cuts]
            self.assertEqual(kinds.count("REPEAT"), 2, name)
            self.assertEqual(kinds.count("FILLER"), 4, name)
            self.assertTrue(all(c["end"] - c["start"] >= 0.25 for c in cuts if c["kind"] == "DEAD"), name)

    def test_turkish_fillers(self):
        cuts = js("yt-edit/deadair.py", f("tr_tr.srt"))["cuts"]
        self.assertEqual(sorted(c["why"] for c in cuts if c["kind"] == "FILLER"), ["yani", "şey"])

class Chapters(unittest.TestCase):
    def test_boundaries_match_the_sections(self):
        ch = js("yt-chapters/chapters.py", f("tr.srt"), "--target", "5")
        self.assertTrue(ch["valid"])
        starts = [c["start"] for c in ch["chapters"]]
        for got, want in zip(starts, [0, 24, 55, 85, 114]):
            self.assertLessEqual(abs(got - want), 1.5, starts)

    def test_titles_are_distinct_and_unicode(self):
        ch = js("yt-chapters/chapters.py", f("tr_tr.srt"))
        self.assertFalse(ch["valid"])                    # 31 seconds cannot hold three 10s chapters
        words = " ".join(c["draft_title"] for c in ch["chapters"])
        self.assertNotIn("Inde", words); self.assertNotIn("Uyor", words)

class Hooks(unittest.TestCase):
    def test_own_examples_are_not_weak(self):
        with open(os.path.join(S, "yt-script", "hooks.json"), encoding="utf-8") as fh: d = json.load(fh)["hooks"]
        for key in ("example", "example_science"):
            ok = sum(hookscore.score(h[key])[1] >= 55 for h in d)
            self.assertGreaterEqual(ok, 15, f"{key}: only {ok}/21 WORKABLE or better")

    def test_examples_classify_as_their_own_formula(self):
        with open(os.path.join(S, "yt-script", "hooks.json"), encoding="utf-8") as fh: d = json.load(fh)["hooks"]
        for key in ("example", "example_science"):
            ok = sum(hookscore.classify(h[key])[0] == h["name"] for h in d)
            self.assertGreaterEqual(ok, 19, f"{key}: {ok}/21")

    def test_bad_openers_stay_weak(self):
        for t in BAD_OPENERS:
            self.assertLess(hookscore.score(t)[1], 30, t)

class Package(unittest.TestCase):
    def test_hype_caps_does_not_beat_a_real_promise(self):
        rows = {r["title"]: r["score"] for r in js("yt-package/title.py", f("titles.txt"))}
        self.assertGreater(rows["Why the Mantis Shrimp Never Breaks Its Own Arm"],
                           rows["The INSANE Mantis Shrimp Punch EXPLAINED"] + 15)

    def test_junk_thumbnail_and_duplicates(self):
        r = js("yt-package/title.py", "--title", "This Shrimp Punches Hard", "--thumb", "x")[0]
        self.assertIn("thumb-empty", [k for k, _ in r["issues"]])
        r = js("yt-package/title.py", "--title", "This Shrimp Punches Hard", "--thumb", "SHRIMP")[0]
        self.assertIn("duplicate", [k for k, _ in r["issues"]])

    def test_names_count_as_specific(self):
        r = js("yt-package/title.py", "--title", "Why the mantis shrimp never breaks its arm",
               "--name", "mantis shrimp")[0]
        self.assertNotIn("no-number", [k for k, _ in r["issues"]])

class Retention(unittest.TestCase):
    def test_seconds_export(self):
        r = js("yt-retention/retention.py", f("ret_sec.csv"))
        self.assertEqual([c["from"] for c in r["cliffs"]], [51.0, 81.0])
        self.assertEqual(r["fix_first"], "CLIFF")

    def test_ratio_export_matches_seconds_export(self):
        r = js("yt-retention/retention.py", f("ret_pct.csv"), "--duration", "131")
        self.assertAlmostEqual(r["start"], 98.9, places=1)
        self.assertEqual([round(c["from"]) for c in r["cliffs"]], [51, 81])

    def test_timestamp_positions(self):
        r = js("yt-retention/retention.py", f("ret_mmss.csv"))
        self.assertEqual(r["axis"], "seconds")
        self.assertEqual(r["cliffs"][0]["from"], 40.0)

class Viral(unittest.TestCase):
    def test_multiples_and_thin_channels(self):
        r = js("yt-viral/swipe.py", f("collected.json"), "--min", "2.0")
        self.assertEqual(r["outliers"][0]["multiple"], 13.48)
        self.assertEqual(r["skipped_thin_channels"], [["Big Channel", 2]])

    def test_ytdlp_input_and_shorts_filter(self):
        r = js("yt-viral/swipe.py", f("ytdlp_channel.json"), "--shorts", "--min", "1.5")
        self.assertEqual(len(r["outliers"]), 1)
        self.assertEqual(r["outliers"][0]["formula"], "The Question")

class Shorts(unittest.TestCase):
    def test_finds_the_three_self_contained_sections(self):
        picks = js("yt-shorts/shorts.py", f("tr.srt"), "--top", "3")
        starts = sorted(round(p["start"]) for p in picks)
        self.assertEqual(len(starts), 3)
        for got, want in zip(starts, [24, 58, 89]):
            self.assertLessEqual(abs(got - want), 2, starts)
        self.assertTrue(all(p["section_breaks"] == 0 for p in picks))

class Seo(unittest.TestCase):
    def test_query_test(self):
        r = js("yt-seo/seo.py", "--title", "This Shrimp Punches as Fast as a .22 Bullet", "--desc", f("desc.txt"),
               "--query", "mantis shrimp punch", "--query", "why doesn't mantis shrimp break its claw")
        self.assertEqual([q["verdict"] for q in r["queries"]], ["WINS", "MISSING"])
        self.assertEqual(r["queries"][1]["missing"], ["claw"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
