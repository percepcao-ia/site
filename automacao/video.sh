#!/bin/bash
# video.sh story.png audio.mp3 out.mp4 -> 1080x1920 vertical MP4, yellow progress bar, audio fitted to <=60s
IMG=$1; AUD=$2; OUT=$3
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$AUD")
T=$(python3 -c "print(max(1.0, round($DUR/59.5,4)))")
NEW=$(python3 -c "print(round($DUR/$T,3))")
ffmpeg -y -loglevel error -loop 1 -framerate 30 -t $NEW -i "$IMG" -i "$AUD" -f lavfi -i "color=c=0xFFC72C:s=1080x12:r=30" \
 -filter_complex "[0:v][2:v]overlay=x='-W+W*t/$NEW':y=H-12:shortest=1,format=yuv420p[v];[1:a]atempo=$T,loudnorm=I=-14:TP=-1.5[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -tune stillimage -crf 22 -r 30 -c:a aac -b:a 160k -shortest -movflags +faststart "$OUT"
