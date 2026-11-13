#!/bin/bash
cd "$(dirname "$0")"
J=("nam 05 neck jade" "nam 10 helmet armor pants" "nam 10 boots gloves belt" "nam 10 cape neck jade")
for t in 00 05 10; do J+=("nu $t helmet armor pants" "nu $t boots gloves belt" "nu $t cape neck jade"); done
n=0
for j in "${J[@]}"; do ./gen_slot3.sh $j & n=$((n+1)); [ $((n % 4)) -eq 0 ] && wait; done
wait; echo DONE; ls out/slot3 | wc -l
