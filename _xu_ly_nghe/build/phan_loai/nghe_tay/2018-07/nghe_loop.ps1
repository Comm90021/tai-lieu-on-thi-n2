$ff = "C:\Users\user\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
$mp3 = "D:\N2\_xu_ly_nghe\raw\2018-07\9. Nghe N2 7-2018.mp3"
$d = "d:\N2\_xu_ly_nghe\build\phan_loai\nghe_tay\2018-07"
$starts = @(2000,2060,2120,2180,2240,2300,2360,2420,2480,2540)
foreach ($s in $starts) {
  $wav = "$d\w$s.wav"
  & $ff -nostdin -y -loglevel error -ss $s -t 65 -i $mp3 -ar 16000 -ac 1 $wav
  & "d:\N2\_cong_cu\whisper_I\bin\whisper-cli.exe" -m "d:\N2\_cong_cu\whisper_I\models\ggml-small.bin" -l ja -t 2 -oj -f $wav | Out-Null
  "done $s" | Out-File -Append -Encoding utf8 "$d\progress.txt"
}
"ALLDONE" | Out-File -Append -Encoding utf8 "$d\progress.txt"
