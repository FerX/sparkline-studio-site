#!/bin/sh
# film.sh <frames dir> <out base>: five held stills with cross-fades.
d=$1; out=$2
pick() { python3 - "$d" "$1" <<'PY'
import json,sys
log=json.load(open(sys.argv[1]+"/log.json")); tag=sys.argv[2]
hits=[n for n,_,t in log if t==tag]
# the busy frame in the middle of the wait, the last one of a still pose
print("%04d" % (hits[len(hits)//2] if tag.startswith("busy") else hits[-1]))
PY
}
a=$d/$(pick start).png; b=$d/$(pick busy0).png; c=$d/$(pick done0).png; e=$d/$(pick busy1).png; f=$d/$(pick done1).png
v="scale=1180:-2:flags=lanczos,fps=24,format=yuv420p,setsar=1"
ffmpeg -loglevel error -y -loop 1 -t 1.6 -i $a -loop 1 -t 2.6 -i $b -loop 1 -t 4.2 -i $c -loop 1 -t 2.6 -i $e -loop 1 -t 5.6 -i $f -filter_complex \
"[0]$v[a];[1]$v[b];[2]$v[c];[3]$v[e];[4]$v[f];[a][b]xfade=duration=0.4:offset=1.2[ab];[ab][c]xfade=duration=0.6:offset=3.4[abc];[abc][e]xfade=duration=0.4:offset=7.0[abce];[abce][f]xfade=duration=0.6:offset=9.0[o]" \
-map "[o]" -c:v libx264 -crf 26 -preset veryslow -tune stillimage -movflags +faststart -an $out.mp4
ffmpeg -loglevel error -y -i $f -vf "scale=1180:-2:flags=lanczos" -q:v 4 $out.jpg
ls -l $out.mp4 $out.jpg | awk '{print $5, $9}'
