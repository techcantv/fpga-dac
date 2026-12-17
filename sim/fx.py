"""The FPGA DAC's effects engine: instruction set, programs, coefficient table and the bit-exact interpreter.

The gateware (gateware/dac.v, module fx) runs one of these programs per input sample, before the interpolator, at
fs <= 96 kHz (above that, and for effect 0, the samples pass untouched: bypass is today's path, bit for bit).

Machine: 42-bit accumulator ACC; register file R[0..63] of 24-bit samples (R0 = left in, R1 = right in, loaded by the
engine); delay memory of 32768 16-bit words (two SPRAMs) in 8 lines of 4096 (line k at k*4096, circular on the
sample counter n, which counts the samples the engine has run since its memory was last cleared); M = the word
last read from the delay memory. Coefficients are 16-bit Q2.13 (8192 = 1.0), from a 256-entry table.

  op  name  fields (a = word[19:8], b = word[7:0])      effect
  0   END                                                 outputs done, n += 1
  1   CLR                                                 ACC = 0
  2   MACR  a = register, b = coefficient selector        ACC += R[a] * C(b)
  3   MACM  b = coefficient selector                      ACC += M * C(b)
  4   STR   a = register                                  R[a] = sat24(ACC >> 13)
  5   RDM   a = delay, b = line << 4 | shift code         M = mem[line][(n - delay) % 4096] << SHIFT[code]
  6   WRM   b = line << 4 | shift code                    mem[line][n % 4096] = sat16(ACC / 2^(13 + SHIFT[code]),
                                                          truncated toward zero)
  7   OUT   b = channel                                   Y[b] = sat24(ACC >> 13)

Coefficient selector b: b[7:6] = bank, 0 static: entry 32 j + b[4:0] (j = 0 at 44.1 / 48 kHz, 1 at 88.2 / 96 kHz);
1 bass: 64 + 4 (9 j + bass) + b[1:0]; 2 treble: 136 + 4 (9 j + treble) + b[1:0]. Shifts are arithmetic (floor),
saturation clamps to the signed range. The 44.1 kHz family uses the 48 kHz tables (corner frequencies 8 % lower).

Effects (headroom: every effect's gain is at most 0 dB, so a 0 dBFS input never clips; the saturating stores are
only a backstop, e.g. for the reverb on sustained resonant tones):
  1 tone       first-order low shelf (200 Hz) then high shelf (3 kHz), -12..+12 dB in 3 dB steps (setting 0..8, 4 = flat).
               A boost is applied as a cut of the rest (the shelf is normalised to a 0 dB maximum). First-order
               shelves, not biquads: a 16-bit 200 Hz biquad's poles sit too close to z = 1 for Q2.13 coefficients.
  2 crossfeed  each ear gets 0.78 x its own channel + 0.22 x the other one, delayed 0.3 ms and low-passed at 700 Hz.
  3 reverb     Schroeder / Freeverb small room: (L + R) x 0.015 into 4 damped combs (1116 / 1188 / 1277 / 1356
               samples at 48 kHz, feedback 0.70, damping 0.3: RT60 ~0.55 s) and 2 allpasses (556 / 441, 0.5);
               out = 0.6 dry + 0.4 wet. The delay lines store 16-bit words truncated toward zero.
  4 width      stereo width 1.6 (M/S), scaled by 0.62 so it cannot clip: L' = 0.806 L - 0.186 R.
"""
import math
import os

import numpy as np

SH = 13
ONE = 1 << SH
SHIFT = (8, 5, 7, 6)                     # delay-line storage shift codes
LINE = 4096
EFFECTS = ("bypass", "tone", "crossfeed", "reverb", "width")
RATES = (48000, 96000)
TONE_STEPS = 9                           # -12 .. +12 dB
END, CLR, MACR, MACM, STR, RDM, WRM, OUT = range(8)

