"""dac-sim step: the whole conversion, from 48 kHz samples to the balanced output, with an FFT and a noise budget.

    python3 sim/dac_sim.py <out dir>      # writes dac_fft.png, dac_sim.json; prints the summary keys

Chain (one channel, both legs), as built in hardware/gen_sch.py:
  1 kHz sine, 24-bit, 48 kHz -> model.interpolate (halfband 2x + CIC3 x64, as the gateware) -> model.dsm (bit-exact
  to the Verilog) -> two legs (P = bit, N = not bit), each a 16-flop 74LVC574 shift register clocked at 128 fs whose
  outputs feed the summing node through the FIR_R resistors (triangle weights 1..8..1, every resistor 0.1 % sigma):
    - clock jitter, white, common to all flops of an edge: 0.65 ps rms (SX3M-class CMOS XO with a -150 dBc/Hz floor,
      integrated to 20 MHz; the datasheet has no phase-noise plot) + 0.25 ps 74LVC163 / 574 additive per flop;
    - rise / fall asymmetry per flop: tr 1.5 ns, tf 1.3 ns; 5 % sigma per chip (shared by the P and N flops of a tap,
      which sit in one die), 1 % sigma flop to flop inside a chip;
    - +3V3_REF noise: LT3045, 0.8 uVrms (10 Hz-100 kHz), multiplies both legs;
  -> difference amplifier (270 ohm over the network's 145 ohm) -> Sallen-Key (470 ohm) -> balanced buffer / inverter
  (300 ohm), with the OPA1612 (1.1 nV/rtHz, 1.7 pA/rtHz) and every resistor's thermal noise.
Metrics at the balanced output: THD+N at -1 dBFS (20 Hz-20 kHz), SNR, dynamic range A-weighted (-60 dBFS method), and
the in-band contribution of each error source on its own (the noise budget).
"""
import json
import os
import struct
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model  # noqa: E402
from check_gateware import bh7  # noqa: E402

FS_IN, OSR = 48000, 128
FS = FS_IN * OSR
N = 2 ** 18
F0 = 1000.0 * round(1000.0 * N / FS) / (1000.0 * N / FS)      # coherent with the FFT length
VREF = 3.3
FIR_R = np.array([5.1e3, 2.7e3, 1.8e3, 1.2e3, 1e3, 820, 680, 560,
                  560, 680, 820, 1e3, 1.2e3, 1.8e3, 2.7e3, 5.1e3])           # = gen_sch.py FIR_R
FSO, NO = 2 * FS, 2 * N        # the flops run at 2 x the modulator rate: return-to-zero (bit, then 0)
NT = len(FIR_R)
R_TOL = 0.001
JIT_CLK, JIT_FF = 0.65e-12, 0.25e-12
TR, TF, T_CHIP, T_FF = 1.5e-9, 1.3e-9, 0.05, 0.01
REF_UV = 0.8e-6
KT4 = 1.66e-20
RF, R_SK, R_INV = 220.0, 470.0, 300.0
RTH = 1.0 / np.sum(1.0 / FIR_R)                # Thevenin resistance of one leg's network
GAIN = RF / RTH
rng = np.random.default_rng(1)


def stage_noise():
    """Output noise densities (V/rtHz): single-ended after the Sallen-Key, and the balanced pair."""
    en, inn = 1.1e-9, 1.7e-12
    ng = 1 + RF / RTH
    rp = RTH * RF / (RTH + RF)
    diff = (en * ng) ** 2 + KT4 * RTH * GAIN ** 2 + KT4 * RF + KT4 * rp * ng ** 2 + (inn * RF) ** 2 \
        + (inn * rp * ng) ** 2
    se = diff + en ** 2 + KT4 * 2 * R_SK + (inn * 2 * R_SK) ** 2
    buf = en ** 2
    inv = (2 * en) ** 2 + 2 * KT4 * R_INV + (inn * R_INV) ** 2
    bal = 4 * se + buf + inv
    return np.sqrt(se), np.sqrt(bal)


def a_weight(f):
    f2 = f * f
    ra = 12194 ** 2 * f2 * f2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))
    return ra / 0.7943    # 0 dB at 1 kHz


