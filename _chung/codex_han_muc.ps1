# In hạn mức Codex còn lại, lấy từ log phiên trong ~\.codex\sessions.
# Chọn bản ghi "rate_limits" có timestamp mới nhất (không theo giờ sửa file).
# Tham số -Log <file>: log stdout của phiên codex exec vừa chạy, để bắt lỗi "hit your usage limit"
# (phiên chạm giới hạn thường không ghi được rate_limits mới vào sessions).
# Chạy: powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\user\.claude\scripts\codex_han_muc.ps1 [-Log <file>]
param([string]$Log = "")
function To-Local([long]$s) { ([DateTimeOffset]::FromUnixTimeSeconds($s)).ToLocalTime().ToString('dd/MM HH:mm') }
$best = $null; $bestTs = ""
$files = Get-ChildItem "$env:USERPROFILE\.codex\sessions" -Recurse -Filter *.jsonl | Sort-Object LastWriteTime -Descending | Select-Object -First 30
foreach ($f in $files) {
    $hit = Select-String -Path $f.FullName -Pattern '"rate_limits":\{"limit_id":"codex"[^}]*?"primary":\{' | Select-Object -Last 1
    if (-not $hit) { continue }
    $ts = [regex]::Match($hit.Line, '"timestamp":"([^"]+)"').Groups[1].Value
    if ($ts -gt $bestTs) { $bestTs = $ts; $best = $hit.Line }
}
if ($best) {
    $m = [regex]::Match($best, '"primary":\{"used_percent":([\d.]+),"window_minutes":(\d+),"resets_at":(\d+)\},"secondary":\{"used_percent":([\d.]+),"window_minutes":(\d+),"resets_at":(\d+)\}')
    if ($m.Success) {
        $p = [double]$m.Groups[1].Value; $w = [double]$m.Groups[4].Value
        "Han muc Codex (ban ghi luc $bestTs UTC)"
        '  Cua so 5 gio : da dung {0}% -> con {1}% (dat lai {2})' -f $p, (100 - $p), (To-Local $m.Groups[3].Value)
        '  Tuan         : da dung {0}% -> con {1}% (dat lai {2})' -f $w, (100 - $w), (To-Local $m.Groups[6].Value)
    }
} else { 'Khong tim thay ban ghi rate_limits.' }
if ($Log -and (Test-Path $Log)) {
    $lim = Select-String -Path $Log -Pattern 'hit your usage limit' | Select-Object -Last 1
    if ($lim) { '  CANH BAO: phien vua chay da CHAM GIOI HAN -> ' + ($lim.Line -replace '.*(try again at [^.]+).*', '$1') }
}
