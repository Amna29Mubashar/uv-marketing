"""Small helper for talking to Instagram. The key comes from GitHub's locked storage, never from a file."""
import os
import requests
from apps import ACCOUNTS, CONFIG

def old_style(): return (_key or "").startswith("IG")  # older "Instagram login" keys start with IG, newer "Unified login" ones don't
def host(): return os.environ.get("IG_HOST") or ("https://graph.instagram.com" if old_style() else "https://graph.facebook.com")

class InstagramError(Exception): pass
_key = None  # the key of the account in use

def call(method, path, **params):
    try:
        r = requests.request(method, f"{host()}/{CONFIG['api_version']}/{path}", timeout=60,
            headers={"Authorization": "Bearer " + (_key or "")},
            **({"data": params} if method == "POST" else {"params": params}))
        body = r.json()
    except (requests.RequestException, ValueError) as err:
        raise InstagramError(f"{path}: {type(err).__name__}") from None
    if r.status_code >= 400 or "error" in body:
        err = body.get("error", {})
        raise InstagramError(f"{path}: {err.get('message', r.status_code)} (code {err.get('code')})")
    return body

def use_account(name):
    """Switch to one account, and stop if the key belongs to a different page."""
    global _key
    a = ACCOUNTS[name]; _key = os.environ.get(a["secret"])
    if not _key: raise InstagramError(f"No key saved for {name}: add the GitHub secret {a['secret']}")
    if old_style():
        me = call("GET", "me", fields="user_id,username")
        found = {me["username"].lower(): me["user_id"]}
    else:
        rows = call("GET", "me/assigned_instagram_accounts", fields="id,username").get("data", [])
        found = {r["username"].lower(): r["id"] for r in rows}
    want = a["instagram_username"].lstrip("@").lower()
    if not want or want not in found:
        raise InstagramError(f"Key belongs to {', '.join('@' + n for n in found) or 'no page'} but accounts.json says '@{want}'. Stopped.")
    return found[want]
