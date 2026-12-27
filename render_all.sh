#!/bin/bash
# renders every shot, two at a time; finished shots are skipped
cd "$(dirname "$0")"; PY=${PY:-python3}; mkdir -p logs
printf '%s\n' "20 0/1" "13 0/1" "03 0/1" "05 0/1" "22 0/1" "24 0/1" "19 0/1" "30 0/2" "30 1/2" "02 0/1" "10 0/1" "12 0/1" "26 0/1" "27 0/1" "28 0/1" "25 0/1" "21 0/1" "23 0/1" "17 0/1" "18 0/1" "16 0/1" "15 0/1" "14 0/1" "11 0/1" "09 0/1" "08 0/1" "07 0/1" "06 0/1" "04 0/1" "29 0/1" "01 0/1" "00 0/1" | xargs -P 2 -L 1 bash -c 'nice -n 5 '"$PY"' src/film.py --threads 2 --shots $0 --part $1 > logs/$0_${1%/*}.log 2>&1'
echo ALLDONE
