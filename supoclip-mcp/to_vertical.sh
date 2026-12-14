#!/bin/bash
# Convert any video to 720x1280 vertical for SupoClip (expects 9:16 input)
# Usage: to_vertical.sh input.mp4 output.mp4
IN="$1"; OUT="$2"
W=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$IN")
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$IN")
if [ "$W" -gt "$H" ]; then
  # Horizontal: blur-background vertical conversion (preserves full frame)
  ffmpeg -y -v error -i "$IN" -filter_complex \
    "[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,gblur=sigma=40[bg];[0:v]scale=720:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p" \
    -c:a aac -shortest "$OUT"
else
  # Vertical/square: scale + center-crop to 720x1280
  ffmpeg -y -v error -i "$IN" -vf "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,format=yuv420p" \
    -c:a aac -shortest "$OUT"
fi
echo "done: $OUT"
