"""Turns posts' words into finished images, using each app's own design.py.  python scripts/render.py [post-id ...]"""
import importlib.util, json, sys
from playwright.sync_api import sync_playwright
from apps import all_posts

def main(ids):
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for app, f, post in all_posts():
            if "template" not in post or (ids and post["id"] not in ids): continue
            spec = importlib.util.spec_from_file_location("design", app.dir / "design.py")
            D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
            files = []
            for n, body in enumerate(D.TEMPLATES[post["template"]](post["data"]), 1):
                pg.set_content(f"<meta charset=utf-8><style>{D.CSS}</style>{body}")
                pg.evaluate("document.fonts.ready")
                # refuse to save a picture whose text does not fit
                bad = pg.evaluate("""()=>{const m=document.querySelector('main'),s=m.children[1].getBoundingClientRect(),h=m.children[0].getBoundingClientRect(),f=m.children[2].getBoundingClientRect();
                  return m.scrollHeight>1350||s.top<h.bottom+16||s.bottom>f.top-16||[...m.querySelectorAll('h1,p,.card')].some(x=>x.getBoundingClientRect().right>1080-60)}""")
                if bad: sys.exit(f"{post['id']} picture {n}: text doesn't fit. Shorten it and render again.")
                rel = f"{post['id']}-{n}.jpg"
                pg.screenshot(path=app.dir / "media" / rel, type="jpeg", quality=94)
                files.append(rel)
            post["media"] = files
            f.write_text(json.dumps(post, indent=2, ensure_ascii=False) + "\n")
            print("rendered", app.slug, post["id"], len(files))
        b.close()
if __name__ == "__main__": main(sys.argv[1:])
