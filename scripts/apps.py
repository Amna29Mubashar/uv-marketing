"""Finds the app folders. Folders starting with _ and apps marked inactive are ignored."""
import json
from dataclasses import dataclass
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
ACCOUNTS = json.loads((ROOT / "accounts.json").read_text())

@dataclass
class App:
    slug: str
    dir: Path
    account: str

def apps():
    for d in sorted((ROOT / "apps").iterdir()):
        if d.name.startswith("_") or not (d / "app.json").exists(): continue
        a = json.loads((d / "app.json").read_text())
        if not a["active"]: continue
        if a["account"] not in ACCOUNTS: raise SystemExit(f"{d.name}: account '{a['account']}' is not in accounts.json")
        yield App(d.name, d, a["account"])

def all_posts():
    for app in apps():
        for f in sorted((app.dir / "posts").glob("*.json")): yield app, f, json.loads(f.read_text())

def load(path): return json.loads(path.read_text()) if path.exists() else {}
def store(path, data): path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
