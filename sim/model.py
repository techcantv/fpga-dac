"""FPGA DAC signal-processing model: the single source of the gateware's numbers.

    python3 sim/model.py --vh <dir>/coefs.vh      # write the Verilog include (DSM, halfband, volume tables)

- NTF: 5th-order, zeros at DC, Butterworth-highpass poles placed for |NTF| max = HINF (1.5). Realised as a CIFB chain of
  five delaying integrators with unit inter-stage gains (no multipliers): s1 += u - a1 y, s_i += s_(i-1) - a_i y,
  y = sign(s5). Then 1/NTF = 1 + sum a_i I^(6-i), I = z^-1 / (1 - z^-1), so the a_i follow from the NTF's
  denominator by a linear solve. STF(DC) = 1/a1: the input is pre-scaled by a1 * FS_MOD.
- Fixed point: 1.0 = 2^F, W-bit two's-complement states; dsm() is bit-exact to gateware/dac.v.
- Halfband: 131-tap Kaiser (beta 10) 2x interpolator, 18-bit coefficients (centre = 2^16).
- Volume: 0.5 dB steps, gain Q1.15 (32768 = 0 dB), index 0..160 (-80 dB).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ORDER, HINF = 5, 1.5
F, W = 40, 48                 # DSM fixed point (1.0 = 2^40: the scaled input a1*u keeps > 24 bits), widest state
WS = (42, 44, 46, 47, 48)     # per-stage state widths (two's complement, wrapping): the early integrators carry the
                              # small a1..a3 terms; dsm(stats=) reports the headroom actually used
FS_MOD = 0.524                # 0 dBFS -> modulation index 0.524: 2.0 Vrms SE with the RTZ output and 220R / 67R
HB_TAPS, HB_BETA = 131, 10.0
VOL_STEPS = 161


def _ntf_den(wc):
    k = np.arange(ORDER)
    p_lp = np.exp(1j * np.pi * (2 * k + ORDER + 1) / (2 * ORDER))     # analog Butterworth LP poles
    p_hp = wc / p_lp                                                    # LP -> HP
    z = (1 + p_hp) / (1 - p_hp)                                         # bilinear, T = 2
    return np.real(np.poly(z))


def design():
    """NTF numerator D, denominator A (polynomials in z^-1, monic) with max|NTF| = HINF."""
    D = np.real(np.poly(np.ones(ORDER)))
    lo, hi = 1e-4, 2.0
    for _ in range(200):
        wc = np.sqrt(lo * hi)
        A = _ntf_den(wc)
        if abs(np.polyval(D, -1) / np.polyval(A, -1)) > HINF:
            hi = wc
        else:
            lo = wc
    return D, _ntf_den(lo)


def cifb_coefs():
    D, A = design()
    M = np.zeros((ORDER + 1, ORDER))
    for i in range(1, ORDER + 1):
        p = np.concatenate([np.zeros(ORDER + 1 - i), np.atleast_1d(np.real(np.poly(np.ones(i - 1))))])
        M[:, i - 1] = p
    a, *_ = np.linalg.lstsq(M, A - D, rcond=None)
    return a


def fixed():
    a = cifb_coefs()
    A = [int(round(v * 2 ** F)) for v in a]
    kq = sum(s * (1 << p) for s, p in kq_terms())
    assert 2 ** 18 < kq < 2 ** 30, kq
    return A, kq


def kq_terms(n=3):
    """The input scale a1 * FS_MOD * 2^(F-23+KSHIFT) as n signed powers of two (CSD, greedy): the gateware
    multiplies by shifts and adds (no DSP block), the model by their exact sum, so both stay bit-exact; the
    rounding only changes the full-scale gain by a fraction of a percent."""
    r = cifb_coefs()[0] * FS_MOD * 2.0 ** (F - 23 + KSHIFT)
    out = []
    for _ in range(n):
        p = int(round(np.log2(abs(r))))
        s = 1 if r > 0 else -1
        out.append((s, p))
        r -= s * 2.0 ** p
    return out


def _kshift():
    """u = (x24 * KQ) >>> KSHIFT with KQ = a1 * FS_MOD * 2^(F-23+KSHIFT) in [2^20, 2^21): 21 bits of gain."""
    g, ks = cifb_coefs()[0] * FS_MOD * 2.0 ** (F - 23), 0
    while g * 2 ** ks < 2 ** 20:
        ks += 1
    while g * 2 ** ks >= 2 ** 21:
        ks -= 1
    return ks


KSHIFT = _kshift()


def wrap(v, w=W):
    v &= (1 << w) - 1
    return v - (1 << w) if v >> (w - 1) else v


def dsm(u24, A=None, kq=None, stats=None):
    """Bit-exact model of dsm5 in dac.v: u24 = the interpolator's 24-bit samples at the modulator rate.
    Returns the output bits (1 = +1, 0 = -1). stats: a dict that receives the largest |state| per stage and the
    headroom left in bits against WS (negative = the state wrapped)."""
    if A is None:
        A, kq = fixed()
    a1, a2, a3, a4, a5 = A
    w1, w2, w3, w4, w5 = WS
    s1 = s2 = s3 = s4 = s5 = 0
    m = [0] * 5
    out = np.empty(len(u24), np.int8)
    for n, x in enumerate(u24):
        ui = (int(x) * kq) >> KSHIFT
        if s5 >= 0:
            out[n], f = 1, 1
        else:
            out[n], f = 0, -1
        s1, s2, s3, s4, s5 = (wrap(s1 + ui - f * a1, w1), wrap(s2 + s1 - f * a2, w2), wrap(s3 + s2 - f * a3, w3),
                              wrap(s4 + s3 - f * a4, w4), wrap(s5 + s4 - f * a5, w5))
        if stats is not None:
            m = [max(a, abs(b)) for a, b in zip(m, (s1, s2, s3, s4, s5))]
    if stats is not None:
        stats["max_abs"] = m
        stats["headroom_bits"] = [round(w - 1 - np.log2(max(v, 1)), 1) for w, v in zip(WS, m)]
    return out


def halfband():
    n = np.arange(HB_TAPS) - (HB_TAPS - 1) / 2
    h = np.sinc(n / 2) * np.kaiser(HB_TAPS, HB_BETA)        # x2 gain: centre tap 1.0
    return np.round(h * 2 ** 16).astype(np.int64)


def hb_phase0():
    """The 66 taps of the halfband's even phase (y[2m] = sum c[j] x[m-j]), 16-bit at 2^15 (the largest is 0.64);
    y[2m+1] = x[m-32] (the centre tap, 1.0, is a plain delay)."""
    n = np.arange(HB_TAPS) - (HB_TAPS - 1) / 2
    h = np.sinc(n / 2) * np.kaiser(HB_TAPS, HB_BETA)
    c = h[0::2]
    c = (c + c[::-1]) / 2                  # exactly symmetric: the gateware folds c[k] = c[65-k] into one multiply
    return np.round(c * 2 ** 15).astype(np.int64)


def vol_table():
    """Q0.15 gains: 32767 = 0 dB (16-bit signed with the sign bit: one 16 x 24 multiplier)."""
    return [min(32767, int(round(32768 * 10 ** (-0.5 * v / 20)))) for v in range(VOL_STEPS)]


def interpolate(x24, R=64):
    """Float model of the gateware's halfband 2x + CIC3 xR (zero-stuffed), output rounded to 24-bit ints."""
    h = halfband() / 2 ** 16
    up = np.zeros(2 * len(x24))
    up[0::2] = x24
    y = np.convolve(up, h)[:len(up)]
    z = np.zeros(R * len(y))
    z[0::R] = y
    for _ in range(3):
        z = np.convolve(z, np.ones(R))[:len(z)]
    z /= R ** 2
    return np.clip(np.round(z), -2 ** 23, 2 ** 23 - 1).astype(np.int64)


