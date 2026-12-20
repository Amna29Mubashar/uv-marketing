"""Small helper for talking to Instagram. The key comes from GitHub's locked storage, never from a file."""
import os
import requests
from apps import ACCOUNTS, CONFIG
HOST = os.environ.get("IG_HOST", "https://graph.instagram.com")
class InstagramError(Exception): pass
_key = None  # the key of the account in use

def call(method, path, **params):
    try:
        r = requests.request(method, f"{HOST}/{CONFIG['api_version']}/{path}", timeout=60,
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
    me = call("GET", "me", fields="user_id,username")
    want = a["instagram_username"].lstrip("@").lower()
    if not want or me["username"].lower() != want:
        raise InstagramError(f"Key belongs to @{me['username']} but accounts.json says '@{want}'. Stopped.")
    return me["user_id"]
