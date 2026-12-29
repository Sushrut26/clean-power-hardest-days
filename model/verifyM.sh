#!/bin/sh
# usage: verifyM.sh <east> <south> <fleet> <log.txt>   100-hour cases, hardest year first
for y in 2021 2020 2019 2022; do for c in base SE-TX@20; do
 grep -q "\"year\": $y, \"store\": \"M\", \"case\": \"$c\"" "$4" || python3 -W ignore verify_pypsa.py "$1" "$2" "$3" "$4" $y M $c >> "$4.run.txt" 2>&1 || echo "FAILED M $y $c" >> "$4.err.txt"
done; done; echo DONE M >> "$4.err.txt"
