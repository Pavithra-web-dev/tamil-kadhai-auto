"""Render an @withlovedigitally reel or story from a job file, in the cloud (no PC, no Claude).

    python ig-auto/render.py ig-auto/queue/2026-12-13-reel.json out/

Reel job: {"date", "kind": "reel", "type", "keyword", "hook": [line1, line2],
           "voice": "Tanglish script, hook first, CTA last",
           "scenes": [{"prompt": "photo description", "text": "SHORT ON-SCREEN WORDS", "at": "exact words of the voice where it starts"}, ...],
           "cta": "Comment GROW", "share": "Send this to a shop owner", "caption": "..."}
Story job: {"date", "kind": "story", "tag", "line1", "line2", "keyword", "body", "prompt"}

Viral template: hook text + punch zoom in the first second, each scene starts on the words named in its "at"
(long scenes are re-framed every ~1.6 s), whooshes, black-on-yellow captions, a CTA end card that loops back to the opening image.
Pictures are new for every job (Cloudflare FLUX); state/ig-used.json records every prompt used.
Writes <out>/video.mp4 (and cover.jpg).
"""
import base64, hashlib, json, math, os, random, re, subprocess, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USED = os.path.join(ROOT, "state", "ig-used.json")
W, H, FPS = 1080, 1920, 30
SEG = 1.6                     # seconds per cut
FONT = os.environ.get("IG_FONT", "Noto Sans")
TFONT = os.environ.get("IG_TAMIL_FONT", "Noto Sans Tamil")
PHOTO = ("Photorealistic candid stock photo, Chennai India, real people and real places, natural light, "
         "vibrant colours, shallow depth of field, vertical composition with the subject in the centre. "
         "No text, no letters, no logos, no watermark.")
TTS_MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
TTS_STYLE = ("Read aloud ONLY the script between <script> and </script>. Do not read these directions. "
             "Voice: a friendly young Chennai woman making a viral Instagram reel for small business owners, "
             "natural spoken Tamil mixed with English words, energetic, confident, quick pace, a smile in the "
             "voice, punchy first line, short pause after each point, not robotic, not formal.\n\n<script>\n")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"command failed: {' '.join(cmd[:6])}...\n{r.stderr[-1500:]}")
    return r.stdout


def seconds(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).strip())


# ---------- voice ----------
def tts(text, out_wav):
    key = os.environ.get("GEMINI_API_KEY", "").replace("\ufeff", "").strip()
    if key:
        body = {"contents": [{"parts": [{"text": TTS_STYLE + text + "\n</script>"}]}],
                "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                    "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": os.environ.get("IG_VOICE", "Aoede")}}}}}
        for model in TTS_MODELS:
            for attempt in range(3):
                req = urllib.request.Request(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    data=json.dumps(body).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"})
                try:
                    r = json.load(urllib.request.urlopen(req, timeout=300))
                    pcm = base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
                    secs = len(pcm) / 48000
                    if secs > len(text.split()) * 0.8 + 6:
                        print(f"voice {model}: {secs:.1f}s is too long (read the directions?), trying again")
                        continue
                    with wave.open(out_wav, "wb") as w:
                        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
                    print(f"voice: Gemini {model} {secs:.1f}s")
                    return
                except urllib.error.HTTPError as e:
                    print(f"voice {model}: HTTP {e.code}")
                    if e.code == 429 and attempt < 2:
                        time.sleep(30); continue
                    break
                except Exception as e:
                    print(f"voice {model}: {e}")
                    break
    # free fallback
    mp3 = out_wav[:-4] + ".mp3"
    run(["edge-tts", "--voice", "ta-IN-PallaviNeural", "--rate", "+8%", "--text", text, "--write-media", mp3])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ar", "24000", "-ac", "1", out_wav])
    print("voice: edge-tts fallback")


# ---------- pictures ----------
def used():
    try:
        return json.load(open(USED, encoding="utf-8"))
    except Exception:
        return {"prompts": []}


def flux(prompt, out):
    acct, token = (os.environ.get(k, "").replace("\ufeff", "").strip() for k in ("CF_ACCOUNT_ID", "CF_API_TOKEN"))
    if not acct or not token:
        return False
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    body = {"prompt": f"{prompt}. {PHOTO} Variation {random.randint(1, 99999)}.", "steps": 8}
    for i in range(3):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                         headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
            img = json.loads(urllib.request.urlopen(req, timeout=180).read()).get("result", {}).get("image")
            if img:
                open(out, "wb").write(base64.b64decode(img))
                return True
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:200]
            print(f"  flux HTTP {e.code} {msg}")
            if e.code in (400, 401, 403) or "4006" in msg:
                return False
        except Exception as e:
            print(f"  flux {e}")
        time.sleep(5 * (i + 1))
    return False


def pollinations(prompt, out):
    """Free FLUX images, no key (backup when Cloudflare's daily allowance is used up)."""
    q = urllib.parse.quote(f"{prompt}. {PHOTO}")
    url = (f"https://image.pollinations.ai/prompt/{q}?width=1080&height=1920&nologo=true&model=flux"
           f"&seed={random.randint(1, 999999)}")
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=180).read()
            if len(data) > 20000 and (data[:2] == b"\xff\xd8" or data[:4] == b"\x89PNG"):
                open(out, "wb").write(data)
                return True
            print(f"  pollinations: unexpected reply ({len(data)} bytes)")
        except Exception as e:
            print(f"  pollinations {e}")
        time.sleep(8 * (i + 1))
    return False


