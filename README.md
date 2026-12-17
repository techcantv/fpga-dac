# FPGA DAC

An open-source stereo audio DAC with **no DAC chip**: an iCE40UP5K FPGA, 74LVC574 flip-flops and resistors do the
conversion. USB (XMOS XU316, USB Audio 2.0, 2 in / 2 out), S/PDIF coax and Toslink in; RCA, balanced XLR and a
headphone amp out; two microphone inputs. Designed by AI (Claude) in Product Studio for the TechCan YouTube channel:
https://youtu.be/3jggcpVDRlo. The idea came from a viewer, @gvi341984. Thank you!

**Status: not built or measured yet.** Every audio number here is a simulation (THD+N -122.3 dB, dynamic range
125.9 dB A-weighted). The XMOS USB Audio firmware is not built for this board yet. Build it at your own risk, and
please open an issue with what you find.

- `hardware/fpga_dac/`: the KiCad 10 project (schematic, 4-layer board) and `fab/` (Gerbers, JLCPCB BOM and
  placement, renders). `hardware/*.py` generate it with Product Studio's npi library.
- `gateware/`: the FPGA's Verilog (interpolator, delta-sigma modulator, S/PDIF, effects) with its test bench.
- `sim/`: the Python models the gateware is checked against, bit for bit, and the DAC's analog simulation.
- Datasheets of the parts are not included (they are their makers' copyright): see `docs/datasheets/README.md`.

License: Apache 2.0 (`LICENSE`).

## Idea

A high-end stereo audio DAC where the conversion is done by an FPGA and discrete logic, with no DAC chip. Inputs: USB-C audio (USB Audio Class 2, up to 384 kHz / 32-bit, through a USB-to-I2S bridge chip that JLCPCB stocks) and S/PDIF (coax RCA and Toslink optical, decoded in the FPGA or by a receiver chip). The FPGA (a Lattice iCE40UP5K or ECP5, whichever fits the gateware) runs an oversampling interpolation filter and a high-order (5th order or more) delta-sigma modulator, and drives the output bits through reclocking flip-flops (74LVC/NC7SZ class) on their own quiet, separately regulated rail, clocked straight from two low-phase-noise crystal oscillators (45.1584 MHz and 49.152 MHz families, the other one powered down). The flip-flop outputs feed a differential FIR / passive network and a low-noise op-amp output stage (OPA1612 class, low-noise LDOs such as LT3045/LT3094 or TPS7A47/TPS7A33 for the analog rails) giving 2 Vrms single-ended RCA and 4 Vrms balanced XLR or TRS outputs, with a mute relay or FET against power-up pops. Targets: THD+N below -110 dB and dynamic range above 120 dB (A-weighted), proven in simulation: a model of the modulator and output filter with an FFT showing SNR, THD and the noise shaping. Power from a 12 V DC barrel (or USB-C for the digital side), analog and digital grounds handled carefully, 4-layer board. Gateware in Verilog, simulated with iverilog and synthesized with yosys, shown in the studio as its own steps. Firmware/control: sample-rate LEDs, input select button, volume in the digital domain.

## What it is (rev A)

A stereo DAC with no DAC chip. An iCE40UP5K FPGA selects the input, applies digital volume, interpolates to
128 fs and runs a 5th-order 1-bit delta-sigma modulator per channel, as a differential pair of bit streams. Each stream goes
through a 16-stage shift register of 74LVC574 flip-flops (four chips per channel, the + and - copies of a tap on the
same die), clocked by MCLK/8 from a 74LVC163 on the clock rail, straight from the master oscillator. The first flop
reclocks the bit and the next fifteen delay it by one modulator period each. Their outputs are summed by weight
resistors (5.1k ... 560R ... 5.1k, a triangle 1..8..1): a 16-tap semi-digital FIR. The bits are return-to-zero coded,
so every 1 has exactly one rise and one fall. OPA1612 stages then turn the
pair into 2 Vrms single-ended through a difference amplifier and a 72 kHz Sallen-Key low-pass. A unity buffer and a
unity inverter make 4 Vrms balanced. Three G6K relays short every output to ground until the FPGA unmutes.

- **Inputs**: USB-C, through an XMOS XU316 USB Audio Class 2 bridge (U29, JLCPCB C6617472) on the board, right
  behind the USB-C. The bridge is asynchronous and clocked by this board's MCLK. S/PDIF coax uses a self-biased
  74LVC1GU04 slicer. Toslink uses a rear-edge receiver. Both are decoded in the FPGA.
- **Clocks**: 45.1584 MHz and 49.152 MHz oscillators, each on its own LP5907 that the FPGA switches; the idle
  one is unpowered. A 74LVC1G32 ORs them into MCLK.
- **Rails**: 12 V barrel, SS34 and TVS. Two isolated B1215S modules give ±15 V raw, and LT3045 / LT3094 give
  ±12 V for the op-amps. A K7805 module gives 5 V, then AMS1117 gives 3.3 V (logic) and LP5907 gives 1.2 V (FPGA core).
  An LT3045 gives +3V3_REF, which only feeds the flip-flops. An LP5907 gives +3V3_CLK (OR gate, divider).
- **Headphones and microphones** (sheet phones_mics; see the block below): a TPA6120A2 headphone amp on a 6.35 mm
  and a 3.5 mm headset jack, an INA217 preamp with 48 V phantom on an XLR / 6.35 mm combo, and a PCM1863 ADC.
  The XU316 runs USB Audio 2.0 with 2 channels out and 2 in.
- **Board**: 160 x 120 mm, 4 layers (solid GND plane on In1). The rear edge carries the DC jack, USB-C, the S/PDIF
  inputs, the RCA outputs and two Neutrik NC3MAH XLRs. The front edge carries the microphone combo jack and its
  three slide switches, the two headphone jacks and the three buttons. The analog supply sits on the right.

Decisions and assumptions (rev A):
- **FPGA**: iCE40UP5K-SG48I, not the ECP5. Its DSP MACs and 1 Mbit SPRAM fit the gateware, and it routes on 4 layers.
  JLCPCB has it at 0 stock, so it is a consigned / hand-soldered part (parts.toml). JLCPCB stocks the ECP5-25F, but
  only as a BGA-256 with no KiCad symbol.
- **USB bridge on the board**: the XMOS XU316-1024-QF60B, drawn from its datasheet (docs/datasheets/xu316-1024-qf60b.pdf;
  the block below).
- **RCA and Toslink**: KiCad has no RCA or Toslink footprints, so these are panel-mounted and wired to JST-XH
  headers rather than built on guessed footprints.
- **S/PDIF**: decoded in the FPGA into an SPRAM elastic buffer and played from the local oscillators. A long-term
  clock difference is absorbed by re-centring the buffer under mute.
- Thick-film 1 % resistors in the FIR and the filters for now (thin film is the obvious upgrade); filter caps are C0G.

## Gateware and simulation

- `sim/model.py` is the single source of the DSP numbers. It holds the NTF design (5th order, zeros at DC,
  Butterworth poles, max |NTF| = 1.5), the CIFB coefficients, the 131-tap halfband and the volume table. It writes
  them as `coefs.vh` for the Verilog, and `model.dsm()` is the bit-exact reference of the modulator.
- `gateware/dac.v` holds the datapath and the control logic.
  - **Datapath:** I2S receiver (BCLK domain), S/PDIF biphase-mark decoder (up to 96 kHz), input select, volume
    (0.5 dB steps), halfband 2x (serial MAC, block RAM), CIC3 x8..x64 to 128 fs, and two 5th-order CIFB
    modulators. Their outputs drive the DS_xP / DS_xN pins in phase with the 74LVC163 (DIV_CLR_N).
  - **Control** (oscillator select, buttons, mute relay, LEDs) runs from the iCE40's internal 12 MHz oscillator.
    MCLK stops while the oscillators switch, so it can't run the control logic.
  - 0 dBFS is modulation index 0.5, so -3 dBFS (0.35) is well inside the modulator's stable range.
- **gateware-sim** step (`gateware/sim.sh`): iverilog plays a 1 kHz I2S sine through the design. `sim/check_gateware.py`
  compares every modulator bit with `model.dsm()` and measures the bitstream's in-band SNR.
- **gateware-synth** step (`gateware/synth.sh`): `yosys synth_ice40 -dsp -dff`. It reports the hard blocks against
  the UP5K (DSP, BRAM, SPRAM) and a per-module LUT / carry / FF breakdown. A LUT count is not the size: carries and
  lone flip-flops need their own logic cells.
- **gateware-pnr** step (`gateware/pnr.sh`): the real fit, from `yowasp-nextpnr-ice40 --up5k --package sg48`.
  - **Pins:** the PCF is written by `gateware/pcf.py` from the schematic's netlist (every U8 pin and its net), so the
    pinout cannot drift from the board.
  - **Timing:** clk at the 49.152 MHz MCLK, I2S BCLK at 24.576 MHz.
  - **Outputs:** `yowasp-icepack` makes the bitstream `dac.bin`, and `routed.json` holds the placed and routed chip.
  - **Gates:** LCs <= 5280 and every clock at its frequency.
- **Effects** (`sim/fx.py`, module `fx` in `gateware/dac.v`, `docs/effects.md`): bypass, tone, crossfeed, reverb and
  stereo width. They run at the input rate before the interpolator, on a small microcoded engine (one MAC, delay lines
  in the SPRAMs).
  - Bypass is the original path, bit for bit.
  - Effects run up to 96 kHz; above that they are bypassed.
  - **Control:** a long press of INPUT (0.6 s) cycles the effect, and the rate LEDs blink its number. Over the UART
    (115200 8N1, FPGA pin 19), send e0..e4 for the effect, b0..b8 / t0..t8 for bass / treble (4 = flat, 3 dB steps)
    and i0..i2 for the input.
  - **gateware-sim** runs every effect against the model, bit for bit. The **fx-demo** step renders the demo WAVs and
    the response plots.
- **dac-sim** step (`sim/dac_sim.py`): the analog-side model. It takes the bit-exact modulator output through both
  74LVC574 legs, with 1.1 ps rms clock jitter, rise/fall asymmetry, the 1:3:3:1 FIR with 0.1 % resistors,
  LT3045 reference noise, and the OPA1612 / resistor noise of every stage. It reports THD+N, SNR, DR(A) and the
  noise floor at the balanced output, and plots the FFT (DAC sim tab). It is gated on AUD-1 / AUD-2.

Thermal: the K7805 is a switching module (about 0.4 W loss at 0.5 A out, not 3.5 W as an LDO), and the 1.2 V core LDO
carries about 20 mA (0.05 W). parts.toml gives both losses (`power_w`), and the power / thermal steps get the real
rail currents.

Floorplan (studio.toml pins), rear edge left to right: 12 V barrel, USB-C, S/PDIF coax and Toslink headers, RCA
header, XLR L, XLR R.
- **Output stage:** the mute relays sit right behind the jacks, then the four OPA1612s.
- **Reclock group:** under the op-amps, each channel's 74LVC574 sits beside its summing amp. The LT3045 reference,
  the 74LVC163 divider, the OR gate and both oscillators are clustered between the two flops.
- **Analog supply:** the LT3045 / LT3094 sit beside the op-amps, and the isolated modules are on the right edge (keepouts cover
  their real 19.5 mm bodies).
- **Digital side:** the FPGA, its flash and the XU316 USB bridge stay in the left half.

3D models: KiCad's library lacks the ASE oscillator, TS-1187A, HRO USB-C, Neutrik NC3MAH and MEE3S bodies.
gen_pcb.py substitutes same-size library bodies for the first three (3225 crystal, TL3342, GCT USB4105). For the XLR
and the B1215S, hardware/gen_models.py writes dimensioned STEP box models into hardware/lib/fpga_dac.3dshapes.

USB bridge (sheet usb_bridge, `hardware/gen_xu316.py` for the symbol and land pattern), from the XMOS datasheet:
- **Chip:** XU316-1024-QF60B (U29) behind the USB-C, turned 180° so USB_DM 28 / DP 29 face J3. D+/D- run J3 -> U10
  (USBLC6) -> U29 on F.Cu over the In1 plane, net class USB (0.25 mm, 0.15 mm apart: 90-99 ohm on this stackup;
  the router has no pair mode, so the SI step reports what it drew).
- **Land pattern:** QFN-60 7x7 mm, 0.4 mm. The four VDD paddles (61-64) are each bridged under the mask to the two
  VDD pins beside them (4/12, 19/27, 34/42, 49/57); the GND paddle (65) has 12 vias to In1 and one paste window.
- **Supplies:** VDD 0.9 V from a TLV62569 buck on +5 V (2 A; the datasheet asks for 1 A), PLL_AVDD through a
  600 ohm ferrite + 1 uF, VDDIOB18 / USB_VDD18 1.8 V from an LP5907 on +3V3, USB_VDD33 and VDDIOL/R/T on +3V3.
  100 nF per supply pin, 8 x 100 nF on VDD, 10 uF bulk on each rail.
- **Reset:** RST_N 100k / 100 nF from 1.8 V (10 ms): the 3.3 V IO is valid before reset ends (datasheet G.3).
- **Clock:** 24 MHz crystal, 12 pF, ESR 50 ohm, with Rf 1M, Rd 680R, 22 pF + 22 pF (figure 11).
- **Boot:** QSPI flash (W25Q32JV, quad enable set at the factory) on X0D01 / X0D04-07 / X0D10. X0D04-06 have no
  external pulls, so the internal pull-downs select QSPI boot.
- **USB:** a self-powered device, so VBUS is sensed on X0D00 through 220k / 330k with a 47k bleeder and 4.7 uF.
- **To the FPGA (tile 1, 3.3 V):** MCLK in on X1D00 (BR_MCLK_O), BCLK X1D01, LRCK X1D10, DATA X1D11, FS44 X1D13,
  MUTE X1D22. FS44 and MUTE have 100k pull-downs, so the output stays muted while the XU316 boots.
- **JTAG:** the JTAG-only xSYS2 header (J4, 2x5 1.27 mm): VREF is 1.8 V, because the JTAG pins are in the 1.8 V
  domain, so it needs a 1.8 V XTAG4. Firmware: XMOS lib_xua, written to the flash with xflash.

Headphones, microphones and recording (sheet phones_mics; datasheets in docs/datasheets, land patterns and the
TPA6120A2 / INA217 / 6.35 mm jack symbols written by `hardware/gen_audio_io.py`):
- **Headphone amp:** TPA6120A2 on +-12VA, fed from SE_L / SE_R (after the Sallen-Key, before the 47R build-outs).
  - **Gain:** non-inverting 1.30 (Rs 47R, Rf 1k, Ri 3.3k, as TI's figure 14), so 2.86 Vrms at 0 dBFS.
  - **Output resistor:** 22R, giving 2.66 Vrms into 300 ohm and 1.69 Vrms (89 mW) into 32 ohm. It also keeps the
    +-15 V isolated modules within their 2 W.
  - **Mute:** a fourth G6K relay on the line outputs' RLY_DRV shorts both jacks to ground until unmuted.
  - **Volume:** the existing digital volume.
- **Jacks (front edge):**
  - 6.35 mm Neutrik NMJ6HCD2.
  - 3.5 mm 4-pole Same Sky SJ-43514, wired CTIA (tip L, ring 1 R, ring 2 ground, sleeve mic).
  - **One jack for headsets and headphones:** the 3.5 mm jack is both the headphone jack and the headset jack. A
    3-pole headphone plug simply grounds the mic contact, so it works too, and there is no separate mic jack to
    confuse.
  - **Land patterns:** all three drawn from the makers' PCB layout drawings.
- **Studio microphone:** Neutrik NCJ6FI-H combo into an INA217 on +-12VA, following TI's figure 16.
  - **Phantom feed:** 6.81k 0.1 % resistors, 47 uF 63 V coupling capacitors, 1N4148 clamps to the rails and 2.2k
    bias resistors.
  - **Gain:** 20 dB from RG = 1.1k. Two front slide switches add 110R (40 dB) or 10R (60 dB) in parallel.
  - **To the ADC:** a 4.7k / 2.2k divider (x 0.32) keeps the +-10 V preamp swing inside the ADC's input range.
- **Phantom power:**
  - **Supply:** an LM3478 boost from VIN, 49.0 V at 400 kHz, filtered by 100R + 47 uF at the feeds.
  - **Switch:** the front PHANTOM switch turns on a P-FET in the boost's 12 V input. Off (the default, with a
    pull-down), the boost has no input and a 47k discharges P48. A boost converter can't be stopped from its
    FA/SD pin: it would still pass VIN.
  - **Indicator:** a red LED shows when phantom power is on.
  - **Warning:** the 6.35 mm part of the combo also gets phantom power. Switch it off before plugging in a line or
    instrument.
- **ADC:** PCM1863.
  - **Control:** over I2C from the XU316 (X0D35 SCL, X0D36 SDA).
  - **Clocks:** an I2S slave to the XU316's BCLK / LRCK. SCKI is the FPGA's MCLK/2 on its own 33R.
  - **Data:** DOUT goes to the XU316 on X1D34.
  - **Inputs:** the headset mic on VINL1 / VINR2 and the preamp on VINR1 / VINL2, each through 10 uF, 100R and
    10 nF. The mux puts one source on both channels, or one on each.
  - **Supplies:** AVDD has its own LP5907 (+3V3_ADC). The headset's plug-in power is the ADC's MICBIAS (2.6 V)
    through 2.2k.
- **Layout:** the preamp and ADC sit at the front-left, behind the combo jack, away from the flip-flops, the FPGA
  and the 0.9 V buck. The boost sits in the front-right corner. The 48 V nets have their own class with 0.6 mm
  clearance (IPC-2221B B2).
- **Firmware:** the XU316 needs a 2-in / 2-out lib_xua build that also writes the PCM1863's registers (I2S slave,
  input select, PGA).