# static coefficients (index within the static bank)
S_ONE, S_NEG, S_XFB, S_XFA, S_DIR, S_CRS, S_GIN, S_FB, S_DMP, S_DMP1, S_AP, S_DRY, S_WET, S_WA, S_WB = range(15)
# registers
R_XL, R_XR = 0, 1
R_TONE = (2, 6)                          # bass x1, bass y1, treble x1, treble y1 per channel
R_LPL, R_LPR, R_IN, R_SUM, R_F = 10, 11, 12, 13, 14
COMB_D = (1116, 1188, 1277, 1356)
AP_D = (556, 441)
XF_D_MS = 0.3


def q(v):
    r = int(round(v * ONE))
    assert -32768 <= r <= 32767, v
    return r


def static_coefs(fs):
    a = math.exp(-2 * math.pi * 700.0 / fs)
    c = [0] * 32
    c[S_ONE], c[S_NEG] = q(1.0), q(-1.0)
    c[S_XFB], c[S_XFA] = q(1 - a), q(a)
    # crossfeed: the other side low-passed at 700 Hz, -3.5 dB under the direct sound (owner, 16 Dec: "more intense")
    c[S_DIR], c[S_CRS] = q(0.6), q(0.4)
    # hall: comb feedback 0.92, damping 0.2, input 0.007 (music stays far below the delay-line limit; a full-scale square at a comb resonance saturates, the backstop), wetter mix
    c[S_GIN], c[S_FB], c[S_DMP], c[S_DMP1], c[S_AP] = q(0.007), q(0.92), q(0.2), q(0.8), q(0.5)
    c[S_DRY], c[S_WET] = q(0.45), q(1.0)
    # width: side x3, mid x1, all scaled by 1/3 so no input gains more than 0 dB
    sw, s = 3.0, 1 / 3.0
    c[S_WA], c[S_WB] = q(s * (1 + sw) / 2), q(s * (1 - sw) / 2)
    return c


def shelf(fs, fc, gain_db, low):
    """First-order shelf (bilinear), normalised to a 0 dB maximum: (b0, b1, -a1)."""
    g = 10 ** (gain_db / 20)
    k = math.tan(math.pi * fc / fs)
    if low:          # (s + g wc) / (s + wc): DC g, HF 1
        b0, b1 = (1 + g * k) / (1 + k), (g * k - 1) / (1 + k)
    else:            # (g s + wc) / (s + wc): DC 1, HF g
        b0, b1 = (g + k) / (1 + k), (k - g) / (1 + k)
    a1n = (1 - k) / (1 + k)
    s = 1 / max(g, 1.0)
    return q(b0 * s), q(b1 * s), q(a1n)


def coef_table():
    t = [0] * 256
    for j, fs in enumerate(RATES):
        t[32 * j:32 * j + 32] = static_coefs(fs)
        for st in range(TONE_STEPS):
            db = (st - 4) * 3.0
            t[64 + 4 * (9 * j + st):64 + 4 * (9 * j + st) + 3] = shelf(fs, 200.0, db, True)
            t[136 + 4 * (9 * j + st):136 + 4 * (9 * j + st) + 3] = shelf(fs, 3000.0, db, False)
    return t


def coef_addr(b, j, bass, treble):
    bank = (b >> 6) & 3
    if bank == 0:
        return 32 * j + (b & 31)
    if bank == 1:
        return 64 + 4 * (9 * j + bass) + (b & 3)
    return 136 + 4 * (9 * j + treble) + (b & 3)


def ins(op, a=0, b=0):
    return (op << 20) | ((a & 0xFFF) << 8) | (b & 0xFF)


