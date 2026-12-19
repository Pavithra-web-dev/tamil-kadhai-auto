"""make_reel.py - a 20-30 s vertical product Reel/Short from the REAL Amazon listing photos.

python shop/make_reel.py <ASIN> <out_dir>
Writes out_dir/reel.mp4 and out_dir/post.json (title, caption, description).
Photos: shop/products.json (real listing images). Words: free Gemini (fallback: the listing title).
Voice: edge-tts Tamil female. Text: big Tamil + English lines, price, "Amazon link in description".
"""
import asyncio, json, os, re, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.environ.get("CAPTION_FONT", "Noto Sans Tamil")
VOICE = os.environ.get("SHOP_VOICE", "ta-IN-PallaviNeural")
MODELS = ["gemini-3.8-flash", "gemini-3.1-flash", "gemini-2.5-flash"]


def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def gemini_copy(p):
    key = (os.environ.get("GEMINI_API_KEY") or "").strip().lstrip("﻿")
    prompt = f"""Write a 20-25 second Instagram Reel / YouTube Short ad for this real Amazon India product.
Product: {p['title']}
Price: Rs {p['price']}
Audience: Tamil families (parents buying for kids, or devotees for pooja room / gifts).
Rules: only claims that are in the product title (no invented features, no fake discounts, no "best in India").
Spoken Tamil (simple, friendly, natural, like a shop owner talking), 45-60 words, end with
"லிங்க் description-ல இருக்கு, இப்பவே Amazon-ல ஆர்டர் பண்ணுங்க!".
Return ONLY JSON: {{"voice": "<tamil voice-over>", "hook": "<2-4 word Tamil hook for screen>",
"lines": ["<3 short on-screen feature lines in Tanglish/English, max 5 words each>"],
"title": "<YouTube Shorts title, max 70 chars, English + Tamil keywords>",
"caption": "<Instagram caption: 2 lines Tamil+English, then 8 hashtags>"}}"""
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json", "temperature": 0.8}}).encode()
    for m in MODELS:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
            r = json.load(urllib.request.urlopen(urllib.request.Request(
                url, body, {"Content-Type": "application/json"}), timeout=120))
            return json.loads("".join(x.get("text", "") for x in r["candidates"][0]["content"]["parts"]))
        except Exception as e:
            print("gemini", m, type(e).__name__)
    short = p["title"].split("|")[0].split(",")[0].strip()
    return {"voice": f"{short}. விலை வெறும் {p['price']} ரூபாய். லிங்க் description-ல இருக்கு, இப்பவே Amazon-ல ஆர்டர் பண்ணுங்க!",
            "hook": "புதுசா வந்திருக்கு!", "lines": [short[:30]], "title": short[:70],
            "caption": f"{short}\n₹{p['price']} on Amazon\n#amazonfinds #tamil"}


def ass_text(t):
    return t.replace("{", "(").replace("}", ")").replace("\n", "\\N")


def main():
    asin, out = sys.argv[1], os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    p = next(x for x in json.load(open(os.path.join(HERE, "products.json"), encoding="utf-8")) if x["asin"] == asin)
    imgs = []
    for i, u in enumerate(p["images"][:6]):
        f = os.path.join(out, f"img{i}.jpg")
        if not os.path.exists(f):
            urllib.request.urlretrieve(u, f)
        imgs.append(f)
    c = gemini_copy(p)
    import edge_tts
    asyncio.run(edge_tts.Communicate(c["voice"], VOICE, rate="+8%").save(os.path.join(out, "voice.mp3")))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                os.path.join(out, "voice.mp3")], capture_output=True, text=True).stdout) + 1.2
    n = len(imgs)
    per = dur / n
    # each photo: blurred fill background + sharp photo centred, slow zoom
    inputs, filters = [], []
    for i, f in enumerate(imgs):
        inputs += ["-loop", "1", "-t", f"{per:.2f}", "-i", os.path.basename(f)]
        z = "1+0.0009*on" if i % 2 == 0 else "1.08-0.0009*on"
        filters.append(
            f"[{i}:v]split[a{i}][b{i}];"
            f"[a{i}]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5,eq=brightness=-0.15[bg{i}];"
            f"[b{i}]scale=1000:1000:force_original_aspect_ratio=decrease,zoompan=z='{z}':d={int(per*30)+1}:s=1000x1000:fps=30[fg{i}];"
            f"[bg{i}][fg{i}]overlay=(W-w)/2:(H-h)/2-60,setsar=1,trim=duration={per:.2f}[v{i}]")
    filters.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[vid]")
    lines = c.get("lines", [])[:3]
    ev = [f"Dialogue: 0,0:00:00.00,0:00:{dur:05.2f},Hook,{ass_text(c.get('hook', ''))}",
          f"Dialogue: 0,0:00:00.00,0:00:{dur:05.2f},Price,₹{p['price']}  •  Amazon",
          f"Dialogue: 0,0:00:00.00,0:00:{dur:05.2f},Small,↓ Link in description / bio ↓"]
    seg = dur / max(1, len(lines))
    for i, l in enumerate(lines):
        ev.append(f"Dialogue: 0,0:00:{i*seg:05.2f},0:00:{(i+1)*seg:05.2f},Feat,{ass_text(l)}")
    with open(os.path.join(out, "t.ass"), "w", encoding="utf-8") as fh:
        fh.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
                 "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, "
                 "Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
                 f"Style: Hook,{FONT},92,&H0000E5FF,&H00000000,&H80000000,1,1,6,3,8,40,40,150\n"
                 f"Style: Feat,{FONT},66,&H00FFFFFF,&H00000000,&HA0000000,1,3,2,0,2,60,60,430\n"
                 f"Style: Price,{FONT},86,&H00000000,&H0000D6FF,&H0000D6FF,1,3,14,0,2,40,40,250\n"
                 f"Style: Small,{FONT},48,&H00FFFFFF,&H00000000,&H80000000,1,1,4,2,2,40,40,150\n\n"
                 "[Events]\nFormat: Layer, Start, End, Style, Text\n" + "\n".join(ev) + "\n")
    filters.append("[vid]subtitles=t.ass:shaping=complex[outv]")
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", "voice.mp3",
         "-filter_complex", ";".join(filters), "-map", "[outv]", "-map", f"{n}:a",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.2f}", "reel.mp4"], cwd=out)
    desc = (f"{c.get('caption', '')}\n\n🛒 Buy on Amazon: {p['url']}\n₹{p['price']}\n\n"
            f"{p['title']}")
    json.dump({"asin": asin, "title": c.get("title", p["title"][:70]) + " #shorts", "caption": c.get("caption", "") +
               f"\n\n🛒 Link in bio / {p['url']}", "description": desc, "seconds": round(dur, 1)},
              open(os.path.join(out, "post.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"reel: {out}/reel.mp4 ({dur:.1f}s)")


if __name__ == "__main__":
    main()
