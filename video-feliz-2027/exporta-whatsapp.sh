#!/usr/bin/env bash
# Versión ligera para WhatsApp (< 10 MB): 720×1280, 30 fps, H.264 + AAC, a partir del video final.
set -e; cd "$(dirname "$0")"; T=$(mktemp -d)
V=(-vf "fps=30,scale=720:-2:flags=bicubic,hqdn3d=2.5:2.5:3:3,format=yuv420p" -c:v libx264 -preset slower -profile:v high -level 3.1
   -b:v 2470k -maxrate 9000k -bufsize 12000k -g 90 -x264-params "aq-mode=2:aq-strength=0.7:qcomp=0.72:deblock=1,1"
   -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -passlogfile "$T/p")
ffmpeg -y -v error -i out/Interfaz-Feliz-2027.mp4 "${V[@]}" -pass 1 -an -f null /dev/null
ffmpeg -y -v error -i out/Interfaz-Feliz-2027.mp4 -i public/audio/mezcla.wav -map 0:v -map 1:a "${V[@]}" -pass 2 \
  -af volume=-1dB -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart out/Interfaz-Feliz-2027-WhatsApp.mp4
rm -r "$T"
