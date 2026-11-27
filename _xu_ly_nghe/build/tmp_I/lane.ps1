param([string]$Name, [string]$KyList)
$Ky = $KyList -split '[,\s]+' | Where-Object { $_ }
# Opus 25/11: chạy cat_theo_moc.py tuần tự cho một luồng kỳ (tiếp quản sau khi Codex I hết hạn mức).
$env:CAT_BO_KIEM_CU = '1'
$py = 'C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
$script = 'd:\N2\_xu_ly_nghe\scripts\cat_theo_moc.py'
$log = "d:\N2\_xu_ly_nghe\build\tmp_I\$Name.log"
Set-Location 'd:\N2\_xu_ly_nghe\scripts'
foreach ($k in $Ky) {
    "[$(Get-Date -Format s)] BAT DAU $k" | Out-File -Append -Encoding utf8 $log
    & $py -I -X utf8 $script $k 2>&1 | ForEach-Object { "$_" } | Out-File -Append -Encoding utf8 $log
    "[$(Get-Date -Format s)] XONG $k exit=$LASTEXITCODE" | Out-File -Append -Encoding utf8 $log
}
"[$(Get-Date -Format s)] HET LUONG" | Out-File -Append -Encoding utf8 $log
