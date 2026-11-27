# Chạy bằng PowerShell 7 từ thư mục bất kỳ.
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$utf8 = [Text.UTF8Encoding]::new($false)
$lines = Get-Content -LiteralPath (Join-Path $project 'KE_HOACH_KAIWA.md') -Encoding utf8
$records = @(Import-Csv -LiteralPath (Join-Path $project 'TIEN_DO_KAIWA.csv') -Encoding utf8)
$rows = @($lines | Where-Object { $_ -match '^\| \d{2}\. ' })

if ($rows.Count -ne 20 -or $records.Count -ne 100) {
    throw 'Mục lục phải có 20 chủ đề và bảng tiến độ phải có 100 bài.'
}

$topics = for ($i = 0; $i -lt $rows.Count; $i++) {
    $columns = $rows[$i].Split('|')
    $ids = @([regex]::Matches($columns[2], '(?:^\s*| · )(\d{2,3}) ') | ForEach-Object { $_.Groups[1].Value })
    if ($ids.Count -ne 5) { throw "Chủ đề $($i + 1) phải có năm bài." }
    [pscustomobject]@{ Number = ($i + 1).ToString('D2'); Title = $columns[1].Trim(); Lessons = $ids }
}

$expected = @(1..100 | ForEach-Object { $_.ToString('D2') })
if ((($topics | ForEach-Object Lessons) -join ',') -ne ($expected -join ',') -or
    (($records | ForEach-Object Bai) -join ',') -ne ($expected -join ',')) {
    throw 'Mã bài phải đủ và theo thứ tự 01 đến 100 trong cả mục lục lẫn bảng tiến độ.'
}

$lessons = @{}
$issues = [System.Collections.Generic.List[string]]::new()
$dialogueTotal = 0
foreach ($id in $expected) {
    $file = Join-Path $project "bai/$id.md"
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) {
        $issues.Add("$id thiếu file.")
        continue
    }
    $body = [IO.File]::ReadAllText($file).Trim()
    $parts = [regex]::Split($body, '(?m)^## ')
    $title = [regex]::Match($parts[0], "(?m)^# (?:Bài )?${id}(?: · |\. )(.+?)\r?$")
    if (!$title.Success -or $parts.Count -lt 5) {
        $issues.Add("$id thiếu tiêu đề đúng mã hoặc mục bắt buộc.")
        continue
    }
    $dialogue = [regex]::Matches($parts[1], '(?m)^\d+\. \*\*').Count
    $examples = @([regex]::Matches($parts[2], '(?m)^\|[^\r\n]+')).Count - 2
    $variants = [regex]::Matches($parts[3], '(?m)^### [AB]\. ').Count
    $answers = [regex]::Matches($parts[3], '(?s)<details>\s*<summary>[^<]+</summary>\s*1\. [^\r\n]+\r?\n2\. [^\r\n]+\s*</details>').Count
    $links = @([regex]::Matches($body, '\]\((https://[^\s)]+)\)') | ForEach-Object { $_.Groups[1].Value } | Select-Object -Unique)
    if ($dialogue -lt 6 -or $dialogue -gt 8 -or $examples -ne 5 -or $variants -ne 2 -or $answers -ne 2 -or $links.Count -lt 1) {
        $issues.Add("$id có $dialogue lượt thoại, $examples mẫu, $variants biến thể, $answers bộ đáp án, $($links.Count) liên kết.")
    }
    $dialogueTotal += $dialogue
    $body = $body.Remove($title.Index, $title.Length).Insert($title.Index, ("# Bài $id · " + $title.Groups[1].Value))
    $body = $body -replace '(?m)^## Hội thoại\r?$', '## Hội thoại mẫu'
    $body = $body -replace '(?m)^## Năm mẫu dùng ngay\r?$', '## Năm mẫu câu dùng ngay'
    $body = $body -replace '(?m)^## Nguồn(?: bối cảnh)?\r?$', '## Ghi chú bối cảnh'
    $lessons[$id] = [pscustomobject]@{ Body = $body; Sources = $links }
}
if ($issues.Count) { throw ($issues -join [Environment]::NewLine) }

$supplement = [IO.File]::ReadAllText((Join-Path $project 'PHAN_LUYEN_VA_TRA_CUU.md')).Trim()
$supplementParts = [regex]::new('(?m)(?=^# Tra nhanh văn hóa và tác phong)').Split($supplement, 2)
$newline = [Environment]::NewLine
$book = [System.Collections.Generic.List[string]]::new()
$book.Add("# Kaiwa tiếng Nhật cho người Việt")
$book.Add("Tài liệu luyện nói nội bộ · 20 chủ đề · 100 bài")
$book.Add('<a id="muc-luc-sach"></a>')
$book.Add('## Mục lục')
$book.Add('[Cách dùng sách](#cach-dung) · [Phần luyện và tra cứu](#tra-cuu)')
$table = [System.Collections.Generic.List[string]]::new()
$table.Add('| Chủ đề | Bài |')
$table.Add('| --- | --- |')
foreach ($topic in $topics) {
    $lessonLinks = $topic.Lessons | ForEach-Object { "[$_](#bai-$_)" }
    $table.Add("| [$($topic.Title)](#chu-de-$($topic.Number)) | $($lessonLinks -join ' · ') |")
}
$book.Add($table -join $newline)
$book.Add('<a id="cach-dung"></a>')
$book.Add(([regex]::Replace($supplementParts[0].Trim(), '(?m)^#{1,5} ', { param($m) '#' + $m.Value })))

