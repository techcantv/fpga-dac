#!/bin/bash
# gateware-sim step: coefficients from the model, iverilog testbench, bit-exact checks against sim/model.py (the
# modulator, every run) and sim/fx.py (the effects engine, one run per effect).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=${PRODUCT_STUDIO_BUILD:-$ROOT/hardware/fpga_dac}/gateware
BIN=${EDA_BIN:-$(dirname "$(command -v iverilog || command -v yosys || echo /usr/bin/iverilog)")}   # iverilog / yosys from PATH, or EDA_BIN
mkdir -p "$OUT"
PY=python3
for p in /usr/bin/python3 "$BIN/python3" python3; do
    if "$p" -c "import numpy" 2>/dev/null; then PY=$p; break; fi
done
"$PY" "$ROOT/sim/model.py" --vh "$OUT/coefs.vh"
"$BIN/iverilog" -g2012 -I "$OUT" -o "$OUT/tb.vvp" "$ROOT/gateware/dac.v" "$ROOT/gateware/tb_dac.v"
# bypass: today's path, the DAC numbers' reference
(cd "$OUT" && "$BIN/vvp" -n tb.vvp +dump="$OUT/bits.txt")
"$PY" "$ROOT/sim/check_gateware.py" "$OUT/bits.txt"
# each effect: engine vs sim/fx.py, and the modulator still bit-exact behind it
fxbad=0
dsmbad=0
for run in "1 7 2 12 tone" "2 4 4 12 crossfeed" "3 4 4 60 reverb" "4 4 4 12 width"; do
    set -- $run
    (cd "$OUT" && "$BIN/vvp" -n tb.vvp +dump="$OUT/bits_$5.txt" +fxdump="$OUT/fx_$5.txt" \
        +effect=$1 +bass=$2 +treble=$3 +ms=$4)
    r=$("$PY" "$ROOT/sim/check_fx.py" "$OUT/fx_$5.txt"); echo "$r"
    fxbad=$((fxbad + $(echo "$r" | sed -n 's/^fx mismatches ([a-z]*): \([0-9]*\)/\1/p')))
    r=$("$PY" "$ROOT/sim/check_gateware.py" "$OUT/bits_$5.txt" --tag "$5"); echo "$r"
    dsmbad=$((dsmbad + $(echo "$r" | sed -n 's/^dsm mismatches ([a-z]*): \([0-9]*\).*/\1/p')))
done
echo "fx total mismatches: $fxbad"
echo "dsm total mismatches under effects: $dsmbad"
