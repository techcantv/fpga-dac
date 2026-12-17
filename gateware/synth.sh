#!/bin/bash
# gateware-synth step: yosys synth_ice40 for the iCE40UP5K-SG48 (the netlist the gateware-pnr step places), the
# hard-block counts against the part, and a per-module LUT / carry / FF breakdown (a -noflatten run) to aim the
# area work. Logic cells are counted by nextpnr (gateware-pnr): a LUT count hides the carries and lone flip-flops.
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
"$BIN/yosys" -q -l "$OUT/synth.log" -p "read_verilog -sv -I $OUT $ROOT/gateware/dac.v; \
    synth_ice40 -top dac_top -dsp -dff -json $OUT/dac.json; tee -o $OUT/stat.txt stat"
"$BIN/yosys" -q -l "$OUT/synth_modules.log" -p "read_verilog -sv -I $OUT $ROOT/gateware/dac.v; \
    synth_ice40 -top dac_top -dsp -dff -noflatten; tee -o $OUT/stat_modules.txt stat" || true
"$PY" - "$OUT/stat.txt" "$OUT/stat_modules.txt" <<'EOF'
import os, re, sys
def count(t, pat):                                   # "  SB_LUT4  123" (older yosys) or "  123  SB_LUT4" (newer)
    return sum(int(a or b) for a, b in re.findall(r"^\s*(?:(\d+)\s+" + pat + r"|" + pat + r"\s+(\d+))\s*$", t, re.M))
t = open(sys.argv[1]).read().split("=== design hierarchy ===")[-1]
luts, carry, dsps, brams, sprams, ffs = (count(t, p) for p in (r"SB_LUT4", r"SB_CARRY", r"SB_MAC16", r"SB_RAM40_4K",
                                                               r"SB_SPRAM256KA", r"SB_DFF\w*"))
print(f"LUTs: {luts}\nCARRYs: {carry}\nFFs: {ffs}\nDSPs: {dsps} of 8\nBRAMs: {brams} of 30\nSPRAMs: {sprams} of 4")
if os.path.exists(sys.argv[2]):
    print("per module (LUT4 / CARRY / FF):")
    pl, pc, pf = r"SB_LUT4", r"SB_CARRY", r"SB_DFF\w*"
    for name, body in re.findall(r"=== (\S+) ===(.*?)(?==== |\Z)", open(sys.argv[2]).read(), re.S):
        if name != "design":
            print(f"  {name:24s} {count(body, pl):6d} {count(body, pc):6d} {count(body, pf):6d}")
EOF
