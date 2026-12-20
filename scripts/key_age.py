"""Prints the accounts whose Instagram key will expire soon."""
from datetime import date
from apps import ACCOUNTS, CONFIG
print(", ".join(n for n, a in ACCOUNTS.items() if a["token_created"] and (date.today() - date.fromisoformat(a["token_created"])).days >= CONFIG["token_warn_after_days"]))
