"""Check the iverilog modulator against the model, bit for bit, and measure the bitstream's in-band SNR.

    python3 sim/check_gateware.py <bits.txt>     # lines "u y": the modulator's input and output at each tick
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model  # noqa: E402

FS = 49.152e6 / 8


def bh7(n):
    a = [0.27105140069342, 0.43329793923448, 0.21812299779937, 0.06592544638803, 0.01081174209837,
         0.00077658482522, 0.00001388721735]
    k = np.arange(n) * 2 * np.pi / n
    return sum((-1) ** i * c * np.cos(i * k) for i, c in enumerate(a))


def snr_db(bits, fs, f0=1000.0, band=20e3):
    x = 2.0 * bits - 1.0
    x = x - x.mean()
    w = bh7(len(x))
    s = np.abs(np.fft.rfft(x * w)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / fs)
    k0 = int(round(f0 * len(x) / fs))
    sig = s[k0 - 8:k0 + 9].sum()
    # in-band noise from 20 Hz, but above the window's DC main lobe (8 bins): the record is not a whole number of
    # cycles, so the windowed DC term spreads over bins 0..7 (100..700 Hz here) and is not noise
    inb = (f >= max(20.0, 8 * fs / len(x))) & (f <= band)
    inb[k0 - 8:k0 + 9] = False
    return 10 * np.log10(sig / s[inb].sum())


def main(path, tag=None):
    d = np.loadtxt(path, dtype=np.int64)
    u, y = d[:, 0], d[:, 1].astype(np.int8)
    st = {}
    ym = model.dsm(u, stats=st)
    if tag:                              # an effects run: only the bit-exactness of the modulator
        print(f"dsm mismatches ({tag}): {int(np.count_nonzero(ym != y))}, headroom {st['headroom_bits']}")
        return
    print(f"modulator state headroom (bits left per stage, widths {model.WS}): {st['headroom_bits']}")
    bad = int(np.count_nonzero(ym != y))
    print(f"bits: {len(y)}")
    print(f"mismatches: {bad}" + (f" (first at tick {int(np.argmax(ym != y))})" if bad else ""))
    tail = y[len(y) // 6:]                      # past the interpolator's start-up
    print(f"input peak: {np.abs(u).max() / 2 ** 23:.3f} FS, ones density {y.mean():.4f}")
    # where an SNR shortfall comes from: the interpolator's output itself, or the modulator
    ut = u[len(u) // 6:].astype(float) / 2 ** 23
    print(f"interpolator output SNR: {snr_db((ut + 1) / 2, FS):.1f} dB (the modulator's input, 24-bit)")
    amp = np.abs(ut).max()
    n = np.arange(len(u))
    ideal = np.round(amp * 2 ** 23 * np.sin(2 * np.pi * 1000.0 * n / FS)).astype(np.int64)
    yi = model.dsm(ideal)[len(u) // 6:]
    print(f"model modulator on an ideal sine at that level: {snr_db(yi, FS):.1f} dB")
    x = (2.0 * tail - 1.0) * bh7(len(tail))
    s = np.abs(np.fft.rfft(x - x.mean())) ** 2
    f = np.fft.rfftfreq(len(tail), 1 / FS)
    k0 = int(round(1000.0 * len(tail) / FS))
    s[k0 - 8:k0 + 9] = 0
    inb = (f >= max(20.0, 8 * FS / len(tail))) & (f <= 20e3)
    top =np.argsort(s * inb)[-5:][::-1]
    print("largest in-band components: " + ", ".join(f"{f[k]:.0f} Hz {10 * np.log10(s[k] / max(s.max(), 1e-30)):.0f} dB"
                                                      for k in top))
    print(f"SNR: {snr_db(tail, FS):.1f} dB (1 kHz, 20 Hz-20 kHz, bitstream only)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else None)
