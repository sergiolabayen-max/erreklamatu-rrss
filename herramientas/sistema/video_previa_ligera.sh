#!/bin/bash
# Copia ligera para el centro de control: 432 x 768, crf 33, sonido mono 64 kb/s sin saturar (22/12/2026: con -ac 1 a 32 kb/s el volumen subía 3 dB y el sonido se rompía; vídeo así desde el 5/12/2026; antes 720 x 1280, crf 28). El archivo que se publica (1080 x 1920) sigue en GitHub.
cd "$(dirname "$0")"
for f in out/PUB-*.mp4; do p=$(basename $f .mp4); [ -s previa/$p-previa.mp4 ] && continue
  ffmpeg -v error -y -i $f -vf scale=432:768 -c:v libx264 -preset medium -crf 33 -pix_fmt yuv420p -af 'pan=mono|c0=0.5*c0+0.5*c1' -c:a aac -b:a 64k -movflags +faststart previa/$p-previa.tmp.mp4 && mv previa/$p-previa.tmp.mp4 previa/$p-previa.mp4
done; echo PREVIA_OK > previa.log
