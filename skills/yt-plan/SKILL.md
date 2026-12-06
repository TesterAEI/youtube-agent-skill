---
name: yt-plan
description: >-
  Plan a week or a month of YouTube uploads - what to post, when, and in
  what order, sized to the creator's actual capacity. Use for "plan my
  week", "content calendar", "what should I post", "I have no idea what to
  make next".
---

# yt-plan

A plan that does not fit the week is a list of regrets. Ask two questions before writing anything:
**how many hours do you actually have**, and **what is already half-made**. Ask them once, together.
If the user says "just plan it" or does not answer, plan with stated defaults (6 hours, nothing
half-made, best day unknown) and print the assumptions as the first line of the plan, so they can
correct one number instead of the whole table.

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

## The shape of a week

- **One anchor.** The video the week is for. It gets the most time and it goes out on the day the
  channel's own analytics say is best - ask for that, do not assume Tuesday.
- **One cheap one.** Built from something that exists: a clip, a reaction, a follow-up to the
  comment that got the most replies last week.
- **Shorts from the anchor.** Three, cut from the long video, not written separately. `/yt-shorts`
  finds them.

Three uploads on a seven-day week, not seven. A plan that posts daily is not a plan anyone
recognises, and the empty days are what make the filled ones survive a bad week.

## What things cost (use these unless the user gives their own)

| piece | on camera | faceless |
| --- | --- | --- |
| long video, 6-10 min | 6-10 h | 5-8 h (script 2, voice-over 1, footage and edit 2-5) |
| Short written from scratch | 1-2 h | 1-1.5 h (footage search is most of it) |
| Short cut from the anchor | 20-40 min | 20-40 min |
| comment follow-up video | 1-2 h | 1-2 h |

A faceless week is footage-bound, not script-bound: pick the anchor whose footage already exists or
can be licensed this week.

## Shorts-first channels

When the channel lives on Shorts, flip the shape: the anchor is a batch of three Shorts on ONE theme
(three animals, one mechanism), the cheap one is a Short answering the most-asked comment, and a long
video is optional. Space Shorts at least a day apart.

## What to hand back

A table: day, format, working title, the one sentence it promises, and what already exists for it.
Then the honest line at the bottom - how many hours this costs, and what to drop first if the week
goes wrong.

## Worked example (Critter Mechanics, 6 hours, mantis shrimp video already recorded)

Assumed: best day unknown - check Studio > Audience > "When your viewers are on YouTube".

| day | format | working title | the one sentence it promises | already exists |
| --- | --- | --- | --- | --- |
| Tue | long (anchor) | The Spring Inside a Mantis Shrimp's Arm | how a shrimp punches without breaking itself | script, voice-over |
| Thu | Short | It Hits You Twice | the punch that boils water | anchor 0:58-1:23 |
| Sat | Short | The Spiral That Stops Cracks | why the club does not shatter | anchor 1:29-1:51 |
| Sun | Short (cheap) | How the Pistol Shrimp Does It | answers last week's top comment | the comment |

About 5.5 hours. If the week goes wrong, drop the Sunday Short first; never the anchor.

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
