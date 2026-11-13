#!/bin/bash
cd "$(dirname "$0")"; unset PW TAG
for p in 1 2 3 4 5 6; do ./gen4_low.sh muu nam $p & ./gen4_low.sh muu nu $p & [ $((p % 2)) -eq 0 ] && wait; done; wait; echo DONE
