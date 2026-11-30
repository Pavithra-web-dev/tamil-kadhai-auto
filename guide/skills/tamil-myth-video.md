---
name: tamil-myth-video
description: Make a Tamil mythology/devotional YouTube video (long or Short) in the style of the top Tamil channels - spoken-Tamil storytelling, a new AI-painted scene every few seconds, devotional music and sound effects. Use for any @tamil_kadhaii video script, re-render, or "make it like the reference channels / make it engaging / it feels like reading".
---

# tamil-myth-video

Reference channels (studied 2026-11-30 from their public frame grids and descriptions):
- **அதுதான் ரகசியம்**: "யார் இந்த முருகன்", 792K views, 23 min
- **Siththar Aanmeegam**: "திருப்பதி எழுமலையான் எவ்வாறு தோன்றினார்? Untold Story of Tirupati Balaji", 731K views, 13 min
- **Deep Tamil Audiobooks**: "சிவபுராணம் முழு கதை தமிழில்", 1.67M views, 2 h 49 min

The project lives in `D:\tamil-kadhai\`. Rules for the week and the queue are in `BRIEF.md`.
This skill is about **how a video should feel**.

## Why our early videos failed ("it feels like reading")
Plain background, no music, every word as a caption, a flat voice and written-style Tamil.
Each rule below fixes one of these.

## 1. Script: talk, don't read
- **Spoken Tamil (பேச்சுத் தமிழ்), not written Tamil.** Use "சொன்னாரு", "இருந்துச்சு",
  "தெரியுமா?", "இல்லையா?", "ன்னு", "பாருங்க". Never "என்று கூறினார்", "ஆகும்", "நினைப்பது".
  Read each line aloud in your head: if a grandmother wouldn't say it that way, rewrite it.
- **Talk to the viewer.** "நீங்க யோசிச்சு பாருங்க...", "இப்போ தான் கதையே ஆரம்பிக்குது",
  "இதுக்கு அப்புறம் நடந்தது தான் யாருமே எதிர்பார்க்காதது".
- **Show the scene.** Describe what the character sees, hears and feels before you say what happens:
  "நடு ராத்திரி. கங்கை கரையில குளிர் காத்து. கர்ணன் தனியா நிக்கிறான்...".
- **Short lines.** One idea per beat, 8–20 words. A beat is one picture.
- **Open loops.** Every 60–90 s (long) or every 3–4 beats (Short), tease what's coming:
  "ஆனா அந்த வரம் தான் பின்னாடி அவன் உயிரையே எடுக்கப் போகுது".
- **Hook (first 2 beats):** the most dramatic moment or a question the viewer can't leave
  unanswered. No greetings, no channel intro before it.
- **Ending:** the emotional payoff, one line of meaning ("இதுதான் உண்மையான தானம்"), then a comment
  question, then the next video's name. For festival topics add a short devotional line
  ("முருகா சரணம்") as the reference channels do.
- Faithful to the epic: no invented events or numbers. When versions differ, say so
  ("வியாசர் சொல்றது இது... கம்பர் சொல்றது இது...").

## 2. Moods (make the voice move)
Every beat gets `"mood"`: `calm` (setting the scene), `suspense` (slower, lower, long pause),
`action` (faster), `emotional` (slow, soft), `reveal` (the big answer: slow, deep, longest pause).
A good script changes mood at least every 3 beats. The hook is `suspense` or `reveal`.

## 3. Visuals: a new painted scene every few seconds
- Every beat gets `"screen"`: an English prompt for ONE specific frame. Include:
  - who is in it (same wording for a character every time, for example "Karna: tall, dark-skinned
    warrior, long black hair, golden armour fused to his chest, glowing golden earrings")
  - what they're doing, and where
  - the light ("dawn rays", "oil-lamp glow", "stormy dusk", "fire-lit night")
  - the camera ("close-up of his face", "wide shot from behind", "low angle")
- Vary shots like a film: wide establishing → medium → close-up on the face at the emotional line.
  Never two similar frames in a row.
- Look of the reference channels: cinematic devotional painting, warm gold/saffron/maroon light,
  temples, sages around a fire, misty mountains, deities with a soft halo. `gen_image.py`
  adds this style automatically, so the prompt only needs to describe the scene.
- Shorts: 9:16, 8–12 beats. Long: 16:9, one beat per 6–10 s.
- Then run `py gen_image.py fill <script.json>`, which needs `D:\tamil-kadhai\secrets\gemini_key.txt`.

## 4. Sound
`make_video.py` adds these by default: a tanpura-style drone under the voice, a deep boom on
the opening beat and a soft whoosh at every scene change. For a festival video or a
compilation, a better royalty-free devotional track can go in `"bgm"`. Never use film songs or
copyrighted bhajans.

## 5. Captions
- Shorts: `"captions": "words"` (big 2–3 word captions; many people watch Shorts muted).
- Long videos: `"captions": "none"`. The reference channels show no captions; the picture tells the story.

## 6. Titles and thumbnails (copy the reference pattern)
- Long: Tamil question or "முழு கதை" + English keyword tail:
  "திருப்பதி எழுமலையான் எவ்வாறு தோன்றினார்? Untold Story of Tirupati Balaji in Tamil".
- Thumbnail: the deity or hero big and glowing, 2–4 big Tamil words in gold, a dark background.

## Checklist before rendering
- [ ] Every line sounds spoken, not written
- [ ] Hook is in the first 2 beats with no greeting
- [ ] Every beat has `mood` and `screen`, and the mood changes at least every 3 beats
- [ ] Characters are described the same way in every `screen`
- [ ] An open loop every 60–90 s (long) or every 3–4 beats (Short)
- [ ] Captions setting matches the format
- [ ] Images filled (or the report says they weren't, and why)
