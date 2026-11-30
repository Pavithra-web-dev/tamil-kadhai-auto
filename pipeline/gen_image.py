#!/usr/bin/env python3
"""gen_image.py - cinematic mythology scene images via Cloudflare Workers AI (free, FLUX)
or Google Gemini (Nano Banana, paid).

    py gen_image.py one out.jpg "prompt" [--aspect 9:16]
    py gen_image.py fill path\\script.json          # one image per beat, from its "screen" note
                                                     # (or its text), saved next to script.json and
                                                     # written into the beat's "image" field
API key: env GEMINI_API_KEY, or the first line of D:\\tamil-kadhai\\secrets\\gemini_key.txt
Model:   env GEMINI_IMAGE_MODEL (default gemini-2.5-flash-image)
Only the prompt text is sent to Google. Images already made are reused.
"""
import argparse, base64, json, os, sys, time, urllib.error, urllib.request
from pathlib import Path

KEY_FILE = Path(r"D:\tamil-kadhai\secrets\gemini_key.txt")
MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
# Free option: Cloudflare Workers AI. Used whenever this file exists (line 1 account ID,
# line 2 API token), unless IMAGE_PROVIDER=gemini.
CF_FILE = Path(r"D:\tamil-kadhai\secrets\cloudflare.txt")
CF_MODEL = os.environ.get("CF_IMAGE_MODEL", "@cf/black-forest-labs/flux-1-schnell")
STYLE = ("Cinematic digital painting in the style of Indian devotional epic art. Warm golden "
         "lamp-light and volumetric sun rays, rich saffron, maroon and gold tones, misty temple "
         "or mountain backdrop, traditional Indian clothing, jewellery and ornaments, expressive "
         "faces, epic composition, highly detailed. Respectful depiction of Hindu deities. "
         "No text, no letters, no watermark, no logo.")


def api_key():
    k = os.environ.get("GEMINI_API_KEY")
    if not k and KEY_FILE.exists():
        lines = KEY_FILE.read_text(encoding="utf-8-sig").strip().splitlines()
        k = lines[0].strip() if lines else ""
    if not k:
        sys.exit(f"No Gemini key. Save it as the only line of {KEY_FILE}")
    return k


def cf_creds():
    if os.environ.get("CF_ACCOUNT_ID") and os.environ.get("CF_API_TOKEN"):  # cloud runs
        return os.environ["CF_ACCOUNT_ID"].strip(), os.environ["CF_API_TOKEN"].strip()
    if not CF_FILE.exists():
        return None
    lines = [l.strip() for l in CF_FILE.read_text(encoding="utf-8-sig").splitlines() if l.strip()]
    return (lines[0], lines[1]) if len(lines) >= 2 else None


def generate_cf(out, prompt, aspect, creds, tries=4):
    """Cloudflare Workers AI, FLUX.1 schnell (free daily allowance). Makes a square image;
    make_video.py crops it to the video's shape, so the subject is asked to stay centred."""
    acct, token = creds
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/{CF_MODEL}"
    framing = ("Subject centred in the middle of the frame, full figure visible in the centre."
               if aspect == "9:16" else "Wide cinematic framing.")
    body = {"prompt": f"{prompt}\n\n{framing} {STYLE}", "steps": 8}
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                         headers={"Content-Type": "application/json",
                                                  "Authorization": f"Bearer {token}"})
            r = json.loads(urllib.request.urlopen(req, timeout=180).read())
            img = (r.get("result") or {}).get("image")
            if img:
                Path(out).write_bytes(base64.b64decode(img))
                return out
            print(f"  no image returned: {json.dumps(r)[:300]}")
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:400]
            print(f"  HTTP {e.code}: {msg}")
            if e.code in (400, 401, 403):
                sys.exit("Stopping: Cloudflare refused the account ID or token (see message above).")
            if e.code == 429:
                print("  Cloudflare's free daily allowance may be used up; it resets at 00:00 UTC.")
        except Exception as e:
            print(f"  retry {i + 1}: {e}")
        time.sleep(8 * (i + 1))
    raise RuntimeError("image generation failed: " + prompt[:60])


def generate(out, prompt, aspect="9:16", tries=4):
    provider = os.environ.get("IMAGE_PROVIDER", "").lower()
    creds = cf_creds()
    if provider == "cloudflare" or (provider != "gemini" and creds):
        if not creds:
            sys.exit(f"No Cloudflare details. Run D:\\tamil-kadhai\\secrets\\save_cloudflare.ps1")
        return generate_cf(out, prompt, aspect, creds, tries)
    key = api_key()
    # AI Studio issues both AIza... and AQ.... keys; both work on the Gemini API.
    # Set GEMINI_VERTEX=1 only for a true Vertex AI express-mode key.
    if os.environ.get("GEMINI_VERTEX") == "1":
        url = f"https://aiplatform.googleapis.com/v1/publishers/google/models/{MODEL}:generateContent"
    else:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {"contents": [{"parts": [{"text": f"{prompt}\n\n{STYLE}"}]}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": aspect}}}
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                         headers={"Content-Type": "application/json",
                                                  "x-goog-api-key": key})
            r = json.loads(urllib.request.urlopen(req, timeout=180).read())
            for c in r.get("candidates", []):
                for p in c.get("content", {}).get("parts", []):
                    d = p.get("inlineData") or p.get("inline_data")
                    if d and d.get("data"):
                        Path(out).write_bytes(base64.b64decode(d["data"]))
                        return out
            cands = r.get("candidates") or [{}]
            print(f"  no image returned: {r.get('promptFeedback') or cands[0].get('finishReason')} "
                  f"{json.dumps(cands[0].get('content', {}))[:200]}")
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:400]
            print(f"  HTTP {e.code}: {msg}")
            if e.code in (400, 401, 403):
                sys.exit("Stopping: the key or model was refused (see message above).")
        except Exception as e:
            print(f"  retry {i + 1}: {e}")
        time.sleep(8 * (i + 1))
    raise RuntimeError("image generation failed: " + prompt[:60])


def fill(script_path):
    sp = Path(script_path)
    s = json.loads(sp.read_text(encoding="utf-8-sig"))
    aspect = "9:16" if s.get("format", "short") == "short" else "16:9"
    img_dir = sp.parent / "images"
    img_dir.mkdir(exist_ok=True)
    made = 0
    use_cf = os.environ.get("IMAGE_PROVIDER", "").lower() != "gemini" and cf_creds()
    ext = "jpg" if use_cf else "png"   # Cloudflare returns JPEG, Gemini PNG
    for n, beat in enumerate(s["beats"], 1):
        existing = [p for p in (img_dir / f"{n:03d}.jpg", img_dir / f"{n:03d}.png") if p.exists()]
        out = existing[0] if existing else img_dir / f"{n:03d}.{ext}"
        if not existing:
            prompt = beat.get("screen") or beat["text"]
            print(f"[{n}/{len(s['beats'])}] {prompt[:70]}")
            generate(out, prompt, aspect)
            made += 1
        beat["image"] = str(out)
    sp.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"done: {made} new images, {len(s['beats'])} beats now have pictures")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    sub = a.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("one"); o.add_argument("out"); o.add_argument("prompt")
    o.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"])
    f = sub.add_parser("fill"); f.add_argument("script")
    x = a.parse_args()
    if x.cmd == "one":
        print(generate(x.out, x.prompt, x.aspect))
    else:
        fill(x.script)
