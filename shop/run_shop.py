"""run_shop.py - daily product Reel: pick the next product, render it, then
 - upload to the main Tamil kadhaaiiii channel as a Short (if secret YT_SHOP_TOKEN_JSON is set), and
 - put the mp4 + caption on GitHub release "shop-reels" and open a phone notification, so it can be
   posted to Instagram from the phone (until the shop Instagram account is connected).
The RC Stunt Car gets every 3rd slot (owner's priority); other active products rotate."""
import datetime, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATE = os.path.join(ROOT, "state", "shop.json")
PRIORITY = os.environ.get("SHOP_PRIORITY", "B0H6PQRYFM")
RELEASE = "shop-reels"


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def pick(products, st):
    n = st.get("count", 0)
    if PRIORITY and n % 3 == 0:
        return PRIORITY
    others = [p["asin"] for p in products if p["asin"] != PRIORITY and p.get("images")]
    i = st.get("next", 0) % len(others)
    st["next"] = i + 1
    return others[i]


def youtube_upload(video, post):
    info = (os.environ.get("YT_SHOP_TOKEN_JSON") or "").strip().lstrip("﻿")
    if not info.startswith("{"):
        return None
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    c = Credentials.from_authorized_user_info(json.loads(info))
    if not c.valid:
        c.refresh(Request())
    yt = build("youtube", "v3", credentials=c, cache_discovery=False)
    body = {"snippet": {"title": post["title"][:100], "description": post["description"][:4900],
                        "categoryId": "26", "defaultLanguage": "ta"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
    r = yt.videos().insert(part="snippet,status", body=body,
                           media_body=MediaFileUpload(video, chunksize=-1, resumable=True)).execute()
    return f"https://youtu.be/{r['id']}"


def main():
    products = json.load(open(os.path.join(HERE, "products.json"), encoding="utf-8"))
    st = load(STATE, {})
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).date().isoformat()
    if st.get("last") == today and "--force" not in sys.argv:
        print("already posted today"); return
    asin = pick(products, st)
    out = os.path.join(os.environ.get("RENDER_DIR", os.path.join(ROOT, "_render")), f"shop-{asin}")
    subprocess.run([sys.executable, os.path.join(HERE, "make_reel.py"), asin, out], check=True)
    video, post = os.path.join(out, "reel.mp4"), json.load(open(os.path.join(out, "post.json"), encoding="utf-8"))
    yt = None
    try:
        yt = youtube_upload(video, post)
    except Exception as e:
        print("YouTube upload failed:", e)
    name = f"{today}-{asin}"
    vid, cap = os.path.join(out, f"{name}.mp4"), os.path.join(out, f"{name}-caption.txt")
    os.replace(video, vid)
    open(cap, "w", encoding="utf-8").write(post["caption"])
    gh = ["gh", "release"]
    if subprocess.run(gh + ["view", RELEASE], capture_output=True).returncode:
        subprocess.run(gh + ["create", RELEASE, "--title", "Product reels", "--notes", "Daily product Reels for Instagram / YouTube."])
    subprocess.run(gh + ["upload", RELEASE, vid, cap, "--clobber"], check=True)
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    link = f"https://github.com/{repo}/releases/download/{RELEASE}/{name}.mp4"
    body = (f"Product: {post['title']}\n\nVideo: {link}\n\nInstagram caption:\n{post['caption']}\n\n"
            + (f"YouTube: {yt}" if yt else "YouTube: shop channel not connected yet"))
    t = subprocess.run(["gh", "issue", "create", "--title", f"🛒 Reel ready: {post['title'][:60]}", "--body", body],
                       capture_output=True, text=True).stdout.strip()
    if t:
        subprocess.run(["gh", "issue", "close", t.split("/")[-1]], capture_output=True)
    st.update({"count": st.get("count", 0) + 1, "last": today})
    st.setdefault("history", []).append({"date": today, "asin": asin, "youtube": yt})
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1)
    print(f"done {asin} youtube={yt} file={link}")


if __name__ == "__main__":
    main()
