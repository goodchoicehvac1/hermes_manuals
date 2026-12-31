# Hermes morning briefing job (weekdays 07:00 KST -> Slack #아침브리핑)
$ErrorActionPreference = "Stop"
$h = Join-Path $env:LOCALAPPDATA "hermes"
$prompt = (Get-Content -Raw -Encoding UTF8 (Join-Path $h "morning_brief\prompt.txt")).Trim()
hermes cron create "0 7 * * 1-5" $prompt --name "morning-brief" --deliver "slack:C0D12T3GKUK" --script "morning_brief_data.py" --timezone "Asia/Seoul"
hermes cron list
