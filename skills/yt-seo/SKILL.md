---
name: yt-seo
description: >-
  Write the description, tags and search-facing text for a YouTube video,
  aimed at the query a real person types. Use for "write my description",
  "tags", "SEO", "help this video get found", "nobody is finding this".
---

# yt-seo

Search is a smaller lever than packaging and a bigger one than people think for evergreen videos.
For a video aimed at the subscriber feed, say so and spend the effort on `/yt-package` instead.

## Before you write

1. Read `~/.claude/youtube/voice.md` if it exists. That is the user's voice profile: how they talk
   on camera, the words they never use, who they are talking to, what they will not claim. If it
   does not exist, ask for **three of their own videos**, read or transcribe them, infer the voice,
   and write the file. A script in the wrong voice is worse than no script, because they have to
   read it out loud. A new or faceless channel with nothing to transcribe yet: start from the
   closest file in `templates/examples/` (for example `critter-mechanics-voice.md` for a faceless
   animal-science channel), say which one you used, and ask them to correct it after the first video.
2. Never invent a number, a result or a source. If a figure would strengthen it and you do not have
   one, ask for it or write the line without it.

## The tool

```bash
python3 seo.py --title "..." --desc description.txt \
  --query "mantis shrimp punch" --query "how fast is a mantis shrimp punch" \
  --query "why doesn't mantis shrimp break its claw" --tags "mantis shrimp, stomatopod"
```

It runs the query test below instead of eyeballing it: for each query, WINS (in the title and above
the fold), PARTIAL (only in the description) or MISSING, and which words to add where. It also flags
a first two lines longer than the ~150-character snippet, a link or sponsor as the first line, more
than three hashtags (only three show) or more than 60 (YouTube then ignores them all), and a tag box
over 500 characters.

## The description

- **The first two lines are the only ones anyone reads.** They show above "...more" and they are
  the search snippet. Say what the video gives them, in the words they would have typed.
- Then the link or the resource, if there is one, so it is above the fold.
- Then chapters (`/yt-chapters` writes them).
- Then the long version: what is covered, who it is for, what it assumes.

## Tags, honestly

Tags are a weak signal and YouTube has said so. Use them for disambiguation - spellings, the tool
names, the abbreviations people actually type - and stop. Fifteen is plenty. A wall of tags is not
a strategy and stuffing unrelated ones is against the terms.

## The query test

Before handing anything over, write the three search queries this video should win, and check the
title and first two description lines contain the words in those queries. If they do not, the
problem is the title, not the description.

## Worked example

Title "How a Thumb-Sized Shrimp Survives a 23 m/s Punch". First two lines: "How does a mantis shrimp
punch hard enough to boil water without breaking its own arm? The spring, the bubbles and the spiral armour."
Queries: "mantis shrimp punch" WINS, "how fast is a mantis shrimp punch" MISSING "fast", "why doesn't mantis
shrimp break its claw" MISSING "claw" - so either the title says claw or that query is not this
video's to win. Tags: mantis shrimp, stomatopod, cavitation, Bouligand structure, peacock mantis
shrimp. Five is enough.

## Shorts

A Short's title and description barely matter for search; the first line spoken and the on-screen
text do the work. Write a description of one sentence plus at most three hashtags and stop.

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
