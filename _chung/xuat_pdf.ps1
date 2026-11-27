<#
.SYNOPSIS
  Xuat PDF tu trang tinh (Edge headless). Dung chung cho trang 32 de va trang nghe.
.EXAMPLE
  .\xuat_pdf.ps1 -Trang "d:\N2\JLPT N2 - 32 đề web" -De n2-2026-07
  .\xuat_pdf.ps1 -Trang "d:\N2\JLPT N2 - 32 đề web" -TatCa
  .\xuat_pdf.ps1 -Trang "d:\N2\JLPT N2 - 32 đề web" -Hash "#/ky/n2-2026-07" -Out "d:\tmp\ky.pdf"
#>
param(
  [Parameter(Mandatory = $true)][string]$Trang,   # thu muc trang (chua index.html)
  [string]$De,                                    # exam id, vd n2-2026-07 (hash = #/de/<id>)
  [switch]$TatCa,                                 # xuat moi de trong <Trang>\data\n2-*.js
  [string]$Hash,                                  # hash tuy y, vd "#/ky/n2-2026-07" (thay cho -De)
  [string]$Query = "?print=1",                    # query truoc hash
  [string]$Out,                                   # duong dan PDF (mac dinh <Trang>\pdf\<ten>.pdf)
  [int]$Budget = 8000,                            # virtual-time-budget (ms) cho JS chay xong
  [switch]$Gon                                    # ban gon: them &gon=1 (bo loi giai web, ly do sai); ten file co hau to -gon
)
$ErrorActionPreference = "Stop"
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if (-not (Test-Path $edge)) { $edge = "C:\Program Files\Microsoft\Edge\Application\msedge.exe" }
$index = Join-Path $Trang "index.html"
if (-not (Test-Path -LiteralPath $index)) { throw "Khong thay $index" }
$base = ([Uri](Resolve-Path -LiteralPath $index).Path).AbsoluteUri   # da ma hoa dau/khoang trang
$pdfDir = Join-Path $Trang "pdf"
if ($Gon) { $Query = $Query + "&gon=1" }

function Export-One([string]$h, [string]$name, [string]$dest) {
  if (-not $dest) {
    New-Item -ItemType Directory -Force -Path $pdfDir | Out-Null
    $suffix = ""; if ($Gon) { $suffix = "-gon" }
    $dest = Join-Path $pdfDir ($name + $suffix + ".pdf")
  } else {
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
  }
  if (Test-Path -LiteralPath $dest) { Remove-Item -LiteralPath $dest -Force }
  $url = $base + $Query + $h
  $argList = @("--headless", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=$Budget",
    "--print-to-pdf=`"$dest`"", "`"$url`"")
  Start-Process -FilePath $edge -ArgumentList $argList -Wait -NoNewWindow -RedirectStandardError (Join-Path $env:TEMP "edge_pdf_err.txt")
  $deadline = (Get-Date).AddSeconds(30)
  while (-not (Test-Path -LiteralPath $dest) -and (Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 300 }
  if (Test-Path -LiteralPath $dest) {
    "{0}  {1:N0} KB" -f $dest, ((Get-Item -LiteralPath $dest).Length / 1KB)
  } else { Write-Warning "Khong tao duoc $dest" }
}

if ($TatCa) {
  $ids = Get-ChildItem -LiteralPath (Join-Path $Trang "data") -Filter "n2-*.js" | ForEach-Object { $_.BaseName } | Sort-Object
  foreach ($id in $ids) { Export-One ("#/de/" + $id) $id $null }
} elseif ($De) {
  Export-One ("#/de/" + $De) $De $Out
} elseif ($Hash) {
  $name = ($Hash -replace '[^A-Za-z0-9\-]+', '_').Trim('_')
  Export-One $Hash $name $Out
} else {
  throw "Can -De <id>, -TatCa hoac -Hash <hash>"
}
