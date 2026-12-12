"""Auto-DM everyone who comments PROMPT or GROW on @withlovedigitally posts (cloud, hourly).

    python ig-auto/replies.py            # what the hourly workflow runs
    python ig-auto/replies.py --dry-run  # list what would be sent, send nothing

For each keyword comment from the last 6 days on posts from the last 21 days:
  - skip it if the account already replied to it (SuperProfile got there first) or it is in state/ig-replied.json;
  - send ONE private reply (Instagram's comment-to-DM) with the right link;
  - post a short public reply ("Sent to your DMs") so others see it works.
Needs the instagram_business_manage_messages and _manage_comments permissions on IG_TOKEN.
"""
import datetime as dt, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "state", "ig-replied.json")
PROMPTS = "https://rkdigitalmarketing.co.in/free-prompts/"
WHATSAPP = "https://wa.me/919952060354?text=GROW%20-%20free%20business%20check%20%5BInstagram%5D"
KEYS = {"PROMPT": re.compile(r"\b(PRO?M?B?P?T?S?|PDF|PROMT|PROMBT)\b"), "GROW": re.compile(r"\b(GROW|GRW|GROWTH)\b")}


def keyword(text):
    t = text.upper()
    if KEYS["GROW"].search(t):
        return "GROW"
    if re.search(r"PRO[MN]?B?P?T|PDF", t):
        return "PROMPT"
    return None


def dm_text(kw, caption):
    if kw == "GROW":
        return ("Hi 🙌 Thanks for commenting GROW! We'll check your Google profile, website and Instagram for FREE "
                f"and tell you what to fix first.\n\nTap to chat on WhatsApp 👉 {WHATSAPP}\n\n"
                "Or just reply here with your business name and area 😊\n— RK Digital Marketing, Chennai")
    num = re.search(r"#\s?(\d{2})\b", caption or "")
    which = f"Your prompt from this reel is #{num.group(1)} on the page 👇" if num else "All the prompts are on this page 👇"
    return (f"Hi 💛 Here are your FREE AI prompts!\n{which}\n{PROMPTS}\n\n"
            "Copy, paste, done ✨ Follow @withlovedigitally for new prompts every week.\n\n"
            "🚀 Want us to grow your business? Reply GROW")


def main(dry):
    done = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    uid = ig.user_id()
    me = ig.call("GET", "me", {"fields": "username"}).get("username", "withlovedigitally")
    now = dt.datetime.utcnow()
    media = ig.call("GET", f"{uid}/media", {"fields": "id,caption,timestamp", "limit": 30}).get("data", [])
    sent = 0
    for m in media:
        if dt.datetime.strptime(m["timestamp"][:19], "%Y-%m-%dT%H:%M:%S") < now - dt.timedelta(days=21):
            continue
        try:
            comments = ig.call("GET", f"{m['id']}/comments",
                               {"fields": "id,text,username,timestamp,replies{username}", "limit": 100}).get("data", [])
        except ig.ApiError as e:
            print("comments", m["id"], e)
            continue
        for c in comments:
            if c["id"] in done or c.get("username") == me:
                continue
            if dt.datetime.strptime(c["timestamp"][:19], "%Y-%m-%dT%H:%M:%S") < now - dt.timedelta(days=6):
                continue  # Instagram only allows a private reply within 7 days
            kw = keyword(c.get("text", ""))
            if not kw:
                continue
            if any(r.get("username") == me for r in (c.get("replies") or {}).get("data", [])):
                done[c["id"]] = {"kw": kw, "by": "already replied (SuperProfile)"}
                continue
            if dry:
                print("WOULD DM", kw, c["id"])
                continue
            try:
                ig.call("POST", f"{uid}/messages", data={
                    "recipient": json.dumps({"comment_id": c["id"]}),
                    "message": json.dumps({"text": dm_text(kw, m.get("caption"))}, ensure_ascii=False)})
                status = "dm sent"
            except ig.ApiError as e:
                status = f"dm failed: {str(e)[:160]}"
            try:
                ig.call("POST", f"{c['id']}/replies",
                        data={"message": "Sent to your DMs 💛 check your inbox!" if status == "dm sent"
                              else "Please check your DMs / message requests 💛"})
            except ig.ApiError as e:
                print("public reply failed", e)
            done[c["id"]] = {"kw": kw, "by": status, "at": now.strftime("%Y-%m-%d %H:%M")}
            sent += 1
            print(kw, c["id"], status)
    if not dry:
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        json.dump(done, open(STATE, "w", encoding="utf-8"), indent=0)
    print(f"{sent} new keyword comments handled")


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
