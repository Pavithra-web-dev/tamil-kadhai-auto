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

## Results come first (every run)
Read `guide/RESULTS.md` (real YouTube Analytics, refreshed before each run) BEFORE choosing anything:
- Topics/characters behind the best Shorts and the long videos with the best "still watching at
  2:00" -> do more of them next week. Weak ones (low views AND low % watched) -> drop that angle.
- You may swap the month plan's topics for dates you are writing (not already written ones) when
  the results clearly favour another topic; keep festival dates. Note every swap in MONTH-PLAN.md
  under a heading "Changes from results (<date>)" with the one-line reason.
- Long videos under 30% at 2:00: open the next ones INSIDE the most dramatic moment, first line =
  the shocking fact; no greeting, no "இந்த வீடியோவில" before 0:20.
- End your final reply with 3 lines: what worked, what didn't, what you changed this week.

## Month plan comes next
If `guide/MONTH-PLAN.md` lists topics for the coming week's dates, use exactly those topics,
formats and link targets (it overrides the rotation below). Only invent topics for dates it
doesn't cover. When the plan runs out within the next 2 weeks, add a line to your final reply:
"MONTH-PLAN.md ends on <date> - time for a new month plan."

## What to make
For the 7 days Monday → Sunday after this run (India time), per BRIEF.md:
- 3 long videos (Mon, Wed, Fri) and 7 Shorts (one every day, Mon–Sun).
- Skip what already exists in `jobs/` or `done/`: a date is done when it has a Short, and on
  Mon/Wed/Fri also a long job. Write only the missing piece.
- Shorts must link a long video whose date is on or before the Short's date, using
  `{link:<that job's folder name>}` in the description.
- Never add uploads beyond this plan (max one long + one Short per day). Every script is a new,
  distinct story: quality is what gets the channel through the YouTube Partner Program review.
- Compilations: only when MONTH-PLAN.md schedules one (then use the Compilation job below).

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
 "privacy": "public", "category": "24", "made_for_kids": false,
 "thumb_text": "2-3 Tamil words (long videos only; use \n for a second line)", "thumb_beat": 0}
```
Voice: the AI voice for everything. Do NOT add `"voice": "human"` (the creator can't record
regularly; that option exists only if they ask for one specific video).
Long videos: beat 0's `screen` is the thumbnail picture - one deity/character close-up, strong
emotion, bright rim light, darker empty area at the lower left (the text goes there).
Long-video descriptions: put `{chapters}` where the chapter list should go (the Action fills
in the real timestamps after rendering).

## Pictures must follow YouTube's guidelines (monetization depends on it)
Every `screen` prompt and every thumbnail must be family-friendly and advertiser-friendly:
- No blood, gore, wounds, torture, corpses or severed body parts; no nudity; women and men fully
  and modestly clothed. Deities shown respectfully (no mocking, no sexualised poses).
- Violence, war, hell and punishments are shown SYMBOLICALLY: the moment before, a shadow, flames
  in the background, a frightened face, Yama's court, a dark river - never the injury itself.
- No real people, celebrities, politicians, logos or film/TV stills; nothing that looks like news
  footage or a real event.
- Thumbnails: no shocking or gory images, no misleading scenes that are not in the video.
The Action also strips graphic words from prompts automatically, but write them clean in the
first place - a stripped prompt can lose its meaning.

## Quality checks before pushing
- Hooks: write 5 per video, translate each to English, score them with
  `python tools/hookscore.py <file.txt>` and use the top one.
- Titles: lint the English version with `python tools/title.py "<title>"`.
- Validate: every `script.json` and `meta.json` parses as JSON. Every Short is 45–75 s
  (roughly 110–190 Tamil words at +10%). Every long video is 900–1,100 Tamil words
  (8–10 min), 5–6 chapters - except the weekly temple story and Garuda Puranam lengths in the
  "Growth plan" section of MONTH-PLAN.md - and has `thumb_text` - count the words with a quick script; if short, extend the
  story with real detail from the epic, never filler.
- Retell the epics faithfully: no invented scenes, no fake numbers.

## Finish
1. Append each new video to `guide/episodes.json` (same shape as the existing entries).
2. `git add jobs guide/episodes.json && git commit -m "week of YYYY-MM-DD: scripts" && git push`
   (if the push is rejected, `git pull --rebase` then push again).
3. Reply with a short table: date, format, slug, title.