def program(effect, j):
    """The instruction list of one effect at rate index j."""
    p = []

    def mac(r, b):
        p.append(ins(MACR, r, b))
    bass, treb = 1 << 6, 2 << 6
    if effect == 1:                                    # tone
        for ch in (0, 1):
            bx1, by1, tx1, ty1 = (R_TONE[ch] + i for i in range(4))
            x = R_XL if ch == 0 else R_XR
            p.append(ins(CLR)); mac(x, bass | 0); mac(bx1, bass | 1); mac(by1, bass | 2); p.append(ins(STR, by1))
            p.append(ins(CLR)); mac(x, S_ONE); p.append(ins(STR, bx1))
            p.append(ins(CLR)); mac(by1, treb | 0); mac(tx1, treb | 1); mac(ty1, treb | 2)
            p.append(ins(STR, ty1)); p.append(ins(OUT, 0, ch))
            p.append(ins(CLR)); mac(by1, S_ONE); p.append(ins(STR, tx1))
    elif effect == 2:                                  # crossfeed
        d = int(round(XF_D_MS * 1e-3 * RATES[j]))
        sh8 = 0
        p.append(ins(CLR)); mac(R_XL, S_ONE); p.append(ins(WRM, 0, 6 << 4 | sh8))
        p.append(ins(CLR)); mac(R_XR, S_ONE); p.append(ins(WRM, 0, 7 << 4 | sh8))
        for ch, other_line, lp, own in ((0, 7, R_LPR, R_XL), (1, 6, R_LPL, R_XR)):
            p.append(ins(RDM, d, other_line << 4 | sh8))
            p.append(ins(CLR)); p.append(ins(MACM, 0, S_XFB)); mac(lp, S_XFA); p.append(ins(STR, lp))
            p.append(ins(CLR)); mac(own, S_DIR); mac(lp, S_CRS); p.append(ins(OUT, 0, ch))
    elif effect == 3:                                  # reverb
        sc, sa = 1, 2                                  # shift codes: combs << 5, allpasses << 7
        p.append(ins(CLR)); mac(R_XL, S_GIN); mac(R_XR, S_GIN); p.append(ins(STR, R_IN))
        p.append(ins(CLR)); p.append(ins(STR, R_SUM))
        for k, dk in enumerate(COMB_D):
            dk = dk * (j + 1)
            p.append(ins(RDM, dk, k << 4 | sc))
            p.append(ins(CLR)); mac(R_SUM, S_ONE); p.append(ins(MACM, 0, S_ONE)); p.append(ins(STR, R_SUM))
            p.append(ins(CLR)); p.append(ins(MACM, 0, S_DMP1)); mac(R_F + k, S_DMP); p.append(ins(STR, R_F + k))
            p.append(ins(CLR)); mac(R_IN, S_ONE); mac(R_F + k, S_FB); p.append(ins(WRM, 0, k << 4 | sc))
        for i, da in enumerate(AP_D):
            line = 4 + i
            p.append(ins(RDM, da * (j + 1), line << 4 | sa))
            p.append(ins(CLR)); mac(R_SUM, S_ONE); p.append(ins(MACM, 0, S_AP)); p.append(ins(WRM, 0, line << 4 | sa))
            p.append(ins(CLR)); p.append(ins(MACM, 0, S_ONE)); mac(R_SUM, S_NEG); p.append(ins(STR, R_SUM))
        p.append(ins(CLR)); mac(R_XL, S_DRY); mac(R_SUM, S_WET); p.append(ins(OUT, 0, 0))
        p.append(ins(CLR)); mac(R_XR, S_DRY); mac(R_SUM, S_WET); p.append(ins(OUT, 0, 1))
    elif effect == 4:                                  # width
        p.append(ins(CLR)); mac(R_XL, S_WA); mac(R_XR, S_WB); p.append(ins(OUT, 0, 0))
        p.append(ins(CLR)); mac(R_XR, S_WA); mac(R_XL, S_WB); p.append(ins(OUT, 0, 1))
    p.append(ins(END))
    return p


def rom():
    """(words, start[effect][j]): every program of effects 1..4 at both rates, in one 512-word ROM."""
    words, start = [], [[0, 0] for _ in EFFECTS]
    for e in range(1, len(EFFECTS)):
        for j in (0, 1):
            start[e][j] = len(words)
            words += program(e, j)
    assert len(words) <= 512, len(words)
    return words, start


