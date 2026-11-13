#!/bin/bash
cd "$(dirname "$0")"
for p in 1 2 3 4 5 6; do ./gen4.sh cung nam $p & ./gen4.sh cung nu $p & [ $((p % 2)) -eq 0 ] && wait; done; wait; echo DONE
