#!/bin/bash
cd "$(dirname "$0")"; unset PW TAG
for p in 1 2 4; do ./gen4_low.sh chien nam $p & ./gen4_low.sh chien nu $p & done; wait; echo DONE
