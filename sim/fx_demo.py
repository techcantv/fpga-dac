"""fx-demo step: the effects through the bit-exact model (sim/fx.py), as the gateware computes them.

    python3 sim/fx_demo.py <out dir>

Writes:
  dry.wav, tone.wav, crossfeed.wav, reverb.wav, width.wav   the same 4 s excerpt (synthesised here: chords, bass,
                                                           kick and hi-hat, panned), 48 kHz / 24-bit
  fx_responses.png   tone: bass and treble at -12 / -6 / 0 / +6 / +12 dB; crossfeed: left -> left and left -> right
  reverb_ir.png      the reverb's impulse response (energy envelope, dB) and its RT60
and prints the peak and the number of clipped samples of every render (the effects are scaled for 0 dB maximum
gain; the saturation is a backstop).
"""
import json
import os
import struct
import sys
import wave
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx  # noqa: E402

FS = 48000
FULL = 2 ** 23 - 1


def excerpt(seconds=4.0):
    t = np.arange(int(seconds * FS)) / FS
    l = np.zeros_like(t)
    r = np.zeros_like(t)
    chords = [(261.63, 329.63, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]
    for i, ch in enumerate(chords):
        seg = (t >= i) & (t < i + 1)
        tt = t[seg] - i
        env = np.exp(-tt * 1.8)
        pad = sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) for f in ch) * env * 0.12
        bass = np.sin(2 * np.pi * ch[0] / 2 * tt) * np.exp(-tt * 3) * 0.35
        l[seg] += pad * 0.8 + bass
        r[seg] += pad * 1.0 + bass * 0.8
    rng = np.random.default_rng(7)
    for k in range(int(seconds * 4)):                      # kick on the beat, hi-hat on the off-beat
        n0 = int(k * FS / 4)
        n1 = min(n0 + 6000, len(t))
        tk = np.arange(n1 - n0) / FS
        kick = np.sin(2 * np.pi * (50 + 80 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 18) * 0.45
        l[n0:n1] += kick
        r[n0:n1] += kick
        h0 = n0 + int(FS / 8)
        h1 = min(h0 + 1500, len(t))
        hat = rng.standard_normal(h1 - h0) * np.exp(-np.arange(h1 - h0) / 250.0) * 0.08
        r[h0:h1] += hat
        l[h0:h1] += hat * 0.4
    g = 10 ** (-1 / 20) / max(np.abs(l).max(), np.abs(r).max())  # peak -1 dBFS
    return (np.round(l * g * FULL).astype(np.int64), np.round(r * g * FULL).astype(np.int64))


def write_wav(path, l, r):
    data = np.empty(2 * len(l), np.int64)
    data[0::2], data[1::2] = l, r
    raw = b"".join(struct.pack("<i", int(v))[:3] for v in data)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(FS)
        w.writeframes(raw)


def response(effect, bass=4, treble=4, n=8192, cross=False):
    """Magnitude (dB) of the effect from left in to left out (or right out), from its impulse response."""
    imp = np.zeros(n, np.int64)
    imp[0] = 1 << 22
    yl, yr = fx.run(effect, imp, np.zeros(n, np.int64), 0, bass, treble)
    y = (yr if cross else yl) / float(1 << 22)
    h = np.abs(np.fft.rfft(y))
    return np.fft.rfftfreq(n, 1 / FS), 20 * np.log10(np.maximum(h, 1e-9))


def plot(path, panels, title):
    """panels: [(subtitle, [(x, y, label)], xlog, (xmin, xmax), (ymin, ymax), xlabel, ylabel)]"""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(1, len(panels), figsize=(6 * len(panels), 4.5), dpi=100)
        axs = np.atleast_1d(axs)
        for ax, (sub, series, xlog, xl, yl, xlab, ylab) in zip(axs, panels):
            for x, y, lab in series:
                (ax.semilogx if xlog else ax.plot)(x, y, lw=1, label=lab)
            ax.set(xlim=xl, ylim=yl, xlabel=xlab, ylabel=ylab, title=sub)
            ax.grid(True, which="both", lw=0.3)
            ax.legend(fontsize=7)
        fig.suptitle(title)
        fig.tight_layout()
        fig.savefig(path)
        return
    except ImportError:
        pass
    wd, ht = 600 * len(panels), 400                     # no matplotlib: plain raster lines, one panel per block
    img = np.full((ht, wd), 255, np.uint8)
    for pi, (sub, series, xlog, xl, yl, xlab, ylab) in enumerate(panels):
        x0 = pi * 600
        img[:, x0] = 0
        for x, y, lab in series:
            xx = np.log10(np.maximum(x, 1e-9)) if xlog else np.asarray(x, float)
            a, b = (np.log10(xl[0]), np.log10(xl[1])) if xlog else xl
            px = ((xx - a) / (b - a) * 590).astype(int) + x0 + 5
            py = ((yl[1] - np.clip(y, yl[0], yl[1])) / (yl[1] - yl[0]) * (ht - 1)).astype(int)
            ok = (px > x0) & (px < x0 + 600)
            img[py[ok], px[ok]] = 0
    raw = b"".join(b"\x00" + img[i].tobytes() for i in range(ht))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", wd, ht, 8, 0, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def main(out):
    os.makedirs(out, exist_ok=True)
    l, r = excerpt()
    settings = {"tone": (1, 7, 6), "crossfeed": (2, 4, 4), "reverb": (3, 4, 4), "width": (4, 4, 4)}
    write_wav(os.path.join(out, "dry.wav"), l, r)
    summary, worst, clipped_total = {}, -200.0, 0
    for name, (e, bass, treble) in settings.items():
        yl, yr = fx.run(e, l, r, 0, bass, treble)
        write_wav(os.path.join(out, f"{name}.wav"), yl, yr)
        peak = 20 * np.log10(max(np.abs(yl).max(), np.abs(yr).max(), 1) / FULL)
        clipped = int(np.count_nonzero((np.abs(yl) >= FULL) | (np.abs(yr) >= FULL)))
        worst, clipped_total = max(worst, peak), clipped_total + clipped
        summary[name] = {"peak_dbfs": round(peak, 2), "clipped": clipped, "bass": bass, "treble": treble}
        print(f"{name:10s} peak {peak:6.2f} dBFS, {clipped} clipped samples")
    tone = []
    for st in (0, 2, 4, 6, 8):
        f, h = response(1, st, 4)
        tone.append((f[1:], h[1:], f"bass {(st - 4) * 3:+d} dB"))
    for st in (0, 2, 6, 8):
        f, h = response(1, 4, st)
        tone.append((f[1:], h[1:], f"treble {(st - 4) * 3:+d} dB"))
    f, hll = response(2)
    _, hlr = response(2, cross=True)
    plot(os.path.join(out, "fx_responses.png"),
         [("tone (first-order shelves, 0 dB max)", tone, True, (20, 20000), (-30, 3), "Hz", "dB"),
          ("crossfeed", [(f[1:], hll[1:], "left -> left"), (f[1:], hlr[1:], "left -> right")], True,
           (20, 20000), (-40, 3), "Hz", "dB")], "FPGA DAC effects: frequency responses (bit-exact model)")
    n = 2 * FS
    imp = np.zeros(n, np.int64)
    imp[0] = 1 << 22
    yl, _ = fx.run(3, imp, np.zeros(n, np.int64))
    wet = yl.astype(float) / (1 << 22)
    wet[0] = 0                                            # the dry impulse
    t = np.arange(n) / FS
    p = np.convolve(wet ** 2, np.ones(480) / 480, "same")  # 10 ms energy envelope
    env = 10 * np.log10(np.maximum(p, 1e-14))
    # Schroeder backward integration, stopped where the envelope comes within 10 dB of the tail's floor (the median
    # of the last 0.25 s): integrating a constant floor would bend the curve into a slow straight line
    floor = np.median(p[-FS // 4:])
    ipk = int(np.argmax(p))
    above = np.nonzero(p[ipk:] > 10 * max(floor, 1e-30))[0]
    iend = ipk + (int(above[-1]) if len(above) else len(p) - 1 - ipk)
    e = np.cumsum((wet[:iend] ** 2)[::-1])[::-1]
    edb = 10 * np.log10(np.maximum(e / e[0], 1e-12))
    # RT60 from a straight-line fit of the decay between -5 and -25 dB (T20, extrapolated to 60 dB)
    fit = np.nonzero((edb <= -5) & (edb >= -25))[0]
    if len(fit) > 10:
        slope = np.polyfit(t[fit], edb[fit], 1)[0]
        rt60 = -60.0 / slope if slope < 0 else float("nan")
    else:
        rt60 = float("nan")
    floor_db = 10 * np.log10(max(floor, 1e-30) / p[ipk])
    print(f"reverb tail floor: {floor_db:.1f} dB below the envelope peak (a stuck feedback loop shows up here)")
    edb = np.concatenate([edb, np.full(n - iend, edb[-1] if len(edb) else -120.0)])
    plot(os.path.join(out, "reverb_ir.png"),
         [("impulse response energy (10 ms)", [(t, env, "reverb (L in -> L out)"), (t, edb + env.max(), "Schroeder decay")],
           False, (0, 2), (-110, 0), "s", "dB")], f"Reverb: RT60 {rt60:.2f} s (bit-exact model)")
    summary["reverb"]["rt60_s"] = round(rt60, 2)
    json.dump(summary, open(os.path.join(out, "fx_demo.json"), "w"), indent=1)
    print(f"reverb RT60: {rt60:.2f} s")
    print(f"wavs: {len(settings) + 1}")
    print(f"worst peak: {worst:.2f} dBFS")
    print(f"clipped: {clipped_total}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "fx_out")
