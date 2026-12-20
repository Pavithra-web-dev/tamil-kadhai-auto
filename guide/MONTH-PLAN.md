# Month plan: Dec 7, 2026 – Jan 10, 2027 (revised 2026-12-05 from channel data)

Plan ends: 2027-01-10

## Watch-time plan (added 2026-12-12 - overrides older lines below)
Data 2026-12-10: 17.8 of 4,000 long-video hours, ~4 h/week; Shorts ~4,250 views/week. Goal checkpoint:
**50+ long-video hours per week by 2027-01-31.**
1. **New long videos are 8–10 min** (900–1,100 Tamil words, 5–6 chapters). Jobs already written stay as they are.
2. **Topics:** prefer deities/avatars our Shorts proved (Parashurama, Vamana, Narasimha, Murugan, Hanuman,
   Ayyappan, Shiva, Krishna). When replacing a future topic, pick from these.
3. **Every Short links to a long video:** the 2nd line of every Short's description is
   `முழு கதை 👉 {link:<long job folder>}` pointing to the related (or newest) long video that goes live
   on or before the Short's date. Shorts drive 1,000x more views than longs - send them to the long ones.
4. **Weekly 1-hour compilation on Sundays** (60-min devotional "listen while working/sleeping" videos):
   queued: Dec 20 Margazhi devotional, Jan 3 Mahabharatham, Jan 10 Dasavatharam full.

## Why this plan changed (read first)
Channel data on 2026-12-05 (47 videos):
- **What worked:** devotional deity stories. Parashurama (20.6K views), Vamana (17.6K), Shiva-Sati (6.1K),
  Krishna (6.4K), Rama Setu (5.1K), Lakshmi-Narayanan (3.8K). The Vishnu avatar series is the
  channel's best format by far.
- **What failed:** 20–26 min long videos. Shakuni (26 min) has 171 views; Amba 12, Garuda 22. The
  long videos had no custom thumbnails (fixed now: the Action makes one from `thumb_text`), and
  some had no pictures (blocked now).
- **Shorts that work:** "[character] ஏன் ...?" questions get 300–1,700 views each and bring in
  subscribers. The channel has 2,410 subs (YPP needs 1,000 ✅). It needs **4,000 watch hours**,
  and only long videos count, so Shorts must send people to long videos.

So, from now on:
1. **Long videos are 12–15 min** (1,200–1,600 Tamil words, 6–8 chapters), not 20–25. They are
   finished more often, are suggested more, and render twice as fast with more pictures per minute.
2. **A Short every day.** On Mon/Wed/Fri the Short goes out with the long video and links it.
3. **Topics move to devotional deity stories**: Dasavatharam, Ayyappan (Sabarimala season),
   Margazhi (Andal, Vaikunta Ekadasi), Hanuman, Murugan, Shiva. Mahabharatham and Garuda come
   up less often.
4. **Every long video gets `thumb_text`** in meta.json: 2–3 big Tamil words that do NOT repeat
   the title (e.g. title "ஐயப்பன் பிறப்பு முழு கதை", thumb "மோகினி மகன்?"). Use `\n` for two lines.
   Optional `thumb_beat`: the beat index with the strongest picture (a face, a god, fire); default 0.
   Write beat 0's `screen` as a thumbnail scene: one deity or character, close-up, strong emotion,
   bright rim light, darker empty area at the lower left for the text.

**Festival dates are unverified.** Before writing a festival video, check this year's date with a
web search if available (Margazhi starts ~Dec 16; Vaikunta Ekadasi ~Dec 20; Arudra Darshan ~Dec 24;
Hanuman Jayanthi (Tamil) ~early Jan; Makaravilakku Jan 14). A festival video must be published
1–3 days BEFORE the festival. If the date differs, swap it with the nearest earlier long-video day.

Each Short links the long video in its row via `{link:<that job's folder>}`. If none is listed,
link the long video published the same day.

