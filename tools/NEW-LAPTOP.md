# Reconnect YouTube from any laptop (only if a "🔑 YouTube login expired" alert comes)

1. Install Python and GitHub CLI (`winget install Python.Python.3.12 GitHub.cli`), then `gh auth login` as Pavithra-web-dev.
2. `pip install google-auth-oauthlib`
3. Get `client_secret.json`: Google Cloud console → APIs & Services → Credentials → the Desktop OAuth client → Download JSON.
   Save it next to `tools/reconnect_youtube.py` as `client_secret.json` (never commit it).
4. In `reconnect_youtube.py` change `GH = r"D:\tools\gh\bin\gh.exe"` to `GH = "gh"`, then run `python tools/reconnect_youtube.py`.
   Choose theriyamapoita@gmail.com both times.

Everything else (writing, rendering, uploading, weekly reports) runs on GitHub and needs no computer.
Keys stored only in GitHub secrets: YT_TOKEN_JSON, ANALYTICS_TOKEN_JSON, CF_ACCOUNT_ID, CF_API_TOKEN,
GEMINI_API_KEY, CLAUDE_CODE_OAUTH_TOKEN, GOOGLE_CLIENT_SECRET_JSON (backup of client_secret.json).