Still on headers (rev A), and why:
- **Toslink:** on the board's rear edge now (J6), on KiCad's Toshiba TORX17x land pattern. It's a hand-soldered part:
  JLCPCB / LCSC stock no Toslink receiver at all (TORX173, TORX1353, Cliff FCR6842xx, PLR135, DLR1150: 0).
- **RCA jacks:** PCB-mount Same Sky RCJ-04x on the rear edge.
  - **Outputs:** L (J7) and R (J10) are white RCJ-043. The red RCJ-042 is out of stock, so the silkscreen marks L / R.
  - **S/PDIF coax:** J5 is a black RCJ-041 (the orange RCJ-047 is out of stock).
  - **Land pattern and 3D model:** both from the drawing in docs/datasheets/rcj-04.pdf. The footprint is
    hardware/lib/fpga_dac.pretty/RCA_SameSky_RCJ-04x_Horizontal and the model comes from gen_models.py.
  - **Why not the RCJ-2123 stacked pair (docs/datasheets/rcj-21.pdf):** its layout drawing doesn't tie the barrel,
    centre and tab rows together unambiguously, so the singles were used.

Layout for audio: In2.Cu carries no tracks and fills as a second GND plane, so B.Cu signals have a continuous return.
The audio nets (bit streams, FIR taps, summing nodes, analog outputs) are routed on F.Cu only, over the In1 plane,
with no vias. The router has no differential-pair mode: pair symmetry comes from same layer, same reference and
short local runs.

