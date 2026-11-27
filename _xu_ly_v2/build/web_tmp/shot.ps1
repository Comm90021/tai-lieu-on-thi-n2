param([string]$Hash, [string]$Out, [string]$Size = "1366,900", [string]$Query = "")
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$base = "file:///d:/N2/JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html"
$url = $base + $Query + $Hash
& $edge --headless --disable-gpu --hide-scrollbars --window-size=$Size --virtual-time-budget=8000 --screenshot="d:\N2\_xu_ly_v2\build\web_tmp\$Out" $url | Out-Null
(Get-Item "d:\N2\_xu_ly_v2\build\web_tmp\$Out").Length
