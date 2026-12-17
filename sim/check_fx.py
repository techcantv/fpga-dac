"""Check the effects engine in the iverilog run against sim/fx.py, sample by sample.

    python3 sim/check_fx.py <fx dump>    # header "# effect E bass B treble T j J", then lines "xl xr yl yr"

The model starts from the engine's state after its clearing sweep (registers and delay memory all zero, n = 0),
which is where the dump starts.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx  # noqa: E402


def main(path):
    with open(path) as f:
        head = f.readline().split()
    h = dict(zip(head[1::2], (int(v) for v in head[2::2])))
    d = np.loadtxt(path, dtype=np.int64, comments="#", ndmin=2)
    name = fx.EFFECTS[h["effect"]]
    if len(d) == 0:
        print(f"fx {name}: no samples dumped")
        print(f"fx mismatches ({name}): 1")
        return
    yl, yr = fx.run(h["effect"], d[:, 0], d[:, 1], h.get("j", 0), h["bass"], h["treble"])
    bad = int(np.count_nonzero((yl != d[:, 2]) | (yr != d[:, 3])))
    first = int(np.argmax((yl != d[:, 2]) | (yr != d[:, 3]))) if bad else -1
    peak = 20 * np.log10(max(np.abs(d[:, 2:]).max(), 1) / 2 ** 23)
    print(f"fx {name}: {len(d)} samples, bass {h['bass']} treble {h['treble']}, output peak {peak:.1f} dBFS"
          + (f", first mismatch at sample {first}: hw {d[first, 2:]} model {[yl[first], yr[first]]}" if bad else ""))
    print(f"fx mismatches ({name}): {bad}")


if __name__ == "__main__":
    main(sys.argv[1])
