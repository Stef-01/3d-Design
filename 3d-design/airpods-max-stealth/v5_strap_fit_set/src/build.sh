#!/usr/bin/env bash
# builds the three straps and saves each as STEP and STL
set -eu; cd "$(dirname "$0")/.."; mkdir -p step stl; cad run src/fit_set.py | tee /tmp/fit_set.txt
for n in strap_1 strap_2 strap_3 strap_v4; do i=$(grep -A3 "::$n " /tmp/fit_set.txt | awk '/^  id:/{print $2; exit}'); cad model export "$i" step/$n.step; cad model export "$i" stl/$n.stl; done
