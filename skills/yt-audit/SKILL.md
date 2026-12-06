---
name: yt-audit
description: >-
  Audit a YouTube channel end to end - packaging, consistency, the first
  fifteen seconds, and what to fix first. Use for "audit my channel", "why
  isn't my channel growing", "review my videos", or a pasted channel URL.
---

# yt-audit

An audit that lists twenty problems is a way of avoiding the one that matters. This ends in ONE fix.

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

## What you need, and what to do without it

| input | what it unlocks | without it |
| --- | --- | --- |
| last 10 titles | the title set, `title.py` | ask for the channel URL and read the public page |
| thumbnails (images) | the feed-size check | say the check was skipped; do not guess from titles |
| first 15 s of 3 videos (transcript or captions) | `hookscore.py` | ask for the auto-captions, or skip and say so |
| upload dates | rhythm | the public page shows them |
| retention export | `/yt-retention` | skip; never infer retention from views |

Run what the inputs allow and print a coverage line at the top: which of the five checks ran. An
audit missing two checks is still useful if it says which two.

```bash
python3 ../yt-package/title.py last10.txt          # the set, ranked, with the shared shape visible
python3 ../yt-script/hookscore.py first15s.txt     # one opening per line
```

## What to look at, in this order

1. **The last ten titles, as a set.** Read them as a list, the way the channel page shows them. Do
   they promise different things? Run them through `../yt-package/title.py`. A channel where every
   title is the same shape has a format problem, not a title problem.
2. **The thumbnails, at feed size.** Shrink them. What survives? If three of them are unreadable at
   that size, that is the fix and nothing else matters yet.
3. **The first fifteen seconds of the three most recent.** Transcribe them and score with
   `../yt-script/hookscore.py`. This is where most channels lose.
4. **Upload rhythm.** Not frequency - CONSISTENCY. Six videos in one week and then nothing for a
   month is worse than one a fortnight forever.
5. **The retention shape**, if they can export it. `/yt-retention`.

## What to hand back

- The single biggest fix, named, with what to do this week.
- Three things that are already working, so they do not break them. Be specific; "your energy is
  good" is not an observation.
- What NOT to do yet, and why.

Never open an audit with praise you do not mean, and never end one with a list of twenty things.

## Faceless channels

Replace "energy on camera" with the voice and the footage. The usual single fix on a faceless channel
is one of three: the first visual is not the subject (a logo, a slow zoom on water), the voice-over
starts after the picture, or every title has the same shape ("The X That Y"). Check those first.

## Output shape

```
COVERAGE  titles yes · thumbnails no · hooks yes (3) · rhythm yes · retention no
THE FIX   <one sentence> - this week: <one concrete action>
WORKING   1. ... 2. ... 3. ...   (each names a specific video)
NOT YET   <what to leave alone, and why>
```

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
