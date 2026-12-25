"""Instagram Graph API for @withlovedigitally, used by the cloud workflows (no Metricool, no PC).

    python ig-auto/ig.py check                      # token works? which account?
    python ig-auto/ig.py post video.mp4 reel "caption"
    python ig-auto/ig.py post video.mp4 story
    python ig-auto/ig.py results 35 > ig-auto/RESULTS.md
    python ig-auto/ig.py refresh                    # extend the token another 60 days

Secret IG_TOKEN: an Instagram-login token (starts IGAA...) or a Facebook-login token (EAA...,
then IG_USER_ID must also be set). Videos go up by resumable upload, so no public hosting is needed.
The token is never printed.
"""
import datetime as dt, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

V = "v23.0"
TOKEN = os.environ.get("IG_TOKEN", "").replace("\ufeff", "").strip()
IG = TOKEN.startswith("IG")
BASE = f"https://graph.instagram.com/{V}" if IG else f"https://graph.facebook.com/{V}"


class ApiError(Exception):
    pass


def call(method, path, params=None, data=None, headers=None, url=None):
    params = dict(params or {})
    if not url:
        params["access_token"] = TOKEN
        url = f"{BASE}/{path}?{urllib.parse.urlencode(params)}"
    body = None
    if isinstance(data, dict):
        body = urllib.parse.urlencode(data).encode()
    elif data is not None:
        body = data
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=600).read() or b"{}")
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")
        raise ApiError(f"HTTP {e.code} on {path or 'upload'}: {msg[:400]}") from None


def user_id():
    if not TOKEN:
        sys.exit("IG_TOKEN secret is missing - add it in GitHub > Settings > Secrets > Actions")
    if os.environ.get("IG_USER_ID", "").strip():
        return os.environ["IG_USER_ID"].replace("\ufeff", "").strip()
    if not IG:
        return "17841472547241565"  # @withlovedigitally's Instagram account id (not secret)
    me = call("GET", "me", {"fields": "user_id,username"})
    return me.get("user_id") or me["id"]


def username():
    return call("GET", user_id(), {"fields": "username"}).get("username", "withlovedigitally")


