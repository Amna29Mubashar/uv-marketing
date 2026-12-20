"""Safety check on every planned post. Runs before you approve and again before publishing."""
import json, re, sys
from datetime import datetime
from PIL import Image
from apps import all_posts

def problems(post, folder):
    out = []
    cap = post.get("caption", "")
    if not cap.strip(): out.append("caption is empty")
    if len(cap) > 2200: out.append("caption is over 2,200 characters")
    if len(re.findall(r"#\w+", cap)) > 5: out.append("more than 5 hashtags")
    if "%23" in cap: out.append("hashtag is encoded as %23")
    try:
        if datetime.fromisoformat(post["publish_at"]).tzinfo is None: out.append("publish_at has no time zone")
    except (KeyError, ValueError): out.append("publish_at is missing or not a date")
    media = post.get("media", [])
    if not media: out.append("no media: run scripts/render.py")
    kind = post.get("type")
    if kind not in ("image", "carousel", "reel"): out.append("type must be image, carousel or reel")
    if kind in ("image", "reel") and len(media) != 1: out.append(f"{kind} needs exactly 1 file")
    if kind == "carousel" and not 2 <= len(media) <= 10: out.append("carousel needs 2 to 10 pictures")
    for m in media:
        f = (folder / "media" / m).resolve()
        if f.parent != folder / "media" or not f.is_file(): out.append(f"{m} is missing from media/"); continue
        if kind == "reel":
            if f.suffix.lower() != ".mp4": out.append(f"{m} must be .mp4")
            continue
        with Image.open(f) as im:
            if im.format != "JPEG": out.append(f"{m} must be a JPEG")
            if not 0.8 <= im.width / im.height <= 1.91: out.append(f"{m} is the wrong shape (use 1080x1350)")
        if f.stat().st_size > 8_000_000: out.append(f"{m} is over 8 MB")
    return out

def main():
    bad = 0; caps = set(); words = set()
    for app, f, p in all_posts():
        errs = problems(p, app.dir)
        if p.get("id") != f.stem: errs.append("id must match the file name")
        if p.get("caption") in caps: errs.append("same caption as another post")
        key = json.dumps(p.get("data"), sort_keys=True).lower()
        if p.get("data") and key in words: errs.append("same content as another post")
        caps.add(p.get("caption")); words.add(key)
        print(("OK   " if not errs else "FIX  ") + app.slug + "/" + f.name, *("- " + x for x in errs), sep="\n     " if errs else " ")
        bad += bool(errs)
    sys.exit(1 if bad else 0)
if __name__ == "__main__": main()
