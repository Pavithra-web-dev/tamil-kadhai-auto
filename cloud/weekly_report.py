"""weekly_report.py - read-only YouTube Analytics -> guide/RESULTS.md (+ optional phone notification).

Shows progress to the YouTube Partner Program goal (4,000 public long-form watch hours in the last
365 days; 1,000 subscribers) and what worked in the last 7 / 28 days, so the weekly writer can plan
the next week from real numbers.

Needs ANALYTICS_TOKEN_JSON (env, the text of analytics_token.json) or --token <file>.
Usage: python cloud/weekly_report.py [--token file] [--notify]
"""
import datetime as dt, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "guide", "RESULTS.md")
HISTORY = os.path.join(ROOT, "state", "results-history.json")
GOAL_HOURS, GOAL_SUBS = 4000, 1000


def creds():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    if "--token" in sys.argv:
        info = json.load(open(sys.argv[sys.argv.index("--token") + 1], encoding="utf-8-sig"))
    else:
        raw = (os.environ.get("ANALYTICS_TOKEN_JSON") or "").strip().lstrip("﻿")
        if not raw:
            sys.exit("ANALYTICS_TOKEN_JSON is not set - skipping the results report")
        info = json.loads(raw)
    c = Credentials.from_authorized_user_info(info)
    if not c.valid:
        c.refresh(Request())
    return c


def secs(iso):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0) if m else 0


