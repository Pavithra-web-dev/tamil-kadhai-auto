"""write_ta.py - keeps the Tamil channel's queue full with the free Gemini API (no Claude token needed).

Weekly pattern (owner approved 20 Dec 2026, see guide/MONTH-PLAN.md "Growth plan"):
  Mon  proven-deity long, 8-10 min          (guide/topics-ta.json "mon")
  Wed  next Garuda Puranam part, 12-16 min  ("wed")
  Fri  untold temple story, 18-22 min       ("fri")
  every day  a standalone "...ஏன்?" Short that links the newest long live on/before that day.
Writes only empty days, up to AHEAD days ahead. Never touches existing jobs.
Each job = jobs/<kind>-<MMDD>-<slug>/{meta.json, script.json} (same format as before).
"""
import datetime, glob, json, os, re, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS = os.environ.get("JOBS_DIR") or os.path.join(ROOT, "jobs")
DONE = os.path.join(ROOT, "done")
TOPICS = os.path.join(ROOT, "guide", "topics-ta.json")
USED = os.path.join(ROOT, "state", "topics-ta-used.json")
EPISODES = os.path.join(ROOT, "guide", "episodes.json")
AHEAD = int(os.environ.get("AHEAD_DAYS", "8"))
MAX_NEW = int(os.environ.get("MAX_NEW", "6"))
ONLY = os.environ.get("ONLY_DATES", "").split()   # write just these dates
TEST = bool(os.environ.get("JOBS_DIR"))            # local test: no state or episode updates
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
MODELS = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.5-flash", "gemini-flash-latest",
          "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]
SLOTS = {0: "mon", 2: "wed", 4: "fri"}
# (min, max) Tamil words; script targets sit in the middle
WORDS = {"mon": (850, 1250), "wed": (1250, 1900), "fri": (1750, 2500), "short": (100, 200)}

STYLE = """
You write for the Tamil YouTube channel "Tamil kadhaaiiii" (@tamil_kadhaii): Hindu mythology, epics,
Puranas and temple legends, told in Tamil. Faceless channel: AI paintings + AI narrator voice.

LANGUAGE: simple SPOKEN Tamil, as a grandmother tells a story at night ("அந்த ராத்திரி...", "நீங்க யோசிச்சு பாருங்க").
Short sentences. Quote dialogue directly. Explain a Sanskrit name the first time in a few Tamil words.
Never use: "guys", "friends", "welcome back", channel intro, "like/subscribe பண்ணுங்க", "இந்த வீடியோவில" in the first 20 seconds.
Retell the source faithfully. Never claim mythology is literal history or invent miracles, numbers or scenes;
when versions differ say "ஒரு மரபுப்படி...". Respectful to every god and tradition.

HOOK (most important - viewers leave in the first 30 seconds): beat 0 and 1 open INSIDE the most dramatic
moment or ask the burning question, then promise the answer ("கடைசி வரைக்கும் பாருங்க, ஏன்னு தெரியும்").
No greeting. A small reveal or cliffhanger every 60-90 seconds; end each chapter on a question.
End with a one-line meaning of the story and ONE question for the comments.

YOUTUBE SAFETY (monetization): original, family friendly, advertiser friendly. Violence only implied,
no blood/gore, no nudity, no horror. No medical or money promises.

PICTURES: every beat has "screen" in ENGLISH: one painting description, 20-40 words: who, action, emotion,
setting, light, camera angle. Give each recurring character the SAME look in brackets every time, e.g.
"Murugan (young, radiant, golden crown, holding the Vel, peacock beside him)". Do not write style words.
Gods are dignified and beautiful. Beat 0 of a long video is the THUMBNAIL picture: ONE character close-up,
strong emotion, bright rim light, dark empty area at the lower left.
"mood" per beat: one of calm, suspense, reveal, action, sad, divine, battle.
"""

