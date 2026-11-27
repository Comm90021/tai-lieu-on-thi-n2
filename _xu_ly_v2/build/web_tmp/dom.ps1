$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$base = "file:///d:/N2/JLPT%20N2%20-%2032%20%C4%91%E1%BB%81%20web/index.html"
$tmp = "d:\N2\_xu_ly_v2\build\web_tmp\dom_out.html"
foreach ($t in @("#/dang/kanji-yomi", "#/dang/dokkai-jouhou", "#/dang/bunpou-star", "#/sao", "#/tim?q=%E6%BF%83%E3%81%84", "#/de/n2-2023-07/dokkai", "#/de/n2-2010-07/bunpou/45")) {
  Start-Process -FilePath $edge -ArgumentList @("--headless", "--disable-gpu", "--virtual-time-budget=20000", "--dump-dom", "`"$($base + $t)`"") -Wait -NoNewWindow -RedirectStandardOutput $tmp -RedirectStandardError "$tmp.err"
  $s = Get-Content -Raw -Encoding UTF8 $tmp
  $q = ([regex]::Matches($s, 'class="q( read)?"')).Count
  $m = ([regex]::Matches($s, '<mark')).Count
  $c = ([regex]::Matches($s, 'class="hit card"')).Count
  "{0}  q={1} mark={2} hits={3} len={4}" -f $t, $q, $m, $c, $s.Length
}
