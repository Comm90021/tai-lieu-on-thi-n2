Set-Location d:\N2\_xu_ly_nghe
foreach ($n in 'm2-6','m2-4') { & d:\N2\_cong_cu\whisper_I\bin\whisper-cli.exe -m d:\N2\_cong_cu\whisper_I\models\ggml-small.bin -l ja -t 2 -oj -f "build\phan_loai\sua_script\2011-12\$n.wav" -of "build\phan_loai\sua_script\2011-12\$n.wav" *> $null }
