"""Generate Instagram AI clips with the repo's GEMINI_API_KEY secret (run from the "IG AI clips" workflow).

The key is read from the environment and never printed. Outputs go to ig/out/ and are uploaded
as a workflow artifact.

  python ig/gemini_gen.py list                      -> which video/image models this key sees
  python ig/gemini_gen.py video ig/shots.json       -> one Veo clip per shot (9:16)
  python ig/gemini_gen.py image ig/shots.json       -> one Gemini image per shot (fallback)
"""
import base64, json, os, sys, time, urllib.error, urllib.request

API = "https://generativelanguage.googleapis.com/v1beta"
KEY = os.environ.get("GEMINI_API_KEY", "").strip().lstrip("﻿")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)


def call(method, url, body=None, raw=False):
    req = urllib.request.Request(url, method=method, headers={"x-goog-api-key": KEY, "Content-Type": "application/json"},
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = r.read()
            return data if raw else json.loads(data or b"{}")
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")[:600]
        raise RuntimeError(f"HTTP {e.code}: {msg}")


def log(line):
    print(line, flush=True)
    with open(os.path.join(OUT, "report.txt"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def list_models():
    models, token = [], ""
    while True:
        page = call("GET", f"{API}/models?pageSize=200" + (f"&pageToken={token}" if token else ""))
        models += page.get("models", [])
        token = page.get("nextPageToken")
        if not token:
            break
    hits = [m for m in models if any(k in m["name"] for k in ("veo", "image", "imagen"))]
    for m in hits:
        log(f"{m['name']}  {','.join(m.get('supportedGenerationMethods', []))}")
    return [m["name"].split("/", 1)[1] for m in hits]


def pick(models, prefix_order):
    for p in prefix_order:
        for m in models:
            if m.startswith(p):
                return m
    return None


def video(shots):
    models = list_models()
    model = os.environ.get("VEO_MODEL") or pick(models, ["veo-3.1-fast", "veo-3.0-fast", "veo-3.1", "veo-3.0", "veo-2"])
    if not model:
        log("NO_VEO_MODEL: this key lists no Veo model")
        return 2
    log(f"using {model}")
    ok = 0
    for s in shots:
        params = {"aspectRatio": "9:16", "personGeneration": "allow_all"}
        if not model.startswith("veo-2"):
            params["resolution"] = "720p"
        if s.get("seconds"):
            params["durationSeconds"] = s["seconds"]
        try:
            op = call("POST", f"{API}/models/{model}:predictLongRunning",
                      {"instances": [{"prompt": s["prompt"]}], "parameters": params})
        except RuntimeError as e:
            log(f"{s['id']}: START FAILED {e}")
            if "allow_all" in str(e):  # some models only allow 'allow_adult'
                params["personGeneration"] = "allow_adult"
                try:
                    op = call("POST", f"{API}/models/{model}:predictLongRunning",
                              {"instances": [{"prompt": s["prompt"]}], "parameters": params})
                except RuntimeError as e2:
                    log(f"{s['id']}: RETRY FAILED {e2}")
                    continue
            else:
                continue
        name = op["name"]
        for _ in range(60):
            time.sleep(10)
            op = call("GET", f"{API}/{name}")
            if op.get("done"):
                break
        if not op.get("done") or "error" in op:
            log(f"{s['id']}: FAILED {json.dumps(op.get('error', 'timeout'))[:400]}")
            continue
        samples = op.get("response", {}).get("generateVideoResponse", {}).get("generatedSamples", [])
        if not samples:
            log(f"{s['id']}: NO VIDEO (filtered?) {json.dumps(op.get('response', {}))[:400]}")
            continue
        data = call("GET", samples[0]["video"]["uri"], raw=True)
        with open(os.path.join(OUT, f"{s['id']}.mp4"), "wb") as f:
            f.write(data)
        log(f"{s['id']}: OK {len(data)//1024} KB")
        ok += 1
    return 0 if ok else 1


def image(shots):
    models = list_models()
    order = ["gemini-3.1-flash-image", "gemini-3-pro-image", "gemini-2.5-flash-image", "gemini-3.1-flash-image-preview"]
    candidates = [os.environ["IMAGE_MODEL"]] if os.environ.get("IMAGE_MODEL") else [m for p in order for m in models if m == p]
    if not candidates:
        log("NO_IMAGE_MODEL")
        return 2
    ok = 0
    for s in shots:
        parts_in = [{"text": s.get("image_prompt") or s["prompt"]}]
        ref = s.get("ref")  # id of an earlier shot whose person must stay identical
        if ref and os.path.exists(os.path.join(OUT, f"{ref}.png")):
            with open(os.path.join(OUT, f"{ref}.png"), "rb") as f:
                parts_in.insert(0, {"inlineData": {"mimeType": "image/png", "data": base64.b64encode(f.read()).decode()}})
        r = None
        for model in candidates:
            try:
                r = call("POST", f"{API}/models/{model}:generateContent", {
                    "contents": [{"parts": parts_in}],
                    "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "9:16"}}})
                log(f"{s['id']}: model {model}")
                break
            except RuntimeError as e:
                log(f"{s['id']}: {model} FAILED {e}")
        if r is None:
            continue
        parts = r.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        img = next((p["inlineData"]["data"] for p in parts if "inlineData" in p), None)
        if not img:
            log(f"{s['id']}: NO IMAGE {json.dumps(r)[:300]}")
            continue
        with open(os.path.join(OUT, f"{s['id']}.png"), "wb") as f:
            f.write(base64.b64decode(img))
        log(f"{s['id']}: OK")
        ok += 1
    return 0 if ok else 1


def cloudflare(shots):
    """Free photoreal pictures: Cloudflare Workers AI FLUX.1 schnell (repo secrets CF_ACCOUNT_ID / CF_API_TOKEN)."""
    acct = os.environ.get("CF_ACCOUNT_ID", "").strip().lstrip("﻿")
    tok = os.environ.get("CF_API_TOKEN", "").strip().lstrip("﻿")
    if not (acct and tok):
        log("CF secrets missing"); return 3
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    real = (" Shot on 35mm film, photorealistic, real skin texture and pores, natural imperfections, "
            "shallow depth of field, cinematic colour grade, subject centred, vertical portrait composition. No text, no watermark.")
    ok = 0
    for s in shots:
        for i in range(3):
            req = urllib.request.Request(url, method="POST", headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
                                         data=json.dumps({"prompt": (s.get("image_prompt") or s["prompt"]) + real, "steps": 8}).encode())
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    img = json.loads(r.read())["result"]["image"]
                with open(os.path.join(OUT, f"{s['id']}.jpg"), "wb") as f:
                    f.write(base64.b64decode(img))
                log(f"{s['id']}: OK (cloudflare)"); ok += 1; break
            except urllib.error.HTTPError as e:
                log(f"{s['id']}: HTTP {e.code} {e.read().decode('utf-8', 'replace')[:300]}")
                if e.code in (400, 401, 403): break
            except Exception as e:
                log(f"{s['id']}: retry {e}")
            time.sleep(6)
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "cloudflare":
        sys.exit(cloudflare(json.load(open(sys.argv[2], encoding="utf-8"))))
    if not KEY:
        log("GEMINI_API_KEY is missing")
        sys.exit(3)
    mode = sys.argv[1]
    if mode == "list":
        list_models()
        sys.exit(0)
    shots = json.load(open(sys.argv[2], encoding="utf-8"))
    sys.exit(video(shots) if mode == "video" else image(shots))
