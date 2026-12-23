#!/bin/bash
# sheet.sh name t1 t2 ... : stills split over 2 processes, then a contact sheet
S=/tmp/claude-0/s/991423776420/scratchpad; N=$1; shift; A=(); B=(); i=0; for t in "$@"; do ((i++%2)) && B+=($t) || A+=($t); done
P=$S/bvenv/bin/python
for g in "${A[*]}" "${B[*]}"; do [ -n "$g" ] && $P film.py still $S/cs/$N $g 2>&1 | grep -E "^T |Error|error|line " & done; wait
$P - "$S/cs/$N" "$@" <<'P'
import sys
from PIL import Image
I=[Image.open(f"{sys.argv[1]}_{float(t)}.png").convert("RGB") for t in sys.argv[2:]]; w,h=I[0].size; c=min(6,len(I)); r=-(-len(I)//c); o=Image.new("RGB",(w*c,h*r))
for i,x in enumerate(I): o.paste(x,(i%c*w,i//c*h))
o.save(sys.argv[1]+"_sheet.jpg",quality=88)
P
