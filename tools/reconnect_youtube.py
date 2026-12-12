"""Reconnect YouTube (upload + analytics) and update the GitHub secrets.
Run:  python reconnect_youtube.py
Two Google pages open one after another: pick theriyamapoita@gmail.com both times,
click Advanced -> Go to app (unsafe) if shown -> Continue."""
import os, subprocess
from google_auth_oauthlib.flow import InstalledAppFlow

HERE = os.path.dirname(os.path.abspath(__file__))
SECRET = os.path.join(HERE, "client_secret.json")
GH = r"D:\tools\gh\bin\gh.exe"
REPO = "Pavithra-web-dev/tamil-kadhai-auto"
JOBS = [
    ("token.json", "YT_TOKEN_JSON", ["https://www.googleapis.com/auth/youtube"]),
    ("analytics_token.json", "ANALYTICS_TOKEN_JSON",
     ["https://www.googleapis.com/auth/yt-analytics.readonly",
      "https://www.googleapis.com/auth/youtube.readonly"]),
]
for fname, secret, scopes in JOBS:
    print(f"\n== Sign in for {secret} (choose theriyamapoita@gmail.com) ==")
    creds = InstalledAppFlow.from_client_secrets_file(SECRET, scopes).run_local_server(
        port=0, prompt="consent", access_type="offline")
    path = os.path.join(HERE, fname)
    with open(path, "w") as f:
        f.write(creds.to_json())
    with open(path, "rb") as f:
        r = subprocess.run([GH, "secret", "set", secret, "-R", REPO], stdin=f)
    print(f"{secret}: {'updated in GitHub' if r.returncode == 0 else 'GitHub update FAILED'}")
print("\nDone. You can close this window.")
