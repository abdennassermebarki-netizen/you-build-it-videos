S=/tmp/claude-0/s/991423776420/scratchpad; mkdir -p $S/full; find $S/full -size 0 -delete
for k in 0 1; do SC=.5 SPP=6 $S/bvenv/bin/python film.py seq $S/full 24 $k 2 > $S/full$k.log 2>&1 & done; wait