New product, started 2026-12-14 with Product Studio's product template. Everything here is generated from code:

| What | Where | Built by |
|---|---|---|
| Requirements | `requirements.toml` | you (numbered, traced by the test and doc steps) |
| Part decisions | `parts.toml` | you + `python3 -m npi.parts` lookups |
| Schematic | `hardware/gen_sch.py` | `npi.sch` (verified by `npi.sch.check`) |
| Board | `hardware/gen_pcb.py` | `npi.pcb.build` + pcbroute |
| Fab package | `hardware/fpga_dac/fab/` | `npi.fab` (JLCPCB Gerbers, BOM, CPL) |
| Pin map | `fw/pinmap.h`, `fw/pinmap.json` | `npi.fw.pinmap` (regenerated with the schematic) |
| Enclosure | `mech/` | `npi.mech` (when the mech step is enabled) |
| Documents | `docs/` (your prose) + the build's `docs/` (generated) | `npi.docs` (the `docs` step: datasheet, manual, assembly and ordering guides) |
| Release | `release/rev-X/` + zip | `npi.release` (the `release` step; `python3 -m npi.release bump/tag`) |
| Enclosure order | `release/order3d-rev-X/` | `npi.order.jlc3dp` (the `order3d` step: STL kit for JLC3DP; the Order enclosure tab opens the quote page) |

