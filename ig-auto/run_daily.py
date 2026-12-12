"""Post today's reel (from 09:45 IST) and story (from 18:00 IST) if they are due and not yet posted.

    python ig-auto/run_daily.py            # what the scheduled workflow runs
    python ig-auto/run_daily.py --render-only 2026-12-13-reel   # test render, no posting

Jobs: ig-auto/queue/<date>-reel.json and <date>-story.json. Posted jobs move to ig-auto/done/.
Ledger: state/ig-posted.json. A job from an earlier day that was never posted is posted too
(late is better than missing), at most one reel and one story per run.
"""
import datetime as dt, glob, json, os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig, render  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q, DONE = os.path.join(ROOT, "ig-auto", "queue"), os.path.join(ROOT, "ig-auto", "done")
LEDGER = os.path.join(ROOT, "state", "ig-posted.json")
DUE = {"reel": dt.time(9, 45), "story": dt.time(18, 0)}  # audience peak 10-11 AM, second peak 6 PM (Metricool)


def now_ist():
    return dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)


def notify(title, body):
    if os.environ.get("GITHUB_ACTIONS"):
        r = subprocess.run(["gh", "issue", "create", "--title", title, "--body", body], capture_output=True, text=True)
        if r.returncode == 0:
            subprocess.run(["gh", "issue", "close", r.stdout.strip().split("/")[-1]], capture_output=True)


def main():
    if "--render-only" in sys.argv:
        name = sys.argv[-1]
        render.render(os.path.join(Q, name + ".json"), os.path.join(ROOT, "out", name))
        return
    ledger = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {}
    now = now_ist()
    for kind in ("reel", "story"):
        jobs = sorted(glob.glob(os.path.join(Q, f"*-{kind}.json")))
        due = [j for j in jobs if os.path.basename(j)[:10] < now.date().isoformat() or
               (os.path.basename(j)[:10] == now.date().isoformat() and now.time() >= DUE[kind])]
        due = [j for j in due if os.path.basename(j)[:-5] not in ledger]
        if not due:
            print(f"{kind}: nothing due")
            continue
        job_path = due[0]
        name = os.path.basename(job_path)[:-5]
        job = json.load(open(job_path, encoding="utf-8-sig"))
        out = os.path.join(ROOT, "out", name)
        try:
            video = render.render(job_path, out)
            mid, link = ig.post(video, kind, job.get("caption", ""))
        except (SystemExit, Exception) as e:
            print(f"{name}: FAILED {e}")
            notify(f"⚠️ IG {kind} not posted: {name}", f"{e}\n\nIt stays queued and the next run tries again.")
            continue
        ledger[name] = {"media_id": mid, "link": link, "posted_ist": now.strftime("%Y-%m-%d %H:%M")}
        json.dump(ledger, open(LEDGER, "w", encoding="utf-8"), indent=1)
        os.makedirs(DONE, exist_ok=True)
        shutil.move(job_path, os.path.join(DONE, os.path.basename(job_path)))
        print(f"{name}: published {link}")
        if kind == "reel":
            notify(f"✅ Reel posted: {job.get('hook', [''])[0]} {job.get('hook', ['', ''])[1]}", link or mid)


if __name__ == "__main__":
    main()
