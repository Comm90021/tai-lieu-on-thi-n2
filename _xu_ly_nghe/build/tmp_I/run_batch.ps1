$work = $PSScriptRoot
$build = Split-Path $work
$script = Join-Path (Split-Path $build) 'scripts/cat_theo_moc.py'
$python = 'C:/Users/user/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
$first = @('2018-12','2016-12','2016-07','2012-12','2013-12','2015-07','2020-12',
    '2014-12','2013-07','2011-07','2018-07','2019-12','2014-07','2010-12','2011-12')
$rest = Get-ChildItem -LiteralPath (Join-Path $build 'items') -Filter 'n2-*.json' |
    Where-Object { $_.Name -match '^n2-\d{4}-\d{2}\.json$' } |
    ForEach-Object { $_.BaseName.Substring(3) } |
    Where-Object { $_ -notin $first } | Sort-Object
$inFlight = @{
    '2018-12' = (Get-Process -Id 6684 -ErrorAction SilentlyContinue | Where-Object ProcessName -eq 'python')
    '2016-12' = (Get-Process -Id 29472 -ErrorAction SilentlyContinue | Where-Object ProcessName -eq 'python')
    '2012-12' = (Get-Process -Id 27964 -ErrorAction SilentlyContinue | Where-Object ProcessName -eq 'python')
    '2013-12' = (Get-Process -Id 22824 -ErrorAction SilentlyContinue | Where-Object ProcessName -eq 'python')
}
$log = Join-Path $work 'batch.log'
foreach ($ky in ($first + @($rest))) {
    "[$(Get-Date -Format s)] $ky" | Tee-Object -FilePath $log -Append
    $pending = $inFlight[$ky]
    if ($null -ne $pending -and -not $pending.HasExited) {
        Wait-Process -InputObject $pending -ErrorAction SilentlyContinue
    }
    & $python -I -X utf8 $script $ky 2>&1 | Tee-Object -FilePath $log -Append
    "[$(Get-Date -Format s)] $ky exit=$LASTEXITCODE" | Tee-Object -FilePath $log -Append
}
