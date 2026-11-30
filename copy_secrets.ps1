# Puts each key on the clipboard one at a time and opens its GitHub page.
# On each page: click in the "Value" box, press Ctrl+V, click "Update secret". Then come back here and press Enter.
# Nothing is printed; the clipboard is cleared at the end.
$repo = 'https://github.com/Pavithra-web-dev/tamil-kadhai-auto/settings/secrets/actions'
$cf = Get-Content 'D:\tamil-kadhai\secrets\cloudflare.txt' | Where-Object { $_.Trim() }
$items = [ordered]@{
  'YT_TOKEN_JSON'  = (Get-Content 'D:\tamil-kadhai\uploader\token.json' -Raw).Trim()
  'CF_ACCOUNT_ID'  = $cf[0].Trim()
  'CF_API_TOKEN'   = $cf[1].Trim()
  'GEMINI_API_KEY' = (Get-Content 'D:\tamil-kadhai\secrets\gemini_key.txt' | Select-Object -First 1).Trim()
}
$n = 0
foreach ($name in $items.Keys) {
  $n++
  Set-Clipboard -Value $items[$name]
  Start-Process "$repo/$name"
  Write-Host ""
  Write-Host "[$n/4] $name is now on your clipboard. A GitHub page opened for it." -ForegroundColor Yellow
  Write-Host "      On that page: click in the Value box, press Ctrl+V, click 'Update secret'."
  Read-Host "      Then press Enter here for the next one"
}
Set-Clipboard -Value ' '
Write-Host "All 4 done. Clipboard cleared. Tell Claude 'done'." -ForegroundColor Green
