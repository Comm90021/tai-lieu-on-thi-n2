param([string]$Name, [string]$KyList)
# Opus 25/11: như lane.ps1 nhưng bỏ qua kỳ mà luồng khác đã ghi "BAT DAU <ky>" vào log (tránh 2 luồng cắt cùng một kỳ).
$Ky = $KyList -split '[,\s]+' | Where-Object { $_ }
$env:CAT_BO_KIEM_CU = '1'
$py = 'C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
$script = 'd:\N2\_xu_ly_nghe\scripts\cat_theo_moc.py'
$dir = 'd:\N2\_xu_ly_nghe\build\tmp_I'
$log = "$dir\$Name.log"
Set-Location 'd:\N2\_xu_ly_nghe\scripts'
foreach ($k in $Ky) {
    $taken = Select-String -Path "$dir\lane*.log" -Pattern "BAT DAU $k`$" -ErrorAction SilentlyContinue
    if ($taken) { "[$(Get-Date -Format s)] BO QUA $k (luong khac da nhan)" | Out-File -Append -Encoding utf8 $log; continue }
    "[$(Get-Date -Format s)] BAT DAU $k" | Out-File -Append -Encoding utf8 $log
    & $py -I -X utf8 $script $k 2>&1 | ForEach-Object { "$_" } | Out-File -Append -Encoding utf8 $log
    "[$(Get-Date -Format s)] XONG $k exit=$LASTEXITCODE" | Out-File -Append -Encoding utf8 $log
}
"[$(Get-Date -Format s)] HET LUONG" | Out-File -Append -Encoding utf8 $log
