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

## Month plan comes first
If `guide/MONTH-PLAN.md` lists topics for the coming week's dates, use exactly those topics,
formats and link targets (it overrides the rotation below). Only invent topics for dates it
doesn't cover. When the plan runs out within the next 2 weeks, add a line to your final reply:
"MONTH-PLAN.md ends on <date> - time for a new month plan."

## What to make
For the 7 days Monday → Sunday after this run (India time), per BRIEF.md:
- 3 long videos (Mon, Wed, Fri) and 4 Shorts (Tue, Thu, Sat, Sun).
- Skip any date that already has a job in `jobs/` (count format too: a long-video date that
  already has a long job is done).
- Shorts must link a long video whose date is on or before the Short's date, using
  `{link:<that job's folder name>}` in the description.
- Never add extra uploads beyond this plan (no second video per day). Length and quality are
  what get the channel through the YouTube Partner Program review.
- **First Sunday of the month** (the Sunday of the coming week falls on day 1–7): replace that
  Sunday's Short with a **Compilation job** (below), if a series has 4+ published long videos
  (see `state/uploaded.json` / `done/`) that are not already in an earlier compilation.

## Compilation job (once a month, no new script)
Folder `jobs/comp-MMDD-<series>/` with only a `meta.json`:
```json
{"date": "YYYY-MM-DD", "compile": ["long-1201-...", "long02-garuda-soul-journey", "..."],
 "title": "கருட புராணம் முழு கதை | Garuda Puranam Full Story in Tamil (2 Hours)",
 "description": "...\n\n{chapters}\n\n...", "tags": ["..."],
 "privacy": "public", "category": "24", "made_for_kids": false}
```
- `compile` lists published long-video job names in story order (4–8 parts, 60–120 min total).
  The Action joins those exact videos; `{chapters}` becomes one chapter per part (its title).
- Only list videos that appear in `state/uploaded.json` and are in the GitHub release
  `published-longs` (`gh release view published-longs` if `gh` is available; otherwise trust
  `state/uploaded.json` for long videos uploaded since 2026-12-01, plus `long01-amba`).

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
  (roughly 110–190 Tamil words at +10%). Every long video is 2,000–2,600 Tamil words
  (20–25 min), 8–12 chapters - count the words with a quick script; if short, extend the
  story with real detail from the epic, never filler.
- Retell the epics faithfully: no invented scenes, no fake numbers.

## Finish
1. Append each new video to `guide/episodes.json` (same shape as the existing entries).
2. `git add jobs guide/episodes.json && git commit -m "week of YYYY-MM-DD: 7 scripts" && git push`
   (if the push is rejected, `git pull --rebase` then push again).
3. Reply with a short table: date, format, slug, title.