## Extra Shorts for the current week (the long videos are already written)
| Date | Short | Links to |
|---|---|---|
| Mon Dec 7 | யமன் ஏன் எருமை மீது வருகிறார்? | long-1207-garuda-28-narakas |
| Wed Dec 9 | திருதராஷ்டிரன் ஏன் குருடனாக பிறந்தான்? | long-1209-dhritarashtra-blind-birth |
| Fri Dec 11 | நடராஜர் ஏன் ஒரு காலை தூக்கி ஆடுகிறார்? | long-1211-nataraja-chidambaram |

## Dec 14 – Jan 10
| Date | Long (12–15 min) | Short (every day) |
|---|---|---|
| Mon Dec 14 | ஐயப்பன் பிறப்பு முழு கதை (Mohini and Shiva, Mahishi, the Pandalam king finds the baby) | ஐயப்பன் ஏன் பிரம்மச்சாரியாக இருக்கிறார்? |
| Tue Dec 15 | | சபரிமலை 18 படிகளின் ரகசியம் என்ன? (link Dec 14) |
| Wed Dec 16 | மார்கழி: ஆண்டாள் முழு கதை (Kodhai, Periyazhwar, Srivilliputhur to Srirangam) | ஆண்டாள் ஏன் பெருமாளின் மாலையை முதலில் அணிந்தாள்? |
| Thu Dec 17 | | கிருஷ்ணர் ஏன் "மாதங்களில் நான் மார்கழி" என்றார்? (link Dec 16) |
| Fri Dec 18 | வைகுண்ட ஏகாதசி கதை (Muran, Ekadasi Devi, why the Sorgavasal opens) - check date | சொர்க்கவாசல் ஏன் ஏகாதசி அன்று மட்டும் திறக்கிறது? |
| Sat Dec 19 | | ஏகாதசி அன்று ஏன் விரதம் இருக்கிறார்கள்? (link Dec 18) |
| Sun Dec 20 | | வாமனர் ஏன் மூன்றடி மண் மட்டும் கேட்டார்? (link Dec 18) |
| Mon Dec 21 | தசாவதாரம் Part 1: மத்ஸ்ய, கூர்ம, வராக அவதாரம் முழு கதை | விஷ்ணு ஏன் மீனாக அவதரித்தார்? |
| Tue Dec 22 | | பாற்கடல் கடைந்தபோது சிவன் ஏன் விஷம் குடித்தார்? (link Dec 21) |
| Wed Dec 23 | கருட புராணம் Part 3: யமனின் சபை, சித்ரகுப்தன் கணக்கு (swapped in 20 Dec: Garuda Puranam is the niche's biggest outlier) | ஆன்மா ஏன் வைதரணி நதியை கடக்க வேண்டும்? |
| Thu Dec 24 | | திருவாதிரை அன்று ஏன் களி? (Sendanar's story; link long-1211-nataraja-chidambaram) - check Arudra date |
| Fri Dec 25 | அறுபடை வீடு முழு கதை: முருகனின் 6 வீடுகள் எப்படி தோன்றின? | முருகன் ஏன் மயிலை வாகனமாக கொண்டார்? |
| Sat Dec 26 | | அனுமன் வாலில் வைத்த தீ ஏன் அவரை சுடவில்லை? (link Dec 25) |
| Sun Dec 27 | | பரசுராமர் ஏன் தன் தாயையே கொன்றார்? (link Dec 21) |
| Mon Dec 28 | தசாவதாரம் Part 2: நரசிம்மர், வாமனர், பரசுராமர் முழு கதை | நரசிம்மர் ஏன் வாசற்படியில் வைத்து கொன்றார்? |
| Tue Dec 29 | | பிரகலாதன் ஏன் பயப்படவில்லை? (link Dec 28) |
| Wed Dec 30 | கர்ணனின் பிறப்பு ரகசியம் (Kunti's mantra, Surya, the river basket) | குந்தி ஏன் குழந்தை கர்ணனை ஆற்றில் விட்டாள்? |
| Thu Dec 31 | | கர்ணன் ஏன் துரியோதனனை கடைசி வரை விடவில்லை? (link Dec 30) |
| Fri Jan 1 | அனுமன் பிறப்பு முழு கதை (Anjana, Vayu, the leap for the sun) - check Hanuman Jayanthi | அனுமன் ஏன் தன் சக்தியை மறந்தார்? |
| Sat Jan 2 | | அனுமன் ஏன் சூரியனை பழம் என்று நினைத்தார்? (link Jan 1) |
| Sun Jan 3 | | ராமர் பாலம் கட்டியபோது அணில் செய்தது என்ன? (link Jan 1) |
| Mon Jan 4 | தசாவதாரம் Part 3: ராமர், பலராமர், கிருஷ்ணர், கல்கி | கல்கி அவதாரம் எப்போது வரும்? |
| Tue Jan 5 | | கிருஷ்ணர் ஏன் நீல நிறத்தில் இருக்கிறார்? (link Jan 4) |
| Wed Jan 6 | காந்தாரி முழு கதை (the blindfold, 100 sons, the curse on Krishna) - swapped from Dec 23 | காந்தாரி ஏன் கண்ணை கட்டிக்கொண்டாள்? |
| Thu Jan 7 | | சித்ரகுப்தன் யார்? எப்படி கணக்கு எழுதுகிறார்? (link Jan 6) |
| Fri Jan 8 | மகரஜோதி: ஐயப்பன் சபரிமலையில் அமர்ந்த கதை (before Jan 14) | மகரஜோதி ஏன் பொன்னம்பலமேட்டில் தெரிகிறது? |
| Sat Jan 9 | | பிரம்மாவுக்கு ஏன் கோவில் இல்லை? (the thazhampoo lie; link long-1211-nataraja-chidambaram) |
| Sun Jan 10 | | ஐயப்ப பக்தர்கள் ஏன் 41 நாள் விரதம் இருக்கிறார்கள்? (link Jan 8) |

Compilations are already queued (jobs/comp-1220, comp-0103 now uses Shakuni instead of Gandhari, comp-0110) - do not write more this month.
If GitHub minutes run short, drop the weekend Shorts first, never a long video.

## Growth plan from 11 Jan 2027 (owner approved 20 Dec 2026) - use this for the next month plan

Data behind it (checked 20 Dec): our best long is the 21-min "Untold Story of Chidambaram Nataraja"
(32 watch h, 35% watched); in the niche the biggest outliers are Kathai Thooral's Garuda Puranam
parts (2.4M / 438K / 168K views, 14-16 min) and temple-mystery videos ("why can't anyone enter
this temple?"). Goal: ~170 long-video watch hours a week to reach 4,000 h by end of May 2027.

Every week (Tamil):
- **Mon:** a proven-deity long (Vishnu avatars, Murugan, Hanuman, Ayyappan, Shiva), 8-10 min.
- **Wed:** **Garuda Puranam** - the next part every week, 12-16 min.
- **Fri:** **untold temple story**, 18-22 min (1,900-2,300 words, 8-10 chapters): how a famous Tamil
  temple began and its mysteries, told from the sthala puranam (e.g. Thiruvannamalai, Madurai
  Meenakshi, Palani, Thiruchendur, Srirangam, Rameswaram, Kanchi Kamakshi, Sabarimala,
  Karuppasamy/Azhagar Kovil). Title: "<temple> ... ரகசியம் / Untold Story of <temple>".
- **Daily Short:** standalone "<famous character/temple> ஏன் ...?" mystery that links the newest long.
- Thumbnails: made in Adobe Express by the owner's Claude (saved as jobs/<job>/thumb.jpg); `thumb_text`
  should be a 2-line PROMISE or MYSTERY (e.g. "யாரும் உள்ளே\nபோக முடியாது!", "இதை கேட்டாலே\nபாவம் தீரும்").
- Checkpoint 31 Jan: under 100 long-video hours a week -> change approach (ask the owner first).
