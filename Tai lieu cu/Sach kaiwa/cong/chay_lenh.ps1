# Xử lý 1 file lệnh trong cong\den\ : gọi agy, ghi kết quả vào cong\di\, chuyển lệnh sang cong\xong\
param([Parameter(Mandatory)][string]$File, [int]$TimeoutSec = 2700)

$ErrorActionPreference = 'Stop'
$cong = Split-Path -Parent $MyInvocation.MyCommand.Path
$duAn = Split-Path -Parent $cong
$csv  = Join-Path $cong 'PHIEN_GEMINI.csv'
$utf8 = New-Object System.Text.UTF8Encoding($false)
[Console]::OutputEncoding = $utf8
$OutputEncoding = $utf8

$text  = [IO.File]::ReadAllText($File, $utf8)
$name  = Split-Path -Leaf $File
$vai   = if ($text -match '(?m)^\s*vai:\s*(\S+)') { $Matches[1].ToUpper() } else { '' }
$bai   = if ($text -match '(?m)^\s*bai:\s*(\S+)') { $Matches[1] } else { '' }
$phien = if ($text -match '(?m)^\s*phien:\s*(\S+)') { $Matches[1].ToLower() } else { 'tiep' }
$idx   = $text.IndexOf('nhiem_vu:')
$task  = if ($idx -ge 0) { $text.Substring($idx + 9).Trim() } else { '' }

function Ghi($trangThai, $convId, $body) {
    $out = @"
vai: $vai
bai: $bai
conversation_id: $convId
trang_thai: $trangThai
lenh: $name
thoi_gian: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
---
$body
"@
    [IO.File]::WriteAllText((Join-Path $cong "di\$name"), $out, $utf8)
    Move-Item -Force $File (Join-Path $cong "xong\$name")
    "$trangThai $name"
}

if ($vai -notmatch '^G[1-4]$' -or -not $task) {
    return Ghi 'LOI' '' "Lệnh sai định dạng: cần 'vai: G1..G4' và 'nhiem_vu:'. Xem HUONG_DAN_CHO_SOL.md."
}

# phiên cũ của vai
$rows = @(Import-Csv $csv -Encoding UTF8)
$cur  = $rows | Where-Object vai -eq $vai | Select-Object -Last 1
# Gửi thẳng vào Antigravity đang mở (hội thoại hiện trong khung Agent) qua ask-gemini.ps1
$ask = 'C:\Users\user\.claude\scripts\ask-gemini.ps1'
$pf  = Join-Path $env:TEMP "kaiwa_$([guid]::NewGuid().ToString('N')).md"
[IO.File]::WriteAllText($pf, "[Vai $vai, bai $bai, thu muc du an: $duAn]`n$task", $utf8)
$a = @('-NoProfile','-ExecutionPolicy','Bypass','-File',$ask,'-PromptFile',$pf,'-Model','flash','-TimeoutSec',"$TimeoutSec")
if ($phien -ne 'moi' -and $cur -and $cur.conversation_id) { $a += @('-ConversationId', $cur.conversation_id) }
else { $a += @('-Title', "$vai bai $bai") }
$ErrorActionPreference = 'Continue'
$raw = (& powershell @a 2>&1 | Out-String)
$ErrorActionPreference = 'Stop'
Remove-Item $pf -ErrorAction SilentlyContinue

$convId = if ($raw -match 'CONVERSATION_ID:\s*([0-9a-f-]{36})') { $Matches[1] } else { '' }
$st     = if ($raw -match 'TRANG_THAI:\s*(.+)') { $Matches[1].Trim() } else { '' }
$status = switch -regex ($st) { '^XONG' { 'XONG' } '^CHO_NGUOI' { 'CHO_DUYET_TRONG_ANTIGRAVITY' } '^TIMEOUT' { 'HET_GIO' } default { 'LOI' } }
if ($status -eq 'LOI' -and $raw -match '503|UNAVAILABLE|capacity') { $status = 'LOI_503' }
$i = $raw.IndexOf('----- TRA LOI CUA GEMINI -----')
$resp = if ($i -ge 0) { $raw.Substring($i + 30).Trim() } else { $raw.Trim() }

if ($convId) {
    $rows = @($rows | Where-Object vai -ne $vai) + [pscustomobject]@{ vai = $vai; conversation_id = $convId; cap_nhat = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') }
    $rows | Export-Csv $csv -NoTypeInformation -Encoding UTF8
}
Ghi $status $convId $resp
