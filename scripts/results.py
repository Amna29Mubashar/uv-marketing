"""Saves how each account's posts did, so next week's plan can learn from it."""
import sys
from datetime import datetime, timezone
from apps import ROOT, apps, load, store
from instagram import InstagramError, call, use_account

ours = {v["media_id"]: f"{a.slug}/{k}" for a in apps() for k, v in load(a.dir / "log.json").items() if v.get("media_id")}
bad = 0
for name in sorted({a.account for a in apps()}):
    try:
        uid = use_account(name); rows = []
        for m in call("GET", f"{uid}/media", fields="id,caption,permalink,timestamp,media_product_type,like_count,comments_count", limit=50).get("data", []):
            row = {"post": ours.get(m["id"]), "link": m["permalink"], "date": m["timestamp"], "kind": m.get("media_product_type"),
                   "first_line": (m.get("caption") or "").split("\n")[0], "likes": m.get("like_count"), "comments": m.get("comments_count")}
            try:
                for i in call("GET", f"{m['id']}/insights", metric="reach,views,saved,shares").get("data", []): row[i["name"]] = i["values"][0]["value"]
            except InstagramError as err: row["note"] = str(err)
            rows.append(row)
        followers = call("GET", "me", fields="followers_count").get("followers_count")
        (ROOT / "results").mkdir(exist_ok=True)
        store(ROOT / "results" / f"{name}.json", {"checked": datetime.now(timezone.utc).isoformat(timespec="seconds"), "followers": followers, "posts": rows})
        print(name, "saved", len(rows), "posts")
    except InstagramError as err: print("PROBLEM", name, err); bad = 1
sys.exit(bad)
