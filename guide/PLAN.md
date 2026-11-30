# Tamil kadhaaiiii: 8-week monetization plan

Channel: https://youtube.com/@tamil_kadhaii · 2.41K subscribers (checked 2026-11-29)

## Audit: the one fix

**The channel has five channels inside it.** The last 60 uploads include Nithyananda clips,
motivation lines, travel vlogs, Tenali Raman, and Mahabharatham. Viewers who subscribed for one
never see it again, so long videos get 0–5 views. **The fix: from today, upload only Tamil
mythology stories.** Every upload is a numbered part of a series.

**Already working (don't break these):**
1. The Mahabharatham Shorts series. Parts 1–4 got 1.1K–2.2K views each, every time, with no
   viral luck. That steady repeat audience is what a monetized channel is built on.
2. "Secret / twist" titles with a question ("எப்படி...?"). That's the shape of your best
   story titles.
3. Your subscriber count is already past YPP's 1,000.

**Don't do yet:** don't chase the 318K motivation Short with more of the same. It brings in
viewers who won't watch a 12-minute story, so it adds no watch hours.

## The YPP maths (be honest about it)

YouTube Partner Program ad revenue needs **1,000 subscribers** (✅ done) **plus either**
- **4,000 public watch hours on long videos in the last 12 months**, or
- **10 million Shorts views in the last 90 days.**

(Check the live numbers in YouTube Studio → Earn; YouTube changes them occasionally.)

Shorts views do **not** count toward watch hours. So the 4,000-hour route runs on long videos:

| target | per day |
| --- | --- |
| 4,000 hours in 60 days | ~67 watch hours/day |
| at ~4 min watched per view (10–12 min video) | **~1,000 long-video views/day** |

Your long videos get almost nothing today, so **2 months is a stretch goal, not a promise.**
If the plan below works, 3–5 months is the realistic range. Whatever happens, the lever is the
same: long videos people watch to the end, fed by daily Shorts.

**Before applying:** YouTube reviews the whole channel. Clips of other people's speeches
(the @SriNithyananda uploads) can get an application rejected for *reused content*. Set those
to Private before you apply. Also, AI-voice videos over the same plain background can be
flagged as *repetitive / mass-produced*. Every video needs real images per scene and its own
script (the video maker supports this; see below).

## The weekly machine

| day | upload |
| --- | --- |
| every day | 1 Short (a story part, ≤60 s). Set its **Related video** to that week's long video |
| Tue + Fri | 1 long video, 10–15 min, full story with chapters |
| Sunday (from week 3) | 1 compilation, 25–40 min ("மகாபாரதம் Part 1–10 முழு கதை"). Long sessions pile up watch hours fast |

Each long video gets cut into 4–6 Shorts, so one script feeds the whole week.

## Long-video backlog (16 episodes, in story order)

1. ✅ அம்பையின் முழு கதை: Who Really Killed Bhishma? *(rendered)*
2. திருதராஷ்டிரன் ஏன் கண் தெரியாமல் பிறந்தான்? (Vyasa, Ambika, Ambalika, Vidura)
3. விதுரர் யார்? Yama's curse (Mandavya story)
4. காந்தாரி ஏன் கண்ணைக் கட்டிக்கொண்டாள்?
5. கர்ணனின் பிறப்பு ரகசியம் (Kunti's mantra)
6. பாண்டுவின் சாபம் (Kindama's curse)
7. பாண்டவர், கௌரவர் பிறப்பு + Duryodhana's birth omens
8. துரோணர் & ஏகலைவன்
9. அரக்கு மாளிகை (the house of lac)
10. திரௌபதி சுயம்வரம்
11. இந்திரப்பிரஸ்தம் & மயன் சபை
12. சூதாட்டம் (the dice game)
13. திரௌபதி வஸ்திராபகரணம்
14. 12 வருட வனவாசம்
15. விராட பர்வம் (the year in disguise)
16. கிருஷ்ணர் தூது

## How to make each video (≈20 min of your time)

1. Ask Claude: *"write long episode N"*. You get `script.json` with chapters, scored hooks, a title,
   and a description.
2. Add one image per beat (`"image": "img/03.jpg"`). AI-generated or licensed art only, never
   screenshots from TV serials.
3. `py make_video.py longNN\script.json` → `longNN\out\video.mp4` + `chapters.txt`.
4. Ask *"cut this into shorts"* (`/yt-shorts`) for the week's daily Shorts.
5. You upload. Nothing here publishes on its own.

## Track every Sunday (YouTube Studio)

- Long-video watch hours this week (target: 470+ = 67/day)
- Average view duration on each long video (target: 35%+)
- Which Short sent the most viewers to a long video. Make more Shorts like it.
