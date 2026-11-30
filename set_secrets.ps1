# Run this yourself once (after `gh auth login`). It copies the keys from D:\tamil-kadhai into
# the private repo's GitHub Actions secrets. The values are never printed.
$ErrorActionPreference = 'Stop'
$repo = 'Pavithra-web-dev/tamil-kadhai-auto'
$gh = 'D:\tools\gh\bin\gh.exe'
if (-not (Test-Path $gh)) { $gh = 'gh' }

Get-Content 'D:\tamil-kadhai\uploader\token.json' -Raw | & $gh secret set YT_TOKEN_JSON -R $repo
$cf = Get-Content 'D:\tamil-kadhai\secrets\cloudflare.txt' | Where-Object { $_.Trim() }
$cf[0].Trim() | & $gh secret set CF_ACCOUNT_ID -R $repo
$cf[1].Trim() | & $gh secret set CF_API_TOKEN -R $repo
if (Test-Path 'D:\tamil-kadhai\secrets\gemini_key.txt') {
  (Get-Content 'D:\tamil-kadhai\secrets\gemini_key.txt' | Select-Object -First 1).Trim() | & $gh secret set GEMINI_API_KEY -R $repo
}
& $gh secret list -R $repo