## Build

```bash
python3 ~/.local/share/product-studio/product_studio.py studio.toml --run all
```

Or open the dashboard from the hub (http://localhost:8766). The generated files live in `hardware/fpga_dac/`
(KiCad opens `fpga_dac.kicad_pro` there); independent builds go to `builds/<name>/`. Both are gitignored: the
sources are the code, and `release/rev-X/` is the frozen record of what was ordered.

While `[product] phase = "concept"` only the order-critical steps gate (schematic, PCB, DRC, DFM, DFA, cost, fab,
release; `[profile] gating` in studio.toml); the others run and report, and their tabs sit under **More**. From
`phase = "proto"` on every step gates and the release refuses uncommitted changes.

## Stackup

Four copper layers, JLCPCB's default 1.6 mm build `JLC04161H-7628` (`profiles/jlcpcb-4l.toml`): parts and signals
on F.Cu, a solid GND plane on In1.Cu (the router never touches it), power and signals on In2.Cu, signals on B.Cu,
GND fills on every free area. To make it a two-layer board: `LAYERS = 2` in `hardware/gen_pcb.py`, and
`fab = "jlcpcb-2l"` under `[product]` and `profile = "jlcpcb-2l"` on the `dfm` step in `studio.toml` (the DFM and
docs steps follow the board's layer count on their own, so a forgotten profile still checks the right rules).
