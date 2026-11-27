# Opus 25/11: vòng lặp chốt — kỳ nào có build\kiem_moc\<ky>.json mới hơn build\kiem_cuoi\<ky>.json
# (và mới hơn mọi mp3 của kỳ, tức đã kiểm lại sau khi cắt) thì chạy validate_nghe + kiem_cuoi.
# Dừng khi đủ 32 kỳ ĐẠT hoặc quá giờ hạn.
param([string]$Han = '08:25')
$scripts = 'd:\N2\_xu_ly_nghe\scripts'
$cpy = 'C:\Users\user\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
$log = 'd:\N2\_xu_ly_nghe\build\kiem_cuoi\chot_vong.log'
Set-Location $scripts
$kys = Get-ChildItem d:\N2\_xu_ly_nghe\build\items -Filter 'n2-*.json' | Where-Object { $_.Name -match '^n2-\d{4}-\d{2}\.json$' } | ForEach-Object { $_.BaseName.Substring(3) }
while ($true) {
    $dat = 0
    foreach ($k in $kys) {
        $km = "d:\N2\_xu_ly_nghe\build\kiem_moc\$k.json"
        $kc = "d:\N2\_xu_ly_nghe\build\kiem_cuoi\$k.json"
        if (-not (Test-Path $km)) { continue }
        # kỳ trong danh sách cắt lại mà chưa có bản cắt mới (chưa "published") -> chờ, đừng kiểm bản cũ
        $nghi = @('2018-12','2016-12','2016-07','2012-12','2013-12','2015-07','2020-12','2014-12','2013-07','2011-07','2018-07','2019-12','2014-07','2010-12','2011-12')
        $pub = "d:\N2\_xu_ly_nghe\build\tmp_I\$k\publication.json"
        if ($nghi -contains $k -and -not ((Test-Path $pub) -and ((Get-Content -Raw $pub) -match 'published'))) { continue }
        $tm = (Get-Item $km).LastWriteTime
        $newestMp3 = (Get-ChildItem "d:\N2\JLPT N2 - 32 đề web\audio\$k" -Filter *.mp3 | Measure-Object LastWriteTime -Maximum).Maximum
        if ($newestMp3 -gt $tm) { continue }   # đang cắt lại / chưa kiểm lại
        if ((Test-Path $kc) -and ((Get-Item $kc).LastWriteTime -gt $tm)) {
            if ((Get-Content -Raw -Encoding UTF8 $kc) -match '"ket_qua":\s*"DAT"') { $dat++ }
            continue
        }
        $v = (& $cpy -X utf8 validate_nghe.py $k | Select-Object -Last 1)
        $ok = $v -match '"errors": \[\]'
        "[$(Get-Date -Format s)] $k validate=" + $(if ($ok) { 'OK' } else { $v.Substring(0, [Math]::Min(200, $v.Length)) }) | Out-File -Append -Encoding utf8 $log
        $line = (& py -I -X utf8 kiem_cuoi.py $k 2>&1 | Select-String "^$k" | Select-Object -Last 1)
        "[$(Get-Date -Format s)] $line" | Out-File -Append -Encoding utf8 $log
        if (-not $ok) { "[$(Get-Date -Format s)] $k CANH BAO: validator con loi" | Out-File -Append -Encoding utf8 $log }
    }
    "[$(Get-Date -Format s)] tong DAT=$dat/32" | Out-File -Append -Encoding utf8 $log
    if ($dat -ge 32) { break }
    if ((Get-Date) -gt [datetime]::ParseExact($Han, 'HH:mm', $null)) { break }
    Start-Sleep -Seconds 60
}