def pexels(prompt, out, seen):
    key = os.environ.get("PEXELS_API_KEY", "").replace("\ufeff", "").strip()
    if not key:
        return False
    q = urllib.parse.quote(" ".join(re.findall(r"[A-Za-z]+", prompt)[:6]))
    try:
        req = urllib.request.Request(f"https://api.pexels.com/v1/search?query={q}&orientation=portrait&per_page=40",
                                     headers={"Authorization": key})
        for p in json.load(urllib.request.urlopen(req, timeout=60)).get("photos", []):
            pid = f"pexels:{p['id']}"
            if pid in seen:
                continue
            open(out, "wb").write(urllib.request.urlopen(p["src"]["large2x"], timeout=120).read())
            seen.add(pid)
            return pid
    except Exception as e:
        print(f"  pexels {e}")
    return False


def pictures(prompts, workdir):
    """One picture per prompt, in order. If any is missing, stop: a gap would put labels on the wrong scene.
    Finished pictures stay in workdir, so the next try only makes the missing ones."""
    state = used()
    seen = set(state.get("prompts", [])) | set(state.get("ids", []))
    files, missing = [], []
    for i, p in enumerate(prompts):
        f = os.path.join(workdir, f"img-{hashlib.sha1(p.encode()).hexdigest()[:12]}.jpg")
        if os.path.exists(f) and os.path.getsize(f) > 10000:
            files.append(f)
            print(f"picture {i + 1}/{len(prompts)}: ok (made earlier)")
            continue
        ok = flux(p, f) or pollinations(p, f)
        if not ok:
            ok = pexels(p, f, seen)
            if ok:
                state.setdefault("ids", []).append(ok)
        if ok:
            files.append(f)
            if p not in state.setdefault("prompts", []):
                state["prompts"].append(p)
        else:
            missing.append(i + 1)
        print(f"picture {i + 1}/{len(prompts)}: {'ok' if ok else 'FAILED'}")
    os.makedirs(os.path.dirname(USED), exist_ok=True)
    json.dump(state, open(USED, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    if missing:
        sys.exit(f"pictures missing for scene(s) {missing} (daily image limit?) - nothing posted, the job stays queued")
    return files


# ---------- voice timing ----------
def weight(text):
    """Rough speaking length: a Tamil letter is about a syllable, its vowel signs add little."""
    w = 0.0
    for ch in text:
        if "\u0b80" <= ch <= "\u0bff":
            w += 0.3 if unicodedata.category(ch).startswith("M") else 1.7
        elif ch.isalnum():
            w += 1.0
    return w


def pauses(path):
    """(start, end) of every pause of 0.18 s or more."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-35dB:d=0.18", "-f", "null", "-"],
                       capture_output=True, text=True)
    out = []
    for kind, t in re.findall(r"silence_(start|end): (-?[\d.]+)", r.stderr):
        if kind == "start":
            out.append([max(0.0, float(t)), None])
        elif out:
            out[-1][1] = float(t)
    return [(a, b) for a, b in out if b is not None]


def align(text, path):
    """Return f(character index) -> second in the voice file. Sentence ends are matched to real pauses."""
    total = seconds(path)
    gaps = pauses(path)
    t0 = gaps[0][1] if gaps and gaps[0][0] < 0.05 else 0.0
    t1 = gaps[-1][0] if gaps and gaps[-1][1] > total - 0.05 else total
    gaps = [g for g in gaps if g[0] > t0 + 0.1 and g[1] < t1 - 0.1]

    def voiced(a, b):
        return max(0.01, b - a - sum(max(0, min(b, y) - max(a, x)) for x, y in gaps))

    # sentence starts, then commas are left to interpolation
    marks = [0] + [m.end() for m in re.finditer(r"[.!?]+\s+", text) if text[m.end():].strip()] + [len(text)]
    rate = voiced(t0, t1) / max(1.0, weight(text))
    ends = [(t0, t0)] + gaps + [(t1, t1)]
    last_m, last_g = len(marks) - 1, len(ends) - 1
    best = {(0, 0): (0.0, None)}
    for m in range(1, last_m + 1):
        for g in range(1, last_g + 1):
            if (m == last_m) != (g == last_g):
                continue
            for pm in range(max(0, m - 3), m):       # a sentence end without a pause may be skipped
                want = weight(text[marks[pm]:marks[m]]) * rate
                for pg in range(0, g):
                    if (pm, pg) not in best:
                        continue
                    have = voiced(ends[pg][1], ends[g][0])
                    cost = (best[(pm, pg)][0] + (have - want) ** 2 / (want + 0.3) + 0.5 * (m - pm - 1)
                            - 0.6 * min(0.7, ends[g][1] - ends[g][0]))
                    if (m, g) not in best or cost < best[(m, g)][0]:
                        best[(m, g)] = (cost, (pm, pg))
    path_, node = [], (last_m, last_g)
    while node and node in best:
        path_.append(node); node = best[node][1]
    if not path_ or path_[-1] != (0, 0):
        path_ = [(last_m, last_g), (0, 0)]
    path_.reverse()

    def at(pos):
        for (m0, g0), (m1, g1) in zip(path_, path_[1:]):
            if pos < marks[m1] or m1 == last_m:
                a, b = ends[g0][1], ends[g1][0]
                part = weight(text[marks[m0]:pos]) / max(1.0, weight(text[marks[m0]:marks[m1]]))
                left, t = voiced(a, b) * min(1.0, part), a      # walk the spoken time, stepping over pauses
                for x, y in [g for g in gaps if g[0] >= a and g[1] <= b]:
                    if left < x - t:
                        break
                    left -= x - t; t = y
                return min(b, t + left)
        return t1
    return at


def scene_starts(scenes, text, at, body):
    """Second at which every scene starts. Scenes without a usable "at" are spread between their neighbours."""
    pos, starts = 0, [0.0] + [None] * (len(scenes) - 1)
    for i, s in enumerate(scenes):
        if i == 0 or not s.get("at"):
            continue
        k = text.find(s["at"], pos)
        if k < 0:
            print(f"  scene {i + 1}: words {s['at']!r} not found in order in the voice, spacing it evenly")
            continue
        starts[i], pos = 0.15 + at(k) - 0.08, k + 1
    marks = [i for i, t in enumerate(starts) if t is not None] + [len(starts)]
    full = starts + [body]
    for a, b in zip(marks, marks[1:]):
        for i in range(a + 1, b):
            full[i] = full[a] + (full[b] - full[a]) * (i - a) / (b - a)
    for i in range(1, len(scenes)):                       # never shorter than 0.6 s
        full[i] = max(full[i], full[i - 1] + 0.6)
    for i in range(len(scenes) - 1, 0, -1):
        full[i] = min(full[i], full[i + 1] - 0.6)
    return full


# ---------- video ----------
def clip(img, out, dur, variant, flash, punch=False):
    """One cut: fill 9:16, pan position by variant, slow zoom (fast punch for the hook)."""
    n = max(1, round(dur * FPS))
    fx = (0.0, 0.5, 1.0)[variant % 3]
    zin = variant % 2 == 0
    z = (f"if(lt(on,8),1.35-0.35*on/8,1.0+0.04*(on-8)/{n})" if punch else
         (f"1.0+0.10*on/{n}" if zin else f"1.10-0.10*on/{n}"))
    vf = (f"scale=w='if(gt(a,1350/2400),-2,1350)':h='if(gt(a,1350/2400),2400,-2)',"
          f"crop=1350:2400:x='(iw-1350)*{fx}':y='(ih-2400)/2',setsar=1,"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
          f"eq=saturation=1.12:contrast=1.06")
    if flash:
        vf += ",fade=t=in:st=0:d=0.12:color=white"
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", img,
         "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out])


def ass_time(t):
    t = max(0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def esc(s):
    return s.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ")


def chunks(text, at, vdur):
    """Captions of up to 5 words, each with the time it is spoken."""
    parts = []
    for sent in re.finditer(r"\S.*?(?:[.!?]+(?=\s|$)|$)", text, re.S):
        words = list(re.finditer(r"\S+", sent.group()))
        for k in range(0, len(words), 5):
            w = words[k:k + 5]
            parts.append((sent.start() + w[0].start(), " ".join(x.group() for x in w)))
    starts = [0.15 + at(p) for p, _ in parts] + [0.15 + vdur]
    return [(starts[i], max(starts[i] + 0.2, starts[i + 1]), t) for i, (_, t) in enumerate(parts)]


HEAD = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook1,{FONT},104,&H00F6FBFA,&H00F6FBFA,&H00111111,&H96000000,-1,0,0,0,100,100,-2,0,1,7,4,8,70,70,300,1
Style: Hook2,{FONT},150,&H000AD6FF,&H000AD6FF,&H00111111,&H96000000,-1,0,0,0,100,100,-4,0,1,9,5,8,60,60,430,1
Style: Tag,{FONT},44,&H00111111,&H00111111,&H000AD6FF,&H000AD6FF,-1,0,0,0,100,100,0,0,3,14,0,8,70,70,210,1
Style: Text,{FONT},84,&H00111111,&H00111111,&H000AD6FF,&H000AD6FF,-1,0,0,0,100,100,-1,0,3,18,0,8,80,80,260,1
Style: Cap,{TFONT},60,&H00111111,&H00111111,&H000AD6FF,&H000AD6FF,-1,0,0,0,100,100,0,0,3,14,0,2,90,90,520,1
Style: Cta1,{FONT},120,&H00F6FBFA,&H00F6FBFA,&H00111111,&H96000000,-1,0,0,0,100,100,-3,0,1,7,4,5,60,60,0,1
Style: Cta2,{FONT},190,&H000AD6FF,&H000AD6FF,&H00111111,&H00111111,-1,0,0,0,100,100,-6,0,3,30,0,5,60,60,0,1
Style: Share,{FONT},58,&H00111111,&H00111111,&H00F6FBFA,&H00F6FBFA,-1,0,0,0,100,100,0,0,3,16,0,5,90,90,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ev(a, b, style, text, extra=""):
    return f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{style},,0,0,0,,{extra}{esc(text)}\n"


def whoosh(path):
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anoisesrc=d=0.35:c=pink:a=0.6",
         "-af", "highpass=f=600,lowpass=f=6000,afade=t=in:d=0.12,afade=t=out:st=0.12:d=0.23,volume=0.55", "-ar", "44100", path])


def pop(path):
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=180:d=0.25",
         "-af", "afade=t=out:st=0.02:d=0.23,volume=1.6", "-ar", "44100", path])


def mix(voice, cuts, total, work, out):
    w, p = os.path.join(work, "whoosh.wav"), os.path.join(work, "pop.wav")
    whoosh(w); pop(p)
    inputs = ["-i", voice, "-i", p] + sum([["-i", w] for _ in cuts], [])
    parts = ["[0:a]aresample=44100,adelay=150|150,apad[v]", "[1:a]adelay=0|0[p]"]
    for k, t in enumerate(cuts):
        ms = int(t * 1000)
        parts.append(f"[{k + 2}:a]adelay={ms}|{ms}[w{k}]")
    labels = "[v][p]" + "".join(f"[w{k}]" for k in range(len(cuts)))
    parts.append(f"{labels}amix=inputs={len(cuts) + 2}:normalize=0:duration=first,atrim=0:{total:.2f},"
                 f"loudnorm=I=-14:TP=-1.5[a]")
    run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(parts), "-map", "[a]",
         "-ac", "2", "-ar", "44100", out])


def concat(clips, work, out):
    lst = os.path.join(work, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(c)}'\n" for c in clips))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])


def finish(base, audio, ass, out):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", base]
    cmd += ["-i", audio] if audio else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    cmd += ["-vf", f"ass={ass}", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
            "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    run(cmd)


def reel(job, out_dir):
    work = os.path.join(out_dir, "work"); os.makedirs(work, exist_ok=True)
    voice = os.path.join(work, "voice.wav")
    tts(job["voice"], voice)
    vdur = seconds(voice)
    end_card = 2.4
    total = round(0.15 + vdur + 0.25 + end_card, 2)
    imgs = pictures([s["prompt"] for s in job["scenes"]], work)
    # every scene keeps its own picture and label, and starts on its words in the voice
    body = total - end_card
    at = align(job["voice"], voice)
    starts = scene_starts(job["scenes"], job["voice"], at, body)
    clips, cuts, ass, n = [], [], HEAD, 0
    for i, scene in enumerate(job["scenes"]):
        f0, f1 = round(starts[i] * FPS), round(starts[i + 1] * FPS)
        parts = max(1, round((f1 - f0) / FPS / SEG))      # long scene: same picture, new framing
        for q in range(parts):
            a, b = f0 + (f1 - f0) * q // parts, f0 + (f1 - f0) * (q + 1) // parts
            c = os.path.join(work, f"c{n:02d}.mp4")
            clip(imgs[i], c, (b - a) / FPS, i + q, flash=(n > 0 and n % 3 == 0), punch=(n == 0))
            clips.append(c)
            if n:
                cuts.append(a / FPS)
            n += 1
        a = max(f0 / FPS + 0.05, 2.5)                     # the hook text owns the first 2.4 s
        b = min(f1 / FPS - 0.05, a + 2.6)
        print(f"  scene {i + 1}: {f0 / FPS:5.2f}-{f1 / FPS:5.2f}s {scene.get('text', '')}")
        if scene.get("text") and b - a >= 0.5:
            ass += ev(a, b, "Text", scene["text"].upper(), r"{\fad(80,60)}")
    # end card over the first picture, so the loop restarts where it began
    c = os.path.join(work, "end.mp4")
    clip(imgs[0], c, end_card, 1, flash=True)
    clips.append(c); cuts.append(body)
    # hook text
    h1, h2 = (job.get("hook") + ["", ""])[:2]
    ass += ev(0, 2.4, "Tag", job.get("tag", "RK DIGITAL MARKETING"))
    ass += ev(0.1, 2.4, "Hook1", h1, r"{\fad(60,80)\t(0,180,\fscx115\fscy115)\t(180,320,\fscx100\fscy100)}")
    ass += ev(0.45, 2.4, "Hook2", h2, r"{\fad(40,80)\fscx160\fscy160\t(0,200,\fscx100\fscy100)}")
    for a, b, t in chunks(job["voice"], at, vdur):
        if a >= 2.4:
            ass += ev(a, b, "Cap", t)
    kw = job.get("keyword", "GROW")
    ass += ev(body + 0.1, total, "Cta1", job.get("cta_top", "COMMENT"), r"{\pos(540,620)\fad(80,0)}")
    ass += ev(body + 0.25, total, "Cta2", kw, r"{\pos(540,860)\fscx170\fscy170\t(0,220,\fscx100\fscy100)}")
    ass += ev(body + 0.6, total, "Share", job.get("share", "Send this to a shop owner"), r"{\pos(540,1160)\fad(120,0)}")
    ass_path = os.path.join(work, "subs.ass")
    open(ass_path, "w", encoding="utf-8").write(ass)
    base = os.path.join(work, "base.mp4"); concat(clips, work, base)
    audio = os.path.join(work, "mix.wav"); mix(voice, cuts, total, work, audio)
    out = os.path.join(out_dir, "video.mp4")
    finish(base, audio, ass_path.replace("\\", "/").replace(":", "\\:"), out)
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.2", "-i", out, "-frames:v", "1", "-q:v", "3",
         os.path.join(out_dir, "cover.jpg")])
    print(f"reel ready: {seconds(out):.1f}s, {n} cuts, {len(imgs)} new pictures")
    return out


def story(job, out_dir):
    work = os.path.join(out_dir, "work"); os.makedirs(work, exist_ok=True)
    imgs = pictures([job["prompt"]], work)
    dur = 6.0
    c = os.path.join(work, "s.mp4"); clip(imgs[0], c, dur, 1, flash=False)
    dark = os.path.join(work, "dark.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", c, "-vf", "eq=brightness=-0.18:saturation=1.05",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", dark])
    ass = HEAD
    ass += ev(0.1, dur, "Tag", job.get("tag", "TODAY"), r"{\pos(540,560)\fad(150,0)}")
    ass += ev(0.3, dur, "Hook1", job.get("line1", ""), r"{\pos(540,700)\fad(150,0)}")
    ass += ev(0.6, dur, "Hook2", job.get("line2", ""), r"{\pos(540,840)\fscx140\fscy140\t(0,220,\fscx100\fscy100)}")
    if job.get("keyword"):
        ass += ev(1.4, dur, "Cta2", job["keyword"], r"{\pos(540,1290)\fscx60\fscy60\fad(100,0)}")
    if job.get("body"):
        ass += ev(1.0, dur, "Share", job["body"], r"{\pos(540,1520)\fad(150,0)}")
    ass_path = os.path.join(work, "subs.ass")
    open(ass_path, "w", encoding="utf-8").write(ass)
    out = os.path.join(out_dir, "video.mp4")
    finish(dark, None, ass_path.replace("\\", "/").replace(":", "\\:"), out)
    print(f"story ready: {seconds(out):.1f}s")
    return out


def render(job_path, out_dir):
    job = json.load(open(job_path, encoding="utf-8-sig"))
    os.makedirs(out_dir, exist_ok=True)
    return reel(job, out_dir) if job["kind"] == "reel" else story(job, out_dir)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
