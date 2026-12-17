# Effects

The FPGA can process the music before it is converted: four effects, chosen with the INPUT button or over the
serial port. The default is **bypass**: the samples go to the converter untouched, exactly as without the effects.

| # | Effect | What it does |
|---|---|---|
| 0 | Bypass | Nothing. |
| 1 | Tone | Bass shelf at 200 Hz and treble shelf at 3 kHz, each -12 to +12 dB in 3 dB steps. |
| 2 | Crossfeed | For headphones: each ear also hears the other channel, 0.3 ms later and low-passed at 700 Hz (-3.5 dB under the direct sound), like speakers in a room. |
| 3 | Reverb | A hall, RT60 1.33 s (Freeverb-style: 4 damped combs, feedback 0.92, and 2 allpasses), dry 0.45, wet 1.0. |
| 4 | Width | Widens the stereo image: side signal x 3 against the mid, the whole scaled by 1/3 (never more than 0 dB gain). |

**Choosing an effect.** Hold INPUT for 0.6 s: the next effect is selected and the rate LEDs blink its number in
binary for about 1.4 s (x1 = 1, x2 = 2, x4 = 4; 44k and 48k blink together while the number is shown). A short
press still selects the next input. The outputs are muted for a moment at every change.

**Serial commands** (115200 baud, 8N1, the PROG header's UART pins): a letter then a digit.

| Command | Sets |
|---|---|
| `e0` .. `e4` | effect |
| `b0` .. `b8` | bass, 4 = flat, each step 3 dB (b0 = -12 dB, b8 = +12 dB) |
| `t0` .. `t8` | treble, same scale |
| `i0` .. `i2` | input: USB, coax, optical |

**Headroom.** No effect has more than 0 dB of gain, so a full-scale recording never clips: a bass boost is made
by lowering everything above the shelf, the crossfeed mixes 0.78 + 0.22, the width control is scaled by 0.62 and
the reverb mixes 0.6 dry and 0.4 wet. The arithmetic saturates as a backstop (the reverb on a sustained tone at a
room resonance is the only case that can reach it).

**Limits.** The effects run at 44.1 to 96 kHz; at 176.4 kHz and above they are bypassed. The 44.1 kHz family uses
the 48 kHz coefficients, so its corner frequencies sit about 8 % lower.

**How it is built.** A small programmable engine in the FPGA (one multiplier, a 48-bit accumulator, the delay lines
in the FPGA's SPRAM) runs one short program per sample. The same programs run in a Python model (`sim/fx.py`); the
gateware simulation compares the two sample by sample, and the build renders the same excerpt dry and through each
effect (the fx folder of the build: WAV files, frequency responses and the reverb's impulse response).
