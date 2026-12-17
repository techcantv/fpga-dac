#!/bin/bash
# fx-demo step: demo WAVs per effect, the tone / crossfeed responses and the reverb's impulse response, from the
# bit-exact model of the gateware's effects engine.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=${PRODUCT_STUDIO_BUILD:-$ROOT/hardware/fpga_dac}/fx
BIN=${EDA_BIN:-$(dirname "$(command -v iverilog || command -v yosys || echo /usr/bin/iverilog)")}   # iverilog / yosys from PATH, or EDA_BIN
PY=python3
for p in /usr/bin/python3 "$BIN/python3" python3; do
    if "$p" -c "import numpy" 2>/dev/null; then PY=$p; break; fi
done
"$PY" "$ROOT/sim/fx_demo.py" "$OUT"
