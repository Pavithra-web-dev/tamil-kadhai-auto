# One-time: create the Claude login token and save it on GitHub for the weekly script writer.
$gh = 'D:\tools\gh\bin\gh.exe'
$repo = 'Pavithra-web-dev/tamil-kadhai-auto'
$env:PATH = [Environment]::GetEnvironmentVariable('PATH','User') + ';' + [Environment]::GetEnvironmentVariable('PATH','Machine')

if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
  Write-Host "Installing Claude Code (about 1 minute)..." -ForegroundColor Yellow
  npm install -g @anthropic-ai/claude-code
  $env:PATH = [Environment]::GetEnvironmentVariable('PATH','User') + ';' + [Environment]::GetEnvironmentVariable('PATH','Machine')
}

Write-Host ""
Write-Host "STEP 1: A browser page opens. Sign in as RK and click Authorize." -ForegroundColor Yellow
Write-Host "STEP 2: Copy the CODE the browser shows, come back here, right-click to paste, press Enter." -ForegroundColor Yellow
Write-Host ""
$out = claude setup-token | Tee-Object -Variable lines | Out-String
$tok = ([regex]::Match($out, 'sk-ant-oat[A-Za-z0-9_\-]+')).Value

if (-not $tok) {
  Write-Host ""
  Write-Host "Copy the long line starting with sk-ant-oat01- above (select it, Ctrl+C)," -ForegroundColor Yellow
  Write-Host "then right-click here to paste it and press Enter." -ForegroundColor Yellow
  $sec = Read-Host "Paste the token (it stays hidden)" -AsSecureString
  $tok = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)) -replace '\s', ''
}
if (-not $tok.StartsWith('sk-ant-oat')) {
  Write-Host "FAILED: no token found (it must start with sk-ant-oat). Run this again." -ForegroundColor Red
  exit 1
}

# Saved next to the other keys; Claude copies it to GitHub (its gh is signed in) and deletes this file.
$file = 'D:\tamil-kadhai\secrets\claude_token.txt'
[IO.File]::WriteAllText($file, $tok)
$tok = $null; Clear-Variable out, lines -ErrorAction SilentlyContinue
Write-Host "DONE - token saved. Tell Claude 'done'." -ForegroundColor Green