# the board's parts, drawn once: the same FIR resistors and flops for every run
R_LEG = [FIR_R * (1 + R_TOL * rng.standard_normal(NT)) for _ in range(2)]
_chip = rng.standard_normal((NT // 4 + 1, 2))                         # per chip (4 taps): tr, tf
TRF = []
for leg in range(2):
    tr = TR * (1 + T_CHIP * _chip[np.arange(NT) // 4, 0] + T_FF * rng.standard_normal(NT))
    tf = TF * (1 + T_CHIP * _chip[np.arange(NT) // 4, 1] + T_FF * rng.standard_normal(NT))
    TRF.append((tr, tf))


def run(level_dbfs):
    """Balanced output components (V): ideal, jitter, ISI, reference noise, analog noise."""
    n_in = N // OSR + 600
    t = np.arange(n_in) / FS_IN
    x = np.round(10 ** (level_dbfs / 20) * (2 ** 23 - 1) * np.sin(2 * np.pi * F0 * t)).astype(np.int64)
    u = model.interpolate(x, OSR // 2)[-N:]
    b = model.dsm(u).astype(float)
    # return-to-zero, as the gateware drives the pins: P = bit then 0, N = not bit then 0, at 2 x the rate
    p2 = np.zeros(NO)
    n2 = np.zeros(NO)
    p2[0::2] = b
    n2[0::2] = 1.0 - b
    dt_clk = JIT_CLK * rng.standard_normal(NO)
    comp = {"ideal": 0.0, "jitter": 0.0, "isi": 0.0}
    for li, leg in enumerate((p2, n2)):
        sgn = 1.0 if li == 0 else -1.0
        w = (1.0 / R_LEG[li]) / np.sum(1.0 / FIR_R)
        tr, tf = TRF[li]
        for k in range(NT):
            q = np.roll(leg, k)
            dq = q - np.roll(q, 1)
            dt = dt_clk + JIT_FF * rng.standard_normal(NO)
            comp["ideal"] = comp["ideal"] + sgn * w[k] * q
            comp["jitter"] = comp["jitter"] - sgn * w[k] * dq * dt * FSO
            comp["isi"] = comp["isi"] - sgn * w[k] * (np.maximum(dq, 0) * tr[k] / 2 - np.maximum(-dq, 0) * tf[k] / 2) * FSO
    k_out = 2 * GAIN * VREF                                         # balanced: hot - cold = 2 x SE
    out = {k: k_out * v for k, v in comp.items()}
    out["ideal"] = out["ideal"] - out["ideal"].mean()
    ref = REF_UV / VREF / np.sqrt(1e5) * np.sqrt(FSO / 2) * rng.standard_normal(NO)
    out["reference"] = out["ideal"] * ref
    out["analog"] = stage_noise()[1] * np.sqrt(FSO / 2) * rng.standard_normal(NO)
    return out


def spectrum(v):
    w = bh7(len(v))
    s = 2 * np.abs(np.fft.rfft(v * w)) ** 2 / (FSO * np.sum(w ** 2))      # V^2/Hz
    return np.fft.rfftfreq(len(v), 1 / FSO), s


def bins(f):
    df = FSO / NO
    k0 = int(round(F0 / df))
    sig = np.zeros(len(f), bool)
    sig[k0 - 8:k0 + 9] = True
    harm = np.zeros(len(f), bool)
    for h in range(2, 10):
        kh = int(round(h * F0 / df))
        harm[kh - 8:kh + 9] = True
    band = (f >= max(20.0, 8 * df)) & (f <= 20e3)          # above the window's DC main lobe
    return sig, harm, band, df


def metrics(v):
    f, s = spectrum(v)
    sig_b, harm, band, df = bins(f)
    sig = s[sig_b].sum() * df
    nd = s[band & ~sig_b].sum() * df
    noise = s[band & ~sig_b & ~harm].sum() * df
    nd_a = (s * a_weight(np.maximum(f, 1.0)) ** 2)[band & ~sig_b].sum() * df
    return dict(sig_vrms=np.sqrt(sig), thdn_db=10 * np.log10(nd / sig), snr_db=10 * np.log10(sig / noise),
                nd_a=nd_a, noise_uv=np.sqrt(noise) * 1e6), (f, s)


def budget(comps, sig_vrms):
    """In-band (20 Hz-20 kHz, signal bins out) rms of each source on its own, in uV and dB below the signal."""
    out = {}
    for name, v in comps.items():
        f, s = spectrum(v)
        sig_b, _, band, df = bins(f)
        p = s[band & ~sig_b].sum() * df
        out[name] = (np.sqrt(p) * 1e6, 10 * np.log10(p / sig_vrms ** 2 + 1e-300))
    return out


def png(path, f, s, title):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(10, 5), dpi=100)
        ax.semilogx(f[1:], 10 * np.log10(s[1:] + 1e-30) + 10 * np.log10(FS / N), lw=0.6)
        ax.axvspan(20, 20e3, color="0.92")
        ax.set(xlim=(20, FS / 2), ylim=(-220, 20), xlabel="Hz", ylabel="dBV per bin", title=title)
        ax.grid(True, which="both", lw=0.3)
        fig.tight_layout()
        fig.savefig(path)
        return
    except ImportError:
        pass
    wd, ht = 1000, 500                                   # no matplotlib: a plain raster plot
    img = np.full((ht, wd), 255, np.uint8)
    for db in range(-200, 21, 20):
        img[int((20 - db) / 240 * (ht - 1)), :] = 200
    lf = np.log10(np.maximum(f[1:], 1))
    xs = ((lf - np.log10(20)) / (np.log10(FS / 2) - np.log10(20)) * (wd - 1)).astype(int)
    ys = ((20 - np.clip(10 * np.log10(s[1:] + 1e-30) + 10 * np.log10(FS / N), -220, 20)) / 240 * (ht - 1)).astype(int)
    ok = (xs >= 0) & (xs < wd)
    img[ys[ok], xs[ok]] = 0
    raw = b"".join(b"\x00" + img[r].tobytes() for r in range(ht))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", wd, ht, 8, 0, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def main(out):
    os.makedirs(out, exist_ok=True)
    c1 = run(-1.0)
    full = sum(c1.values())
    m1, (f, s) = metrics(full)
    c60 = run(-60.0)
    m60, _ = metrics(sum(c60.values()))
    dr_a = 60.0 + 10 * np.log10(m60["sig_vrms"] ** 2 / m60["nd_a"])
    bud = budget(c1, m1["sig_vrms"])
    res = {"thdn_db": round(m1["thdn_db"], 1), "snr_db": round(m1["snr_db"], 1), "dr_a_db": round(dr_a, 1),
           "noise_floor_uv": round(m60["noise_uv"], 2), "out_vrms_bal_m1dbfs": round(m1["sig_vrms"], 3),
           "rth_ohm": round(RTH, 1), "gain": round(GAIN, 3),
           "budget_uv_db": {k: [round(a, 3), round(d, 1)] for k, (a, d) in bud.items()}}
    png(os.path.join(out, "dac_fft.png"), f, s,
        f"Balanced out, 1 kHz -1 dBFS: THD+N {res['thdn_db']} dB, DR(A) {res['dr_a_db']} dB")
    json.dump(res, open(os.path.join(out, "dac_sim.json"), "w"), indent=1)
    print(f"network: {NT} taps per leg, Rth {RTH:.1f} ohm, gain {GAIN:.3f}")
    print("noise budget at -1 dBFS (20 Hz-20 kHz, each source alone, balanced out):")
    for k, (a, d) in bud.items():
        label = "modulator (in-band quantization noise)" if k == "ideal" else k
        print(f"  {label:40s} {a:10.3f} uV  {d:7.1f} dB")
    print("noise budget at -60 dBFS (what sets DR(A)):")
    for k, (a, d) in budget(c60, m60["sig_vrms"]).items():
        print(f"  {k:40s} {a:10.3f} uV  {d:7.1f} dB")
    f6, s6 = spectrum(sum(c60.values()))
    sig_b, harm, band, df = bins(f6)
    hp = s6[band & harm & ~sig_b].sum() * df
    print(f"  harmonic bins (2..9 x 1 kHz) at -60 dBFS: {np.sqrt(hp) * 1e6:.3f} uV; A-weighted N+D "
          f"{np.sqrt(m60['nd_a']) * 1e6:.3f} uV")
    print(f"output: {res['out_vrms_bal_m1dbfs']} Vrms balanced at -1 dBFS")
    print(f"SNR: {res['snr_db']} dB")
    print(f"THD+N: {res['thdn_db']} dB")
    print(f"DR(A): {res['dr_a_db']} dB")
    print(f"noise floor: {res['noise_floor_uv']} uV (20 Hz-20 kHz, balanced)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sim_out")