SPEC = {
    "mon": "FORMAT: long video 8-10 minutes = 950-1,150 Tamil words, 75-95 beats (about 12 words each), 5-6 chapters.",
    "wed": "FORMAT: long video 12-16 minutes = 1,400-1,750 Tamil words, 110-140 beats (about 12 words each), 7-8 chapters. "
           "It is one part of the channel's Garuda Puranam series: say the part number once near the start, "
           "and in the last beats tease next week's part without naming a date.",
    "fri": "FORMAT: long video 18-22 minutes = 1,950-2,350 Tamil words, 155-190 beats (about 12 words each), 8-10 chapters. "
           "An 'untold temple story': how this famous temple began (sthala puranam), its mysteries and customs, "
           "why devotees go there. Make clear which parts are legend and which are history.",
    "short": "FORMAT: YouTube Short 45-70 seconds = 120-180 Tamil words, 10-14 beats, 1 sentence each, no chapters. "
             "ONE standalone mystery: '<famous character/temple> ஏன் ...?' answered inside the Short. Beat 0 is the question. "
             "It must make sense to someone who never saw the channel. Never say 'Part'. "
             "The last beat says the full story is in the long video (\"முழு கதை channel-ல இருக்கு\").",
}

OUTPUT = """Return ONLY JSON:
{"meta": {"title": "<Tamil question or secret angle + max 2 emojis, then ' | ' + 3-5 English search words, max 95 chars>",
          "description": "<2-4 Tamil sentences with the key names + the source text; for a long video then {chapters} on its own line; then one Tamil comment question; then 5-7 hashtags>",
          "tags": ["<8-12 search phrases in English letters that Tamil viewers type, e.g. 'garuda puranam tamil'>"],
          "thumb_text": "<long only: 2 SHORT Tamil lines joined by \\n - a PROMISE or a MYSTERY, max 2-3 words per line, NOT a copy of the title, e.g. 'யாரும் உள்ளே\\nபோக முடியாது!' or 'இதை கேட்டாலே\\nபாவம் தீரும்'>",
          "series": "<Tamil series label, e.g. 'கருட புராணம்' or 'முருகன் கதைகள் • பழனி'>",
          "topic_en": "<one English line: what this episode covers>"},
 "beats": [{"text": "<Tamil>", "mood": "...", "screen": "<English>", "chapter": "<Tamil chapter title, only on the first beat of a chapter>"}]}"""


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8-sig"))
    except Exception:
        return d


def gemini(prompt):
    key = (os.environ.get("GEMINI_API_KEY") or "").strip().lstrip("\ufeff")
    if not key:
        sys.exit("GEMINI_API_KEY missing")
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json", "temperature": 0.9,
                                            "maxOutputTokens": 60000}}).encode()
    last = None
    for model in MODELS:
        for attempt in range(3):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
            try:
                r = urllib.request.urlopen(urllib.request.Request(
                    url, body, {"Content-Type": "application/json"}), timeout=600)
                d = json.load(r)
                text = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
                return json.loads(text)
            except urllib.error.HTTPError as e:
                last = f"{model} HTTP {e.code}"
                if e.code in (404, 429):   # missing model or daily quota used: next model
                    break
                time.sleep(20 * (attempt + 1))
            except Exception as e:
                last = f"{model} {type(e).__name__}: {str(e)[:120]}"
                time.sleep(10)
    raise RuntimeError(f"Gemini failed: {last}")


def check(job, slot):
    beats = job.get("beats") or []
    words = sum(len(b.get("text", "").split()) for b in beats)
    lo, hi = WORDS[slot]
    if not (lo <= words <= hi):
        return f"{words} words (want {lo}-{hi})"
    if any(not b.get("text") or not b.get("screen") for b in beats):
        return "a beat is missing text or screen"
    if not re.search(r"[\u0B80-\u0BFF]", " ".join(b["text"] for b in beats)):
        return "not Tamil"
    m = job.get("meta") or {}
    if not m.get("title") or len(m["title"]) > 100:
        return "bad title"
    if slot != "short":
        if not beats[0].get("chapter"):
            return "beat 0 has no chapter"
        if not (m.get("thumb_text") or "").strip():
            return "no thumb_text"
    return None


def jobs_by_date():
    """date -> {kind: folder} for everything queued or published."""
    out = {}
    for p in glob.glob(os.path.join(JOBS, "*", "meta.json")) + glob.glob(os.path.join(DONE, "*", "meta.json")):
        m = load(p, {})
        if m.get("date"):
            kind = os.path.basename(os.path.dirname(p)).split("-")[0]
            out.setdefault(m["date"], {})[kind] = (os.path.basename(os.path.dirname(p)), m)
    return out