def sat(v, bits):
    lo, hi = -(1 << (bits - 1)), (1 << (bits - 1)) - 1
    return lo if v < lo else hi if v > hi else v


ACC_W = 42                               # accumulator width (a few 2^38 products cannot reach 2^41)


def wrap48(v):
    """The accumulator's wrap (42 bits; the name predates the narrowing)."""
    v &= (1 << ACC_W) - 1
    return v - (1 << ACC_W) if v >> (ACC_W - 1) else v


def tz_shift(v, k):
    """v / 2^k truncated toward zero: a feedback loop of gain < 1 always decays to 0 (floor sticks at -1 LSB,
    round-to-nearest at +-1)."""
    return -((-v) >> k) if v < 0 else v >> k


class Engine:
    """Bit-exact model of the fx module: call step(xl, xr) once per input sample."""

    def __init__(self, effect, j=0, bass=4, treble=4):
        self.p = program(effect, j)
        self.c = coef_table()
        self.j, self.bass, self.treble = j, bass, treble
        self.r = [0] * 64
        self.mem = [0] * (8 * LINE)
        self.n = 0

    def step(self, xl, xr):
        r, mem, c = self.r, self.mem, self.c
        r[0], r[1] = int(xl), int(xr)
        acc, m, y = 0, 0, [0, 0]
        for w in self.p:
            op, a, b = w >> 20, (w >> 8) & 0xFFF, w & 0xFF
            if op == END:
                break
            if op == CLR:
                acc = 0
            elif op == MACR:
                acc = wrap48(acc + r[a & 63] * c[coef_addr(b, self.j, self.bass, self.treble)])
            elif op == MACM:
                acc = wrap48(acc + m * c[coef_addr(b, self.j, self.bass, self.treble)])
            elif op == STR:
                r[a & 63] = sat(acc >> SH, 24)
            elif op == RDM:
                line, s = (b >> 4) & 7, SHIFT[b & 3]
                m = mem[line * LINE + ((self.n - a) & (LINE - 1))] << s
            elif op == WRM:
                line, s = (b >> 4) & 7, SHIFT[b & 3]
                # truncated toward zero: floor leaves a decaying feedback loop stuck at -1 LSB, rounding at +-1
                mem[line * LINE + (self.n & (LINE - 1))] = sat(tz_shift(acc, SH + s), 16)
            elif op == OUT:
                y[b & 1] = sat(acc >> SH, 24)
        self.n = (self.n + 1) & (LINE - 1)
        return y


def run(effect, xl, xr, j=0, bass=4, treble=4):
    if effect == 0:
        return np.asarray(xl, np.int64), np.asarray(xr, np.int64)
    e = Engine(effect, j, bass, treble)
    out = np.array([e.step(a, b) for a, b in zip(xl, xr)], np.int64)
    return out[:, 0], out[:, 1]


def write_vh(init_path, vh_path):
    """fx_init.vh: the ROM and coefficient table initialisers (included inside an initial block);
    fx.vh: the program start addresses."""
    words, start = rom()
    lines = [f"rom[{i}] = 24'h{w:06x};" for i, w in enumerate(words)]
    lines += [f"rom[{i}] = 24'h000000;" for i in range(len(words), 512)]
    lines += [f"ctab[{i}] = {v};" for i, v in enumerate(coef_table())]
    with open(init_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    v = ["// generated by sim/fx.py: do not edit", "function [8:0] fx_pstart(input [2:0] e, input j);",
         "  case ({e, j})"]
    for e in range(1, len(EFFECTS)):
        for j in (0, 1):
            v.append(f"    4'd{e * 2 + j}: fx_pstart = 9'd{start[e][j]};")
    v += ["    default: fx_pstart = 9'd0;", "  endcase", "endfunction"]
    with open(vh_path, "w") as f:
        f.write("\n".join(v) + "\n")
    print(f"fx: {len(words)} instructions in the ROM; starts {start[1:]}")