foreach ($topic in $topics) {
    $book.Add('<a id="chu-de-' + $topic.Number + '"></a>')
    $book.Add("## $($topic.Title)")
    foreach ($id in $topic.Lessons) {
        $book.Add('<a id="bai-' + $id + '"></a>')
        $book.Add(([regex]::Replace($lessons[$id].Body, '(?m)^#{1,4} ', { param($m) '##' + $m.Value })))
    }
}
$book.Add('<a id="tra-cuu"></a>')
$book.Add(([regex]::Replace($supplementParts[1].Trim(), '(?m)^#{1,5} ', { param($m) '#' + $m.Value })))
$markdown = ($book -join ($newline + $newline)) + $newline
[IO.File]::WriteAllText((Join-Path $project 'SACH_KAIWA.md'), $markdown, $utf8)

$article = (ConvertFrom-Markdown -InputObject $markdown).Html
$html = @"
<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kaiwa tiếng Nhật cho người Việt</title>
<style>
  :root { color-scheme: light; --ink: #1b2a2c; --muted: #4a5b5c; --line: #ccd8d5; --link: #095c55; }
  * { box-sizing: border-box; }
  html { scroll-padding-top: 4rem; }
  body { margin: 0; background: #f3f6f4; color: var(--ink); font: 1.05rem/1.7 "Segoe UI", "Yu Gothic", Meiryo, sans-serif; }
  nav { position: sticky; top: 0; z-index: 1; background: #e7efeb; border-bottom: 1px solid var(--line); padding: .65rem clamp(1rem, 4vw, 3rem); display: flex; flex-wrap: wrap; gap: 1rem; }
  nav a { font-weight: 650; }
  main { max-width: 62rem; margin: 0 auto; background: #fff; padding: 1.5rem clamp(1rem, 4vw, 3.5rem) 4rem; }
  h1, h2, h3, h4, h5, h6 { line-height: 1.3; margin: 1.25em 0 .6em; }
  h1 { font-size: clamp(2rem, 5vw, 3rem); max-width: 22ch; }
  h1 + p { color: var(--muted); }
  h2 { border-bottom: 1px solid var(--line); padding-bottom: .36em; font-size: 1.6rem; }
  h3 { font-size: 1.35rem; margin-top: 2em; }
  h4 { font-size: 1.13rem; }
  h5, h6 { font-size: 1rem; }
  a { color: var(--link); text-underline-offset: .18em; }
  li + li { margin-top: .4em; }
  table { border-collapse: collapse; width: 100%; margin: 1.15rem 0; font-size: .98rem; }
  th, td { border: 1px solid var(--line); padding: .5rem .65rem; text-align: left; vertical-align: top; overflow-wrap: anywhere; }
  th { background: #e7efeb; }
  details { background: #f3f6f4; border: 1px solid var(--line); border-radius: .4rem; padding: .55rem .8rem; }
  summary { cursor: pointer; color: var(--link); font-weight: 650; }
  code { overflow-wrap: anywhere; }
  a:focus-visible, summary:focus-visible { outline: 2px solid var(--link); outline-offset: .2rem; }
  @media print { nav { display: none; } body, main { background: white; } main { padding: 0; } h2, h3 { break-after: avoid; } tr { break-inside: avoid; } }
</style>
</head>
<body>
<nav aria-label="Đi tới mục"><a href="#muc-luc-sach">Mục lục</a><a href="#cach-dung">Cách dùng</a><a href="#tra-cuu">Luyện và tra cứu</a></nav>
<main>
$article
</main>
</body>
</html>
"@
[IO.File]::WriteAllText((Join-Path $project 'SACH_KAIWA.html'), $html, $utf8)

foreach ($record in $records) {
    $record.TrangThai = 'Đã ghép bản nội bộ'
    $record.File = "bai/$($record.Bai).md"
    $record.Nguon = $lessons[$record.Bai].Sources -join ' | '
}
$records | Export-Csv -LiteralPath (Join-Path $project 'TIEN_DO_KAIWA.csv') -NoTypeInformation -Encoding utf8BOM
"100 bài · 20 chủ đề · $dialogueTotal lượt hội thoại mẫu · 500 mẫu và ví dụ · 400 lượt tự đáp."
