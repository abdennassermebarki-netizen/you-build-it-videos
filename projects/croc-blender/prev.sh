S=/tmp/claude-0/s/991423776420/scratchpad; rm -rf $S/pv; mkdir -p $S/pv
for k in 0 1; do SC=.2 SPP=3 $S/bvenv/bin/python film.py seq $S/pv 6 $k 2 > $S/pv$k.log 2>&1 & done; wait
