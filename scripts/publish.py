"""Publishes approved posts that are due, at most one per app per run. Only runs on the main branch, i.e. after you merged the plan."""
import os, sys, time
from datetime import datetime, timedelta, timezone
import requests
from apps import CONFIG, all_posts, apps, load, store
from check import problems
from instagram import InstagramError, call, use_account

WAIT = int(os.environ.get("IG_WAIT", "20"))
norm = lambda s: " ".join((s or "").split())

def find_live(uid, caption):
    for m in call("GET", f"{uid}/media", fields="id,caption,permalink,timestamp", limit=25).get("data", []):
        if norm(m.get("caption")) == norm(caption): return m

def ready(cid):
    for _ in range(30):
        s = call("GET", cid, fields="status_code")["status_code"]
        if s == "FINISHED": return
        if s in ("ERROR", "EXPIRED"): raise InstagramError(f"Instagram could not process the file ({s})")
        time.sleep(WAIT)
    raise InstagramError("Instagram took too long to process the file")

def public_url(app, name, kind):
    url = f"{CONFIG['media_base_url'].rstrip('/')}/apps/{app.slug}/media/{name}"
    want = "video/mp4" if kind == "reel" else "image/jpeg"
    r = requests.get(url, timeout=60, stream=True)
    if r.status_code != 200 or not r.headers.get("content-type", "").startswith(want):
        raise InstagramError(f"Instagram would not be able to open {url}")
    if int(r.headers.get("content-length", 0)) != (app.dir / "media" / name).stat().st_size:
        raise InstagramError(f"{url} is not the approved version yet")
    return url

def publish(uid, app, post):
    urls = [public_url(app, m, post["type"]) for m in post["media"]]
    extra = {"caption": post["caption"]}
    if post.get("ai_generated"): extra["is_ai_generated"] = "true"
    if post["type"] == "image": cid = call("POST", f"{uid}/media", image_url=urls[0], **extra)["id"]
    elif post["type"] == "reel": cid = call("POST", f"{uid}/media", media_type="REELS", video_url=urls[0], share_to_feed="true", **extra)["id"]
    else:
        kids = [call("POST", f"{uid}/media", image_url=u, is_carousel_item="true")["id"] for u in urls]
        for k in kids: ready(k)
        cid = call("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(kids), **extra)["id"]
    ready(cid)
    return call("POST", f"{uid}/media_publish", creation_id=cid)["id"]

def run_app(app, dry):
    log = load(app.dir / "log.json")
    now = datetime.now(timezone.utc)
    def save(pid, **kw):
        log[pid] = {**log.get(pid, {}), **kw, "updated": now.isoformat(timespec="seconds")}
        if not dry: store(app.dir / "log.json", log)
    due = []
    for a, _, p in all_posts():
        if a.slug != app.slug: continue
        when = datetime.fromisoformat(p["publish_at"])
        if log.get(p["id"], {}).get("status") in ("posted", "missed", "failed"): continue
        if when > now: print("waiting", p["id"], p["publish_at"]); continue
        # An unfinished attempt must be checked against the live page before it is called missed.
        if now - when > timedelta(hours=CONFIG["max_hours_late"]) and not log.get(p["id"], {}).get("attempts"):
            print("missed", p["id"]); save(p["id"], status="missed"); continue
        due.append((when, p))
    if not due: print(app.slug, "nothing to post"); return 0
    post = min(due, key=lambda x: x[0])[1]
    errs = problems(post, app.dir)
    if dry: print("WOULD POST", post["id"], errs or "(checks pass)"); return 0
    tries = log.get(post["id"], {}).get("attempts", 0)
    if now - datetime.fromisoformat(post["publish_at"]) > timedelta(hours=CONFIG["max_hours_late"]):
        tries = CONFIG["max_attempts"]  # too late to post now: only check whether it went out
    try:
        if errs: raise InstagramError("; ".join(errs))
        uid = use_account(app.account)
        live = find_live(uid, post["caption"])  # never post the same thing twice
        if not live:
            if tries >= CONFIG["max_attempts"]: raise InstagramError("no attempts left")
            publish(uid, app, post)
            for _ in range(6):  # read the live post back and compare the caption
                live = find_live(uid, post["caption"])
                if live: break
                time.sleep(WAIT)
            else: raise InstagramError("posted, but the live caption doesn't match: look at the page")
    except (InstagramError, requests.RequestException) as err:
        msg = str(err) if isinstance(err, InstagramError) else type(err).__name__
        tries += 1
        save(post["id"], status="failed" if tries >= CONFIG["max_attempts"] else "retrying", attempts=tries, error=msg)
        print("PROBLEM", post["id"], msg); return 1
    save(post["id"], status="posted", media_id=live["id"], link=live["permalink"], error=None)
    print("POSTED", live["permalink"]); return 0

def main(dry):
    results = [run_app(a, dry) for a in apps()]  # a problem in one app never blocks the others
    return max(results, default=0)
if __name__ == "__main__": sys.exit(main("--dry-run" in sys.argv))