def post(video, kind, caption="", publish=True, thumb=1200):
    uid = user_id()
    size = os.path.getsize(video)
    data = {"media_type": "STORIES" if kind == "story" else "REELS", "upload_type": "resumable", "is_ai_generated": "true"}
    if kind != "story":
        data.update(caption=caption, share_to_feed="true", thumb_offset=str(thumb))
    c = call("POST", f"{uid}/media", data=data)
    cid = c["id"]
    up = c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{V}/{cid}"
    call("POST", "", url=up, data=open(video, "rb").read(),
         headers={"Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(size)})
    for _ in range(90):
        st = call("GET", cid, {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise ApiError(f"Instagram could not process the video: {st.get('status')}")
        time.sleep(10)
    else:
        raise ApiError("Instagram took more than 15 minutes to process the video")
    if not publish:
        return cid, "uploaded and processed (not published)"
    m = call("POST", f"{uid}/media_publish", data={"creation_id": cid})
    link = ""
    try:
        link = call("GET", m["id"], {"fields": "permalink"}).get("permalink", "")
    except ApiError:
        pass
    return m["id"], link


def results(days=35):
    uid = user_id()
    since = dt.datetime.utcnow() - dt.timedelta(days=days)
    rows, url = [], None
    page = call("GET", f"{uid}/media", {"fields": "id,caption,timestamp,media_type,media_product_type,like_count,comments_count,permalink", "limit": 50})
    while True:
        for m in page.get("data", []):
            ts = dt.datetime.strptime(m["timestamp"][:19], "%Y-%m-%dT%H:%M:%S")
            if ts < since:
                page = {}
                break
            ins = {}
            try:
                metrics = "reach,views,saved,shares,ig_reels_avg_watch_time" if m.get("media_product_type") == "REELS" else "reach,views,saved,shares"
                for d in call("GET", f"{m['id']}/insights", {"metric": metrics}).get("data", []):
                    ins[d["name"]] = (d.get("values") or [{}])[0].get("value", d.get("total_value", {}).get("value"))
            except ApiError:
                pass
            kw = {"GROW": 0, "PROMPT": 0}
            try:
                for cm in call("GET", f"{m['id']}/comments", {"fields": "text", "limit": 100}).get("data", []):
                    t = cm.get("text", "").upper()
                    for k in kw:
                        if k in t or (k == "PROMPT" and re.search(r"PROM?B?P?T", t)):
                            kw[k] += 1
            except ApiError:
                pass
            rows.append((ts, m, ins, kw))
        nxt = page.get("paging", {}).get("next") if page else None
        if not nxt:
            break
        page = call("GET", "", url=nxt)
    out = [f"# Instagram results, last {days} days (made {dt.date.today()})", "",
           "| Date (UTC) | Type | Reach | Views | Saves | Shares | Likes | Avg watch s | GROW | PROMPT | Caption start |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for ts, m, ins, kw in rows:
        cap = (m.get("caption") or "").split("\n")[0][:60].replace("|", "/")
        aw = ins.get("ig_reels_avg_watch_time")
        out.append(f"| {ts:%Y-%m-%d %H:%M} | {m.get('media_product_type')} | {ins.get('reach', '')} | {ins.get('views', '')} | "
                   f"{ins.get('saved', '')} | {ins.get('shares', '')} | {m.get('like_count', '')} | "
                   f"{round(aw / 1000, 1) if aw else ''} | {kw['GROW']} | {kw['PROMPT']} | {cap} |")
    return "\n".join(out) + "\n"


def refresh():
    if not IG:
        print("Facebook-login token: refresh by making a new long-lived token when it nears expiry")
        return None
    r = call("GET", "", url="https://graph.instagram.com/refresh_access_token?" +
             urllib.parse.urlencode({"grant_type": "ig_refresh_token", "access_token": TOKEN}))
    days = int(r.get("expires_in", 0)) // 86400
    print(f"token refreshed, valid {days} more days")
    return r.get("access_token")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "check":
        raw = os.environ.get("IG_TOKEN", "")
        print(f"token shape: starts {TOKEN[:4]!r}, {len(TOKEN)} chars, raw {len(raw)} chars, "
              f"inner spaces/quotes: {any(ch in TOKEN for ch in ' \"' + chr(39))}")
        for base, fields in ((f"https://graph.instagram.com/{V}", "user_id,username"),
                             (f"https://graph.facebook.com/{V}", "id,name")):
            for path in ("me", os.environ.get("IG_USER_ID", "").strip() or "17841472547241565"):
                try:
                    f = fields if path == "me" else "id,username"
                    r = call("GET", "", url=f"{base}/{path}?" + urllib.parse.urlencode({"fields": f, "access_token": TOKEN}))
                    print("OK ", base.split('/')[2], path, {k: v for k, v in r.items() if k != "id"} or "ok")
                except ApiError as e:
                    print("NO ", base.split('/')[2], path, str(e)[:160])
    elif cmd == "testupload":  # full upload path with a 4 s test clip, NOT published
        import subprocess
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0xffd60a:s=1080x1920:d=4",
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "/tmp/test.mp4"], check=True)
        print("upload test:", post("/tmp/test.mp4", "reel", "test", publish=False))
    elif cmd == "post":
        mid, link = post(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "")
        print("published", mid, link)
    elif cmd == "results":
        print(results(int(sys.argv[2]) if len(sys.argv) > 2 else 35))
    elif cmd == "refresh":
        new = refresh()
        if new and new != TOKEN and os.environ.get("GITHUB_OUTPUT"):
            open(os.environ["GITHUB_OUTPUT"], "a").write(f"changed=true\n")
            open(os.environ.get("NEW_TOKEN_FILE", "/tmp/ig_token"), "w").write(new)
