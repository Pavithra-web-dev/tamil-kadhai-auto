"""Facebook Page copy of each @tamil_kadhaii video (used by run_due.py after the YouTube upload).

    python cloud/fb.py check     # read-only: which Pages and permissions does the token have?

OFF until the repo variable FB_PAGE_ID is set. Token: secret FB_TOKEN, else IG_TOKEN
(Facebook system-user token; the Page must be assigned to that system user, and the token
needs pages_show_list, pages_read_engagement and pages_manage_posts). Never printed.
Shorts up to 90 s go up as Reels, everything else as a normal video. A video with a future
go-live time is scheduled on Facebook for that same time.
"""
import datetime, json, os, sys, time, urllib.error, urllib.parse, urllib.request

V = "v23.0"
GRAPH = f"https://graph.facebook.com/{V}"
CHUNK = 8 * 1024 * 1024


def clean(k):
    return (os.environ.get(k) or "").replace("\ufeff", "").strip()


class FbError(Exception):
    pass


def call(method, url, data=None, headers=None):
    body = urllib.parse.urlencode(data).encode() if isinstance(data, dict) else data
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=600).read() or b"{}")
    except urllib.error.HTTPError as e:
        raise FbError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}") from None
    except urllib.error.URLError as e:
        raise FbError(f"network: {e.reason}") from None


def get(path, **params):
    return call("GET", f"{GRAPH}/{path}?{urllib.parse.urlencode(params)}")


def token():
    return clean("FB_TOKEN") or clean("IG_TOKEN")


def enabled():
    return bool(clean("FB_PAGE_ID") and token())


def page_token(page):
    t = get(page, fields="access_token", access_token=token()).get("access_token")
    if not t:
        raise FbError("no Page access: assign the Page to the system user with content permission")
    return t


def caption(meta):
    """Title + description without YouTube-only parts (chapters, links to other videos)."""
    skip = ("{link:", "{chapters}", "youtu.be", "youtube.com")
    lines = [l for l in meta.get("description", "").splitlines() if not any(s in l for s in skip)]
    return (meta["title"].strip() + "\n\n" + "\n".join(lines).strip()).strip()[:4000]


def unix(publish_at):
    if not publish_at:
        return None
    return int(datetime.datetime.strptime(publish_at, "%Y-%m-%dT%H:%M:%SZ")
               .replace(tzinfo=datetime.timezone.utc).timestamp())


def post_reel(page, tok, video, text, when):
    vid = call("POST", f"{GRAPH}/{page}/video_reels", {"upload_phase": "start", "access_token": tok})["video_id"]
    with open(video, "rb") as f:
        call("POST", f"https://rupload.facebook.com/video-upload/{V}/{vid}", f.read(),
             {"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(os.path.getsize(video))})
    data = {"upload_phase": "finish", "video_id": vid, "description": text, "access_token": tok,
            "video_state": "SCHEDULED" if when else "PUBLISHED"}
    if when:
        data["scheduled_publish_time"] = when
    call("POST", f"{GRAPH}/{page}/video_reels", data)
    return vid


def multipart(fields, chunk):
    b = "----tamilkadhai" + str(time.time_ns())
    out = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
                   for k, v in fields.items())
    out += (f'--{b}\r\nContent-Disposition: form-data; name="video_file_chunk"; filename="chunk"\r\n'
            "Content-Type: application/octet-stream\r\n\r\n").encode() + chunk + f"\r\n--{b}--\r\n".encode()
    return out, {"Content-Type": f"multipart/form-data; boundary={b}"}


def post_video(page, tok, video, title, text, when):
    url = f"https://graph-video.facebook.com/{V}/{page}/videos"
    s = call("POST", url, {"upload_phase": "start", "file_size": os.path.getsize(video), "access_token": tok})
    sess, a, z = s["upload_session_id"], int(s["start_offset"]), int(s["end_offset"])
    with open(video, "rb") as f:
        while a < z:
            f.seek(a)
            body, head = multipart({"upload_phase": "transfer", "upload_session_id": sess,
                                    "start_offset": a, "access_token": tok}, f.read(z - a))
            r = call("POST", url, body, head)
            a, z = int(r["start_offset"]), int(r["end_offset"])
    data = {"upload_phase": "finish", "upload_session_id": sess, "title": title[:250],
            "description": text, "access_token": tok}
    if when:
        data.update(published="false", scheduled_publish_time=when)
    call("POST", url, data)
    return s["video_id"]


def publish(meta, video, seconds, is_short, publish_at):
    page = clean("FB_PAGE_ID")
    tok, when, text = page_token(page), unix(publish_at), caption(meta)
    if is_short and seconds <= 90:
        return post_reel(page, tok, video, text, when)
    return post_video(page, tok, video, meta["title"], text, when)


def check():
    t = token()
    if not t:
        sys.exit("no FB_TOKEN or IG_TOKEN secret")
    print("using secret:", "FB_TOKEN" if clean("FB_TOKEN") else "IG_TOKEN")
    for label, path, params in (("permissions", "me/permissions", {}),
                                ("pages", "me/accounts", {"fields": "id,name,tasks"})):
        try:
            rows = get(path, access_token=t, **params).get("data", [])
            if label == "permissions":
                print("permissions:", ", ".join(r["permission"] for r in rows if r.get("status") == "granted") or "none")
            else:
                print("pages:", [(r["id"], r["name"], r.get("tasks")) for r in rows] or "none")
        except FbError as e:
            print(f"{label}: NO -", str(e)[:250])
    print("FB_PAGE_ID:", clean("FB_PAGE_ID") or "not set (Facebook posting is OFF)")


if __name__ == "__main__":
    check()