def main():
    from googleapiclient.discovery import build
    c = creds()
    ya = build("youtubeAnalytics", "v2", credentials=c, cache_discovery=False, static_discovery=False)
    yt = build("youtube", "v3", credentials=c, cache_discovery=False, static_discovery=False)

    def q(**k):
        try:
            return ya.reports().query(ids="channel==MINE", **k).execute().get("rows", []) or []
        except Exception as e:
            print("  query skipped:", str(e)[:150])
            return []

    end = dt.date.today() - dt.timedelta(days=2)       # analytics lag ~2 days
    d = lambda n: (end - dt.timedelta(days=n)).isoformat()
    E = end.isoformat()
    ch = yt.channels().list(part="statistics", mine=True).execute()["items"][0]["statistics"]
    subs = int(ch.get("subscriberCount", 0))

    def long_minutes(a, b):
        r = q(startDate=a, endDate=b, metrics="estimatedMinutesWatched,views",
              filters="creatorContentType==videoOnDemand")
        return (r[0][0], r[0][1]) if r else (0, 0)

    m365, v365 = long_minutes(d(364), E)
    m7, v7 = long_minutes(d(6), E)
    mp7, vp7 = long_minutes(d(13), d(7))
    s7 = q(startDate=d(6), endDate=E, metrics="views", filters="creatorContentType==shorts")
    sp7 = q(startDate=d(13), endDate=d(7), metrics="views", filters="creatorContentType==shorts")
    s90 = q(startDate=d(89), endDate=E, metrics="views", filters="creatorContentType==shorts")
    g7 = q(startDate=d(6), endDate=E, metrics="subscribersGained,subscribersLost")
    hours = m365 / 60
    pace = m7 / 60 / 7 or 0.0001
    days_left = (GOAL_HOURS - hours) / pace if hours < GOAL_HOURS else 0

    # videos of the last 28 days
    M = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes"
    kind = {}
    for ct in ("videoOnDemand", "shorts"):
        for r in q(startDate=d(27), endDate=E, dimensions="video", sort="-views", maxResults=50,
                   metrics="views", filters=f"creatorContentType=={ct}"):
            kind[r[0]] = ct
    rows = q(startDate=d(27), endDate=E, dimensions="video", sort="-views", maxResults=50, metrics=M)
    meta = {}
    ids = [r[0] for r in rows]
    for i in range(0, len(ids), 50):
        for v in yt.videos().list(part="snippet,contentDetails", id=",".join(ids[i:i + 50])).execute()["items"]:
            meta[v["id"]] = (v["snippet"]["title"], secs(v["contentDetails"]["duration"]),
                             v["snippet"]["publishedAt"][:10])
    longs, shorts = [], []
    for vid, views, mins, avd, avp, sg, likes in rows:
        title, dur, pub = meta.get(vid, ("?", 0, ""))
        title = title.replace("|", "/")
        row = dict(id=vid, title=title, dur=dur, pub=pub, views=int(views), mins=int(mins),
                   avd=int(avd), avp=float(avp), subs=int(sg), likes=int(likes))
        is_short = kind.get(vid) == "shorts" if vid in kind else dur <= 180
        (shorts if is_short else longs).append(row)

    # retention start of the newest long videos: % still watching at 30 s and 2 min
    for r in sorted(longs, key=lambda x: x["pub"], reverse=True)[:4]:
        curve = q(startDate=d(27), endDate=E, dimensions="elapsedVideoTimeRatio",
                  metrics="audienceWatchRatio", filters=f"video=={r['id']}")
        if curve and r["dur"]:
            at = lambda s: next((w for x, w in curve if x >= s / r["dur"]), curve[-1][1])
            r["at30"], r["at120"] = round(at(30) * 100), round(at(120) * 100)

    traffic = q(startDate=d(27), endDate=E, dimensions="insightTrafficSourceType", sort="-views",
                metrics="views", filters="creatorContentType==videoOnDemand")

    # history (for week-over-week)
    hist = json.load(open(HISTORY, encoding="utf-8")) if os.path.exists(HISTORY) else []
    hist = [h for h in hist if h["date"] != E] + [{"date": E, "hours365": round(hours, 1), "subs": subs,
                                                    "long_min7": m7, "shorts7": (s7 or [[0]])[0][0]}]
    os.makedirs(os.path.dirname(HISTORY), exist_ok=True)
    json.dump(hist[-60:], open(HISTORY, "w", encoding="utf-8"), indent=1)

    arrow = lambda a, b: "▲" if a > b else ("▼" if a < b else "=")
    fm = lambda s: f"{s // 60}:{s % 60:02d}"
    L = [f"# Weekly results - data to {E} (written {dt.date.today()})", "",
         "## Goal: YouTube Partner Program", "",
         f"| | Need | Now |", "|---|---|---|",
         f"| Subscribers | {GOAL_SUBS:,} | **{subs:,}** {'✅' if subs >= GOAL_SUBS else ''} |",
         f"| Long-video watch hours (365 days) | {GOAL_HOURS:,} | **{hours:,.1f}** ({hours / GOAL_HOURS:.1%}) |",
         f"| Or Shorts views (90 days) | 10,000,000 | {(s90 or [[0]])[0][0]:,} |", "",
         f"At last week's pace ({pace:.1f} h/day) the 4,000 h goal is "
         + (f"**{days_left:,.0f} days** away." if days_left < 3650 else "**not reachable** - long videos need far more watch time."), "",
         "## Last 7 days vs the 7 before", "",
         f"- Long-video watch time: **{m7 / 60:.1f} h** {arrow(m7, mp7)} (was {mp7 / 60:.1f} h); long views {v7} (was {vp7})",
         f"- Shorts views: **{(s7 or [[0]])[0][0]:,}** {arrow((s7 or [[0]])[0][0], (sp7 or [[0]])[0][0])} (was {(sp7 or [[0]])[0][0]:,})",
         f"- Subscribers: +{(g7 or [[0, 0]])[0][0]} / -{(g7 or [[0, 0]])[0][1]}", "",
         "## Long videos (last 28 days)", "",
         "| Video | Length | Views | Watch h | Avg watched | Still watching at 0:30 / 2:00 | Subs |",
         "|---|---|---|---|---|---|---|"]
    for r in longs[:12]:
        L.append(f"| {r['title'][:60]} | {fm(r['dur'])} | {r['views']} | {r['mins'] / 60:.1f} | "
                 f"{fm(r['avd'])} ({r['avp']:.0f}%) | {r.get('at30', '-')}% / {r.get('at120', '-')}% | {r['subs']} |")
    L += ["", "## Shorts (last 28 days, best first)", "",
          "| Short | Views | Avg watched | Subs | Likes |", "|---|---|---|---|---|"]
    for r in shorts[:15]:
        L.append(f"| {r['title'][:60]} | {r['views']:,} | {r['avp']:.0f}% | {r['subs']} | {r['likes']} |")
    L += ["", "## Where long-video views come from (28 days)", ""]
    L += [f"- {src}: {v}" for src, v in traffic] or ["- (no data yet)"]
    L += ["", "## How the writer uses this", "",
          "- Next week, make MORE of the topics/characters behind the best Shorts and the long videos "
          "with the best 'still watching at 2:00'.",
          "- A long video under 30% at 2:00 lost viewers early: make the next openings start inside "
          "the most dramatic scene (no greeting, no summary).",
          "- Shorts with high subs but few views: repeat the topic with a sharper question title.",
          "- Never copy a title; never repeat a story already told."]
    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)
    print(text)

    if "--notify" in sys.argv and os.environ.get("GH_TOKEN"):
        title = (f"📊 Week to {E}: {hours:,.0f}/4,000 watch h · {subs:,} subs · "
                 f"long {m7 / 60:.1f} h this week")
        owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "")
        try:
            url = subprocess.run(["gh", "issue", "create", "--title", title,
                                  "--body", text[:60000] + (f"\n\n@{owner}" if owner else "")],
                                 capture_output=True, text=True, check=True).stdout.strip()
            subprocess.run(["gh", "issue", "close", url.split("/")[-1]], capture_output=True)
        except Exception as e:
            print("notification skipped:", e)


if __name__ == "__main__":
    main()
