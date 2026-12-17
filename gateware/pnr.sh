#!/bin/bash
# gateware-pnr step: nextpnr-ice40 on the synthesised netlist with the board's real pin map, then icepack.
#   bash gateware/pnr.sh <fpga_dac.kicad_sch>
# Writes dac.pcf, dac.asc, dac.bin, routed.json (the placed and routed chip, for the video), pnr_report.json, pnr.log.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=${PRODUCT_STUDIO_BUILD:-$ROOT/hardware/fpga_dac}/gateware
PNR=${PNR_BIN:-$(dirname "$(command -v yowasp-nextpnr-ice40 || command -v nextpnr-ice40 || echo /usr/bin/nextpnr-ice40)")}   # nextpnr from PATH, or PNR_BIN
SCH=${1:-${PRODUCT_STUDIO_BUILD:-$ROOT/hardware/fpga_dac}/fpga_dac.kicad_sch}
mkdir -p "$OUT"
python3 "$ROOT/gateware/pcf.py" "$SCH" "$OUT/dac.pcf" || exit 1
# placement seeds in a fixed order: the first that meets timing is kept (the design sits ~2 % above 49.152 MHz,
# where nextpnr's annealer spreads +-5 % between seeds); same netlist + same seed = same bitstream
rc=1
for seed in 1 2 3 4 5 6 7 8; do
    rm -f "$OUT/pnr_report.json"
    "$PNR/yowasp-nextpnr-ice40" --up5k --package sg48 --json "$OUT/dac.json" --pcf "$OUT/dac.pcf" \
        --freq 49.152 --asc "$OUT/dac.asc" --write "$OUT/routed.json" --report "$OUT/pnr_report.json" \
        --seed $seed > "$OUT/pnr.log" 2>&1
    rc=$?
    grep -q "Failed to expand region\|Unable to place\|failed to route" "$OUT/pnr.log" && break   # no seed fixes these
    [ $rc -eq 0 ] && break
done
echo "seed: $seed"
python3 - "$OUT/pnr.log" "$OUT/pnr_report.json" "$rc" <<'EOF'
import json, os, re, sys
log, rep, rc = open(sys.argv[1]).read(), sys.argv[2], int(sys.argv[3])
util = {}
for name, used, avail in re.findall(r"(ICESTORM_\w+|SB_\w+):\s+(\d+)/\s*(\d+)", log):
    util[name] = (int(used), int(avail))          # the last report (after placement) wins
fmax, failing = {}, 0
if rc == 0 and os.path.exists(rep):
    r = json.load(open(rep))
    for k, v in (r.get("utilization") or {}).items():
        util[k] = (v["used"], v["available"])
    for clk, v in (r.get("fmax") or {}).items():
        fmax[clk] = (v["achieved"], v["constraint"])
lc = util.get("ICESTORM_LC", (0, 5280))
print(f"LCs: {lc[0]} of {lc[1]} ({100.0 * lc[0] / lc[1]:.1f} %)")
for name, label in (("ICESTORM_DSP", "DSPs"), ("ICESTORM_RAM", "BRAMs"), ("ICESTORM_SPRAM", "SPRAMs"),
                    ("SB_IO", "IOs")):
    u = util.get(name, (0, 0))
    print(f"{label}: {u[0]} of {u[1]}")
for clk, (got, want) in sorted(fmax.items()):
    short = "clk_s" if "clk_s" in clk else "bclk" if "bclk" in clk else \
        "cclk" if "cclk" in clk or "hfosc" in clk.lower() else "clk" if "clk" in clk else clk
    ok = got >= want
    failing += not ok
    print(f"fmax {short}: {got:.1f} MHz (needs {want:.1f}) {'PASS' if ok else 'FAIL'}   [{clk}]")
if rc != 0:
    m = re.findall(r"ERROR: .*", log)
    print("nextpnr failed: " + (m[-1] if m else f"exit {rc}"))
    failing += 1
print(f"{failing} clocks failing")
EOF
[ $rc -eq 0 ] || exit $rc
"$PNR/yowasp-icepack" "$OUT/dac.asc" "$OUT/dac.bin" && echo "bitstream: $OUT/dac.bin"
