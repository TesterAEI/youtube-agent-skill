---
name: yt-package
description: >-
  Write and lint the title and thumbnail for a YouTube video as one pairing,
  checking truncation, duplication and vagueness before publish. Use for
  "title ideas", "what should I call this", "thumbnail text", "my CTR is
  bad", packaging, or any request to rename or repackage an existing video.
---

# yt-package

The title and the thumbnail are ONE unit. Writing them separately is why most packaging fails: the
thumbnail repeats the title, and half the click surface says the same thing twice.

```bash
python3 title.py --title "..." --thumb "AI RAN IT"
python3 title.py titles.txt            # one per line, ranked
python3 title.py titles.txt --name "Mantis Shrimp"   # the subject is a name, so it counts as specific
```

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

## Rules the tool enforces, and why

- **60 characters** is where desktop search truncates, **40** is a mobile home feed. Both are
  reported because they fail differently: a desktop cut loses the tail, a mobile cut can lose the
  subject.
- **The thumbnail must not repeat the title.** Different words, same promise.
- **Three words maximum on the thumbnail.** At feed size a fourth word is a grey smear.
- **A number, a name or a date** beats every adjective available to you.
- **Two all-caps words is the ceiling** before a title reads as spam, and a capitalised hype word
  ("INSANE", "EXPLAINED") costs on its own. Acronyms (DNA, NASA) are not shouting.
- **A title must promise, not just name a topic.** A question, a contradiction ("never", "without",
  "twice") or a stake. "The Mantis Shrimp Punch" is a topic; "Why the Mantis Shrimp Never Breaks Its
  Own Arm" is a promise.
- **Thumbnail text must be real words** or none at all. A faceless thumbnail with no text is fine;
  a single stray letter is not.

## Write ten, keep two

Generate ten titles, run them all through `title.py`, show the user the top three with their scores
and the specific issue on each. For the winner, write the thumbnail brief: the expression, the
framing, the three words, and what the background has to do to hold contrast at feed size.

## Faceless thumbnails

No face means the SUBJECT has to carry the emotion. Brief it as: the creature or object close up and
filling at least half the frame, one point of motion or tension (the strike, the bubble, the crack),
a background one colour that contrasts with the subject, and the three words on the side away from
the action. Check it at 160x90 pixels: if you cannot tell what the animal is, it fails.

## Worked example

| title | score | issue |
| --- | --- | --- |
| How a Thumb-Sized Shrimp Survives a 23 m/s Punch | 99 | mobile feed cuts after "Survives" |
| The Spring Inside a Mantis Shrimp's Arm | 92 | none |
| The INSANE Mantis Shrimp Punch EXPLAINED | 55 | hype in capitals, no promise |

Winner pairing: title "The Spring Inside a Mantis Shrimp's Arm", thumbnail "BOILS WATER"
(different words, same promise). Check every figure against a source before it goes on a thumbnail:
the popular ".22 bullet" comparison is about the strike's ACCELERATION, not its top speed (about
23 m/s), so "as fast as a bullet" would be wrong.

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
