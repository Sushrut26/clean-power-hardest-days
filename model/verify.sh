#!/bin/sh
# usage: verify.sh <east> <south> <fleet> <log.txt> <store> <case>...   four weather years each, finished cases are skipped
E=$1 W=$2 F=$3 L=$4 S=$5; shift 5
for c in "$@"; do for y in 2019 2020 2021 2022; do
 grep -q "\"year\": $y, \"store\": \"$S\", \"case\": \"$c\"" "$L" 2>/dev/null || python3 -W ignore verify_pypsa.py "$E" "$W" "$F" "$L" $y $S $c >> "$L.run.txt" 2>&1 || echo "FAILED $S $y $c" >> "$L.err.txt"
done; done; echo "DONE $S" >> "$L.err.txt"
