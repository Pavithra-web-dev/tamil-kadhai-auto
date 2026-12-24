"""Free Pexels stock video for the service reels (key: secret PEXELS_API_KEY, never printed).
  shots file {"search": {"name": "query", ...}, "n": 8}  -> ig/out/found.json + preview pictures
  shots file {"get": {"name": video_id, ...}}            -> ig/out/<name>.mp4 (about 1080 px wide)
"""
import json, os, sys, urllib.parse, urllib.request
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
KEY = os.environ["PEXELS_API_KEY"].replace("\ufeff", "").strip()
def get(u, auth=True):
    h = {"User-Agent": "Mozilla/5.0"}
    if auth: h["Authorization"] = KEY
    return urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=120).read()
job = json.load(open(sys.argv[1], encoding="utf-8")); found = {}
for name, q in job.get("search", {}).items():
    try:
        r = json.loads(get(f"https://api.pexels.com/videos/search?query={urllib.parse.quote(q)}&orientation=portrait&size=medium&per_page={job.get('n', 8)}"))
        found[name] = [{"id": v["id"], "dur": v["duration"], "w": v["width"], "h": v["height"], "by": v["user"]["name"], "url": v["url"]} for v in r["videos"]]
        for i, v in enumerate(r["videos"]): open(f"{OUT}/{name}-{i}.jpg", "wb").write(get(v["image"], False))
        print(name, len(found[name]), flush=True)
    except Exception as e: print(name, "FAILED", e, flush=True)
for name, vid in job.get("get", {}).items():
    try:
        v = json.loads(get(f"https://api.pexels.com/videos/videos/{vid}"))
        f = min((x for x in v["video_files"] if x.get("width")), key=lambda x: abs(x["width"] - 1080))
        open(f"{OUT}/{name}.mp4", "wb").write(get(f["link"], False))
        found[name] = {"id": vid, "by": v["user"]["name"], "url": v["url"], "w": f["width"], "h": f["height"], "dur": v["duration"]}
        print(name, "OK", f["width"], f["height"], flush=True)
    except Exception as e: print(name, "FAILED", e, flush=True)
json.dump(found, open(f"{OUT}/found.json", "w"), indent=1)
