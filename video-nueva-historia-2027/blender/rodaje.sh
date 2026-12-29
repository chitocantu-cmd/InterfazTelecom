#!/bin/bash
# rodaje.sh <carpeta> <pct> <muestras> <fps> <detalle> [tomas…]  — rueda las tomas con 4 procesos; si se corta, continúa donde iba.
cd "$(dirname "$0")"; D=$1; P=$2; M=$3; R=$4; K=$5; shift 5; T=${@:-1 2 3 4 5 6 7 8 9}; mkdir -p "$D"
for n in $T; do for i in 0 1 2 3; do python3 pelicula.py $n "$D/t$n" $P $M $R $i/4 0 99 $K > "$D/t$n.$i.log" 2>&1 & done; wait; echo "toma $n: $(ls "$D/t$n" | grep -c '^[0-9]*.png$') cuadros"; grep -hE '^\w*Error|line [0-9]+, in' "$D"/t$n.?.log | sort -u | head -5; done
