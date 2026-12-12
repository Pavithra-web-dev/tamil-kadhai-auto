# Production brief: @tamil_kadhaii (read this before making any video)

Voice profile: `C:\Users\Rentla.in\.claude\youtube\voice.md`. Niche research: `research\VIRAL-REPORT.md`.
**How every video must look and sound:** `C:\Users\Rentla.in\.claude\skills\tamil-myth-video\SKILL.md`
(spoken Tamil, `mood` and `screen` on every beat, captions only on Shorts). Read it before writing any script.

## Goal: monetization through watch hours
The channel already has 1,000+ subscribers. What's missing is **4,000 public watch hours in 12 months**,
and only long videos earn those. Long videos come first. Shorts exist only to send viewers to them.

## Weekly output (Monday → Sunday of the coming week)
- **3 long videos**, dated Monday, Wednesday and Friday, **8–10 min** once rendered (changed 2026-12-12: the 9-min video was watched 25% through, the 26-min one 6%).
  (Changed 2026-12-05: our 20–26 min videos got 12–171 views; this channel's audience finishes
  shorter stories. See guide/MONTH-PLAN.md "Why this plan changed".) Every long video needs
  `thumb_text` in meta.json (2–3 Tamil words, not the title) - the Action builds the thumbnail.
  Each video must be a distinct story with its own script: no templated or repeated uploads
  (YPP rejects "inauthentic content").
- **7 Shorts, one EVERY day** (on Mon/Wed/Fri it goes out with that day's long video), 45–75 s (YouTube allows Shorts up to 3 min; longer than 90 s loses viewers). Each one is a
  standalone "ஏன்?" mystery taken from a long video that is already out, and its description links
  that long video.
- **Once a month (first Sunday), only when MONTH-PLAN.md asks for it:** one "full story compilation" (60–120 min) joining 4–8 already
  published long videos of one series (for example all Garuda Puranam parts) into one video.
  Deep Tamil Audiobooks' 2.8 h Siva Puranam has 1.67M views. People play these in the background,
  so they earn the most watch hours. No new script: see "Compilation job" in ROUTINE.md.

## Shorts formula (from the niche's top outliers)
- One standalone **"[famous character] ஏன் [one strange specific act]?"** mystery per Short.
  Never "Part N". It must make sense to someone who has never seen the channel.
- Beat 1 (hook, ≤8 s): the question itself. Beat 2: what everyone thinks. Beats 3–5: the real
  reason from the epic, with one concrete detail (a number, a name, a place). Last beat: the payoff
  sentence, then "முழு கதை channel-ல இருக்கு".
- Title: the Tamil question + one emoji + "| Mahabharatham shorts" (or Ramayanam / Puranam).
  Keep it under 70 characters.
- Rotate sources, devotional first (that is what this channel's audience watches): about 3 Vishnu /
  avatar / Perumal, 2 Shiva / Murugan / Ayyappan / Amman, 1 Ramayanam, 1 Mahabharatham per week.

## Long-video formula
- Three series, one long video each per week: (a) **Mahabharatham full stories** in story order
  (PLAN.md backlog, continue from `episodes.json`); (b) **கருட புராணம்** (Garuda Puranam), one topic
  each: the soul's journey after death, the 28 narakas, specific sins and punishments, rituals for
  the dead; (c) **Murugan / Shiva / temple origin stories** ("எவ்வாறு தோன்றினார்?", "Untold Story of
  ..."), the format of the 730K–790K reference videos. Tie these to the coming festival when one is
  near (Karthigai Deepam, Thaipusam, Shivaratri, Kandha Sashti, Vaikunta Ekadasi).
- 900–1,100 Tamil words ≈ 8–10 min at rate "+4%". Split into 5–6 chapters.
- The best-performing videos on this channel are deity stories (Parashurama 20.6K, Vamana 17.6K,
  Shiva-Sati 6.1K, Krishna 6.4K). Prefer those over war politics and death rituals.
- Titles: Tamil question or "முழு கதை" + English keyword tail, as in
  "திருப்பதி எழுமலையான் எவ்வாறு தோன்றினார்? Untold Story of Tirupati Balaji in Tamil".
- Pictures: one per beat, a beat being 6–10 s of speech, with every scene different.
- Shape: cold open on the most dramatic moment (2 beats), "இந்த வீடியோவில்..." promise, then
  chapters every 45–90 s (`"chapter"` on the first beat of each), ending with a comment question +
  the next episode's name.

## Rules
- Pictures follow YouTube's guidelines: nothing graphic (no blood, gore, torture, nudity);
  hell, war and punishment shown symbolically. Details in ROUTINE.md "Pictures must follow".
- Retell the epic faithfully: no invented scenes, no "this is real history", no fake numbers.
  When versions differ, use the most widely known Tamil telling.
- Hooks: write 5 per video, translate each to English, score with
  `py -I %USERPROFILE%\.claude\skills\yt-script\hookscore.py file.txt`, use the top one.
  Titles: lint English versions with `..\yt-package\title.py`.
- Never reuse a topic already listed in `episodes.json`.
- Voice: `ta-IN-ValluvarNeural` (AI) for all videos. Shorts rate "+10%", long "+4%".

## How to build and queue (all on D:, since C: has no space)
1. Script → `D:\tamil-kadhai\weekly\<YYYY-MM-DD>\<slug>\script.json` (format in make_video.py docstring).
   Give EVERY beat a `"screen"` field: an English image prompt describing one specific scene
   (who, doing what, where, mood, camera angle). Keep a recurring character described the
   same way in every prompt. Keep beats short (one image per 4–7 s of speech) so the picture
   changes often, like the top channels do.
1b. Images: `py gen_image.py fill <path>\script.json` (Gemini; fills `"image"` on every beat).
   If it stops because no key is set or the key is refused, render without images and say so in
   the report.
2. Render: `$env:TEMP='D:\claude-tmp'; $env:TMP=$env:TEMP; cd D:\tamil-kadhai; py make_video.py <path>\script.json`
3. Queue: `D:\tamil-kadhai\queue\<slug>\video.mp4` + `meta.json`
   (date, title, description, tags, privacy "public", category "24", made_for_kids false).
   Long-video descriptions include the chapters from `out\chapters.txt`.
   Shorts descriptions link that week's long video with `{link:<long-slug>}`, but only if the long
   video's date is on or before the Short's date.
4. Append each video to `episodes.json`.
