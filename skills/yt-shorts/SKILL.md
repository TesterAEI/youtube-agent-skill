---
name: yt-shorts
description: >-
  Find the Shorts hiding inside a long video and write them, using the
  transcript to pick self-contained moments. Use for "cut this into shorts",
  "clip this", "repurpose this video", "what should I clip".
---

# yt-shorts

A Short cut out of a long video is not a clip of the best moment. It is a moment that **survives
without the video around it**, which is a much smaller set.

## The tool

```bash
python3 shorts.py transcript.srt                   # top 5, 20-55 seconds
python3 shorts.py transcript.srt --min 25 --max 45 --top 3 --json
```

It scores every span that starts and ends on a cue for the three tests below (OPENS, TURNS, LANDS),
drops retakes and filler, refuses spans that start on a line leaning on what came before ("so",
"now here is the weird part", "those bubbles"), penalises spans that cross a section break, and
returns non-overlapping candidates. It scores each first line with `hookscore.py` and says when to
write a new one. It finds the span; you still write the line.

## Picking

Read the transcript and find spans of 20-55 seconds where all three are true:

1. It opens on a complete thought. If the first sentence needs the previous minute, it is not a Short.
2. There is a turn in it - a claim, then something that complicates or proves it.
3. It ends on a line, not a trail-off.

Rank the candidates and show the user the top five with their timecodes and first line, so they can
reject one without reading the whole transcript.

## Writing each one

- **A NEW first line.** The long video's line assumes context this viewer does not have. Write the
  replacement and run it through `../yt-script/hookscore.py`.
- **On-screen text for the first two seconds**, different words from the spoken line.
- **A loop point**: what the last line sets up so the first line answers it.
- Vertical framing note - what gets cropped out of a 16:9 frame and whether that matters.

## Faceless and vertical

On a faceless channel the 16:9 footage is cropped to 9:16, so say for each Short what stays in the
centre third and whether the action leaves the frame - a strike filmed from the side often does. If it
does, the Short needs a re-cut from the source footage, not a crop.

## Worked example

From the 2-minute mantis shrimp video, `shorts.py` returned the three sections as three Shorts:
0:24-0:53 (the spring), 0:58-1:23 (the boiling water), 1:29-1:51 (the spiral armour). It skipped
"Now here is the weird part." as an opening, because it needs the minute before it. New first line
for the second one: "This shrimp hits you twice with one punch, and the second hit is made of
boiling water." (hookscore 61, WORKABLE). On-screen text: "IT HITS TWICE".

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
