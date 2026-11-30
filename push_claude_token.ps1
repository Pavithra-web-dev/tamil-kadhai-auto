# Copies D:\tamil-kadhai\secrets\claude_token.txt into the repo secret, then deletes the file. Prints no value.
$ErrorActionPreference = 'Stop'
$file = 'D:\tamil-kadhai\secrets\claude_token.txt'
$tok = ([IO.File]::ReadAllText($file)) -replace '\s', ''
if (-not $tok.StartsWith('sk-ant-oat')) { throw "file does not hold a Claude token ($($tok.Length) chars)" }
[IO.File]::WriteAllText("$file.tmp", $tok)   # BOM-free, no newline
cmd /c "D:\tools\gh\bin\gh.exe secret set CLAUDE_CODE_OAUTH_TOKEN -R Pavithra-web-dev/tamil-kadhai-auto < `"$file.tmp`""
if ($LASTEXITCODE) { throw "gh secret set failed" }
Remove-Item $file, "$file.tmp" -Force
& 'D:\tools\gh\bin\gh.exe' secret list -R Pavithra-web-dev/tamil-kadhai-auto
