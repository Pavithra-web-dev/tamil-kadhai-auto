# Weekly routine: write next week's videos for @tamil_kadhaii

You run every Sunday in the cloud with this repo checked out. Your job is to **write** next
week's videos as job folders and push them. You do not render or upload anything: the
`Daily publish` GitHub Action generates the images, renders and uploads each job on its date.

## Read first
1. `guide/BRIEF.md`: weekly output, formulas and rules. Ignore its "How to build and queue"
   section and every `D:\` / `py` path in it: in this repo the steps are the ones below.
2. `guide/skills/tamil-myth-video.md`: how every video must look and sound (spoken Tamil,
   `mood` and `screen` on every beat, captions only on Shorts).
3. `guide/voice.md`, `guide/research/VIRAL-REPORT.md`, `guide/research/swipe*.txt`.
4. `guide/episodes.json` + `state/uploaded.json` + the folder names in `jobs/` and `done/`:
   never repeat a topic that appears in any of them.

## What to make
For the 7 days Monday → Sunday after this run (India time), per BRIEF.md:
- 3 long videos (Mon, Wed, Fri) and 4 Shorts (Tue, Thu, Sat, Sun).
- Skip any date that already has a job in `jobs/` (count format too: a long-video date that
  already has a long job is done).
- Shorts must link a long video whose date is on or before the Short's date, using
  `{link:<that job's folder name>}` in the description.

## Each job = one folder `jobs/<slug>/`
Slug: `long-MMDD-<topic>` or `short-MMDD-<topic>` (MMDD = its publish date), lowercase ASCII.

`script.json`: format exactly as in the docstring at the top of `pipeline/make_video.py`.
Every beat has `text`, `mood` and an English `screen` image prompt (one specific scene).
Shorts: `"format": "short"`, `"rate": "+10%"`, 45–75 s of speech. Long: `"format": "long"`,
`"rate": "+4%"`, chapters on the first beat of each chapter. Voice `ta-IN-ValluvarNeural`.
Do NOT add `image` fields; the Action fills them.

`meta.json`:
```json
{"date": "YYYY-MM-DD", "title": "...", "description": "...", "tags": ["..."],
 "privacy": "public", "category": "24", "made_for_kids": false}
```
Long-video descriptions: put `{chapters}` where the chapter list should go (the Action fills
in the real timestamps after rendering).

## Quality checks before pushing
- Hooks: write 5 per video, translate each to English, score them with
  `python tools/hookscore.py <file.txt>` and use the top one.
- Titles: lint the English version with `python tools/title.py "<title>"`.
- Validate: every `script.json` and `meta.json` parses as JSON. Every Short is 45–75 s
  (roughly 110–190 Tamil words at +10%). Every long video is 1,500–2,500 Tamil words.
- Retell the epics faithfully: no invented scenes, no fake numbers.

## Finish
1. Append each new video to `guide/episodes.json` (same shape as the existing entries).
2. `git add jobs guide/episodes.json && git commit -m "week of YYYY-MM-DD: 7 scripts" && git push`
   (if the push is rejected, `git pull --rebase` then push again).
3. Reply with a short table: date, format, slug, title.
