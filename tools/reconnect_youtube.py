"""Reconnect YouTube (upload + analytics) and update the GitHub secrets.
Run:  python reconnect_youtube.py
Three Google pages open one after another: pick theriyamapoita@gmail.com (Tamil channel) the first two times
and the Ancient Indian Tales channel the third time,
click Advanced -> Go to app (unsafe) if shown -> Continue."""
import os, subprocess
from google_auth_oauthlib.flow import InstalledAppFlow

HERE = os.path.dirname(os.path.abspath(__file__))
SECRET = os.path.join(HERE, "client_secret.json")
GH = r"D:\tools\gh\bin\gh.exe"
REPO = "Pavithra-web-dev/tamil-kadhai-auto"
EN_REPO = "Pavithra-web-dev/ancient-indian-tales"
JOBS = [
    ("token.json", "YT_TOKEN_JSON", ["https://www.googleapis.com/auth/youtube"]),
    ("analytics_token.json", "ANALYTICS_TOKEN_JSON",
     ["https://www.googleapis.com/auth/yt-analytics.readonly",
      "https://www.googleapis.com/auth/youtube.readonly"]),
    # 3rd sign-in: when Google asks "choose an account or brand account", pick ANCIENT INDIAN TALES
    ("token_en.json", "YT_TOKEN_JSON@" + EN_REPO, ["https://www.googleapis.com/auth/youtube"]),
    ("token_shop.json", "YT_SHOP_TOKEN_JSON", ["https://www.googleapis.com/auth/youtube"]),
]
# python reconnect_youtube.py shop  -> only the shop channel (names: tamil, analytics, english, shop)
import sys as _s
_pick = {"tamil": 0, "analytics": 1, "english": 2, "shop": 3}
if len(_s.argv) > 1:
    JOBS = [JOBS[_pick[a]] for a in _s.argv[1:]]
for fname, secret, scopes in JOBS:
    who = ("the ANCIENT INDIAN TALES channel" if "@" in secret else
           "the SHOP channel" if "SHOP" in secret else "theriyamapoita@gmail.com (Tamil channel)")
    print(f"\n== Sign in for {secret}: choose {who} ==")
    creds = InstalledAppFlow.from_client_secrets_file(SECRET, scopes).run_local_server(
        port=0, prompt="consent select_account", access_type="offline")
    path = os.path.join(HERE, fname)
    with open(path, "w") as f:
        f.write(creds.to_json())
    with open(path, "rb") as f:
        name, _, repo = secret.partition("@")
        r = subprocess.run([GH, "secret", "set", name, "-R", repo or REPO], stdin=f)
    print(f"{secret}: {'updated in GitHub' if r.returncode == 0 else 'GitHub update FAILED'}")
print("\nDone. You can close this window.")
