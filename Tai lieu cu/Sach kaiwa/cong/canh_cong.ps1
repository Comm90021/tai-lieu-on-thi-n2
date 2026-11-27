# Canh cong\den\ : thoát và in danh sách ngay khi có file lệnh mới (Claude được báo khi lệnh này kết thúc)
param([int]$IntervalSec = 10, [int]$MaxMinutes = 55, [string[]]$BoQua = @())
$den = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'den'
$han = (Get-Date).AddMinutes($MaxMinutes)
while ((Get-Date) -lt $han) {
    $f = @(Get-ChildItem $den -Filter *.md -File | Where-Object { $BoQua -notcontains $_.Name } | Sort-Object Name)
    if ($f.Count) { Start-Sleep 2; $f | ForEach-Object FullName; exit 0 }
    Start-Sleep $IntervalSec
}
"HET_HAN_CANH"
