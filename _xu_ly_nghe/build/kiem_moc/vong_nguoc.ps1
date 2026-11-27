# Opus 25/11: kiểm đầu-file các kỳ không cắt lại, đi từ cũ -> mới (thợ K đi mới -> cũ); bỏ qua kỳ đã có json.
$py = 'C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
Set-Location 'd:\N2\_xu_ly_nghe\scripts'
$log = 'd:\N2\_xu_ly_nghe\build\kiem_moc\vong_nguoc.log'
foreach ($k in '2010-07','2012-07','2015-12','2017-07','2017-12','2019-07','2021-07','2021-12','2022-07','2022-12','2023-07') {
    if (Test-Path "d:\N2\_xu_ly_nghe\build\kiem_moc\$k.json") { "$k da co, bo qua" | Out-File -Append -Encoding utf8 $log; continue }
    # tránh trùng với K: nếu thư mục wav của kỳ đã có (K đang làm) thì bỏ qua
    if (Test-Path "d:\N2\_xu_ly_nghe\build\kiem_moc\wav\$k") { "$k K dang lam, bo qua" | Out-File -Append -Encoding utf8 $log; continue }
    "[$(Get-Date -Format s)] $k" | Out-File -Append -Encoding utf8 $log
    & $py -I -X utf8 kiem_moc_cat.py $k 2>&1 | Select-Object -Last 1 | Out-File -Append -Encoding utf8 $log
}
"HET" | Out-File -Append -Encoding utf8 $log