def newest_long(have, day):
    """The latest long (not compilation) dated on or before `day` - the Short links to it."""
    for i in range(0, 30):
        d = (day - datetime.timedelta(days=i)).isoformat()
        for kind in ("long", "long01", "long02"):
            if kind in have.get(d, {}):
                return have[d][kind]
    return None


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return "-".join(s.split("-")[:4])[:36] or "story"


def write(folder, meta, script):
    os.makedirs(folder, exist_ok=True)
    json.dump(meta, open(os.path.join(folder, "meta.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    json.dump(script, open(os.path.join(folder, "script.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)


CHAPTERS = {"mon": (6, 180), "wed": (8, 200), "fri": (9, 235)}   # chapters, Tamil words per chapter


def make_long(slot, day, topic):
    """Long videos in parts: Gemini writes ~1,000 words per answer, so first a chapter plan,
    then three chapters at a time, then join. Reaches the 8-22 minute lengths reliably."""
    n, per = CHAPTERS[slot]
    plan_prompt = (f"{STYLE}\n{SPEC[slot]}\n\nSTORY: {topic}\n\nFirst make ONLY the plan. Return JSON: "
                   f'{{"meta": <the meta object described below>, "chapters": [{n} items of '
                   f'{{"title": "<Tamil chapter title>", "covers": "<English: exactly what happens in this chapter, '
                   f'which source, and the cliffhanger it ends on>"}}]}}. Chapter 1 opens inside the most dramatic '
                   f"moment (the hook).\n\n" + OUTPUT.split('"beats"')[0].rstrip().rstrip(",")
                   .replace("Return ONLY JSON:", "The meta object looks like this (put it inside your JSON):") + "}")
    plan = gemini(plan_prompt)
    chapters = plan.get("chapters") or []
    if len(chapters) < n - 1 or not plan.get("meta"):
        raise RuntimeError("bad chapter plan")
    beats = []
    outline = "\n".join(f"{i + 1}. {c.get('title')}: {c.get('covers')}" for i, c in enumerate(chapters))
    for start in range(0, len(chapters), 3):
        part = chapters[start:start + 3]
        want = per * len(part)
        prompt = (f"{STYLE}\n\nSTORY: {topic}\n\nFULL CHAPTER PLAN:\n{outline}\n\n"
                  + (f"The story so far ends with: \"{beats[-1]['text']}\"\n\n" if beats else "")
                  + f"Write ONLY chapters {start + 1}-{start + len(part)}, in full: about {per} Tamil words EACH "
                  f"(total {want - 20}-{want + 60} words), 1-2 short sentences per beat (about 12 words). "
                  + ("Beat 0 is the hook and the thumbnail picture. " if start == 0 else "")
                  + ("This is the END of the video: close with the meaning and one comment question. "
                     if start + 3 >= len(chapters) else "Do not end the video; end on a cliffhanger. ")
                  + 'Put "chapter": "<that chapter\'s Tamil title>" on the first beat of each chapter. '
                  'Return ONLY JSON: {"beats": [{"text": "<Tamil>", "mood": "...", "screen": "<English>", "chapter": "..."}]}')
        got = None
        for attempt in range(3):
            got = (gemini(prompt) or {}).get("beats") or []
            words = sum(len(b.get("text", "").split()) for b in got)
            if words >= 0.8 * want:
                break
            prompt += f"\n\nYOUR LAST ANSWER HAD ONLY {words} WORDS. Write about {want} words."
        beats += got
    return {"meta": plan["meta"], "beats": beats}


def make(slot, day, topic, link=None):
    if slot != "short":
        err = None
        for attempt in range(2):
            try:
                job = make_long(slot, day, topic)
                err = check(job, slot)
            except Exception as e:
                err = str(e)
            if not err:
                return job, None
            print(f"  {slot} {day} try {attempt + 1}: {err}")
        return None, err
    prompt = f"{STYLE}\n{SPEC[slot]}\n\nSTORY: {topic}\n"
    if link:
        prompt += (f"\nThis Short is a doorway to the long video \"{link[1].get('title')}\". Pick ONE surprising "
                   f"'why' moment from that story (not the same question as its title).\n")
    prompt += "\n" + OUTPUT
    job, err = None, None
    for attempt in range(3):
        try:
            job = gemini(prompt)
            err = check(job, slot)
        except Exception as e:
            err = str(e)
        if not err:
            return job, None
        print(f"  {slot} {day} try {attempt + 1}: {err}")
        if "words" in (err or ""):
            prompt += f"\n\nYOUR LAST ANSWER HAD {err}. Write the full length this time."
    return None, err


def main():
    topics = load(TOPICS, {})
    used = load(USED, {"mon": [], "wed": [], "fri": []})
    episodes = load(EPISODES, [])
    have = jobs_by_date()
    today = datetime.datetime.now(IST).date()
    made = 0
    days = [datetime.date.fromisoformat(d) for d in ONLY] if ONLY else \
           [today + datetime.timedelta(days=i) for i in range(1, AHEAD + 1)]
    for day in days:
        iso = day.isoformat()
        need = []
        slot = SLOTS.get(day.weekday())
        if slot and not ({"long", "long01", "long02", "comp"} & set(have.get(iso, {}))):
            need.append(slot)
        if not ({"short", "comp"} & set(have.get(iso, {}))):
            need.append("short")
        for kind in need:   # long first, so the same day's Short can link it
            if made >= MAX_NEW:
                print(f"made {made}; the rest next run")
                return
            link = None
            if kind == "short":
                link = newest_long(have, day)
                if not link:
                    print(f"SKIPPED short {iso}: no long video to link yet")
                    continue
                topic = f"{link[1].get('title')} - {link[1].get('description', '')[:600]}"
            else:
                pool = [t for t in topics.get(kind, []) if t not in used.get(kind, [])]
                if not pool:
                    print(f"no unused '{kind}' topics left - add more to guide/topics-ta.json")
                    continue
                topic = pool[0]
            job, err = make(kind, iso, topic, link)
            if err:
                print(f"SKIPPED {kind} {iso}: {err}")
                continue
            m = job["meta"]
            long_ = kind != "short"
            desc = m.get("description", "")
            if long_ and "{chapters}" not in desc:
                desc = desc.rstrip() + "\n\n{chapters}"
            if not long_:
                desc = desc.rstrip() + f"\n\n▶ முழு கதை (full video): {{link:{link[0]}}}"
            meta = {"date": iso, "title": m["title"].strip(), "description": desc,
                    "tags": [t for t in m.get("tags", []) if isinstance(t, str)][:12],
                    "privacy": "public", "category": "24", "made_for_kids": False}
            if long_:
                meta["thumb_text"] = m["thumb_text"].replace("\\n", "\n").strip()
                meta["thumb_beat"] = 0
            script = {"format": "long" if long_ else "short", "series": m.get("series") or "Tamil kadhaaiiii",
                      "voice": "ta-IN-ValluvarNeural", "rate": "+4%" if long_ else "+10%", "pitch": "+0Hz",
                      "captions": "none" if long_ else "words",
                      "beats": [{k: v for k, v in b.items() if k in ("text", "mood", "screen", "chapter")}
                                for b in job["beats"]]}
            name = f"{'long' if long_ else 'short'}-{day:%m%d}-{slugify(m.get('topic_en') or m['title'])}"
            write(os.path.join(JOBS, name), meta, script)
            have.setdefault(iso, {})["long" if long_ else "short"] = (name, meta)
            if long_ and not TEST:
                used.setdefault(kind, []).append(topic)
                os.makedirs(os.path.dirname(USED), exist_ok=True)
                json.dump(used, open(USED, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
            if not TEST:
                episodes.append({"slug": name, "kind": "long" if long_ else "short", "date": iso,
                                 "series": script["series"], "topic": m.get("topic_en", "")})
                with open(EPISODES, "w", encoding="utf-8", newline="\n") as f:   # one episode per line
                    f.write("[\n" + ",\n".join(" " + json.dumps(e, ensure_ascii=False) for e in episodes) + "\n]\n")
            made += 1
            words = sum(len(b["text"].split()) for b in script["beats"])
            print(f"wrote {name}: {meta['title']} ({words} words, {len(script['beats'])} beats)")
            time.sleep(6)
    print(f"done, {made} new jobs")


if __name__ == "__main__":
    main()