def write_vh(path):
    A, kq = fixed()
    c = hb_phase0()
    lines = ["// generated by sim/model.py: do not edit", f"localparam integer DSM_W = {W};"]
    lines += [f"localparam integer DSM_W{i} = {w};" for i, w in enumerate(WS, 1)]

    def lit(v, w):                       # sized literal: an unsized decimal is only 32 bits wide in Verilog
        return f"-{w}'sd{-v}" if v < 0 else f"{w}'sd{v}"
    for i, v in enumerate(A, 1):
        lines.append(f"localparam signed [{W - 1}:0] DSM_A{i} = {lit(v, W)};")
    lines += [f"localparam signed [31:0] DSM_KQ = {lit(kq, 32)};", f"localparam integer DSM_KSHIFT = {KSHIFT};",
              "// u * DSM_KQ as shifts and adds (no DSP block): the same integer product as model.dsm()",
              "// (|u| < 2^23, KQ < 2^21: the product fits 48 bits)",
              "function signed [47:0] kq_mul(input signed [23:0] u);",
              "  reg signed [47:0] ue;", "  begin", "    ue = {{24{u[23]}}, u};",
              "    kq_mul = " + " ".join(("+ " if s > 0 else "- ") + f"(ue <<< {p})" for s, p in kq_terms()) + ";",
              "  end", "endfunction",
              "// the same product in two pipeline stages (dsm5_st): kq_first(u) + kq_last(u) = kq_mul(u)",
              "function signed [47:0] kq_first(input signed [23:0] u);",
              "  reg signed [47:0] ue;", "  begin", "    ue = {{24{u[23]}}, u};",
              "    kq_first = " + " ".join(("+ " if s > 0 else "- ") + f"(ue <<< {p})" for s, p in kq_terms()[:2]) + ";",
              "  end", "endfunction",
              "function signed [47:0] kq_last(input signed [23:0] u);",
              "  reg signed [47:0] ue;", "  begin", "    ue = {{24{u[23]}}, u};",
              "    kq_last = " + " ".join(("+ " if s > 0 else "- ") + f"(ue <<< {p})" for s, p in kq_terms()[2:]) + ";",
              "  end", "endfunction",
              "function signed [15:0] hb_coef(input [6:0] k);", "  case (k)"]
    lines += [f"    7'd{j}: hb_coef = {int(v)};" for j, v in enumerate(c)]
    lines += ["    default: hb_coef = 0;", "  endcase", "endfunction",
              "function signed [15:0] vol_gain(input [7:0] v);", "  case (v)"]
    lines += [f"    8'd{j}: vol_gain = {g};" for j, g in enumerate(vol_table())]
    lines += ["    default: vol_gain = 0;", "  endcase", "endfunction"]
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    d = os.path.dirname(path)            # the same tables as block-RAM initialisers (inside an initial block)
    with open(os.path.join(d, "vol_init.vh"), "w") as f:
        f.write("\n".join(f"vrom[{i}] = {g};" for i, g in enumerate(vol_table())) + "\n")
    with open(os.path.join(d, "hb_init.vh"), "w") as f:
        f.write("\n".join(f"crom[{i}] = {int(v)};" for i, v in enumerate(c[:33])) + "\n")
    print(f"coefs: a = {[round(v / 2 ** F, 6) for v in A]}, KQ {kq}, halfband {len(c)} taps -> {path}")
    import fx                            # the effects engine's program, coefficient table and start addresses
    fx.write_vh(os.path.join(os.path.dirname(path), "fx_init.vh"), os.path.join(os.path.dirname(path), "fx.vh"))


if __name__ == "__main__":
    if "--vh" in sys.argv:
        write_vh(sys.argv[sys.argv.index("--vh") + 1])
    else:
        A, kq = fixed()
        print("CIFB a:", [v / 2 ** F for v in A], "KQ", kq)
