# FPGA DAC datasheet

Board rev A · product version 1 · phase concept · generated 2026-12-17 by npi.docs from `fpga_dac`

## 1. Overview

*To write: `docs/intro.md` is missing. Put there what the product is, who it is for, what it connects to and what it must not be used for; two or three paragraphs, the first one quotable on its own. The generator pastes the file here on the next run; the file is prose only (tables and figures come from the pipeline).*


- Board: 160 x 120 mm, 4 copper layers, 1.6 mm thick, 444 footprints, 335 nets
- Power: VIN_RAW, +3V3_OPT, +1V8, +0V9, +15V_RAW, +1V2, +3V3, +3V3_CLK, +3V3_O44, +3V3_O48, +3V3_REF, +5V, VBUS, VCCPLL, VIN (ground: GND)
- Connectors: J1 (12V DC), J2 (PROG), J3 (USB-C), J4 (XSYS2), J5 (RCJ-041), J6 (TORX1353), J7 (RCJ-043), J8 (NC3MAH-0), J9 (NC3MAH-0), J10 (RCJ-043), J11 (NMJ6HCD2), J12 (SJ-43514), J13 (NCJ6FI-H)

![Block diagram: one box per schematic sheet, edges labelled with the nets they share, rails on the bus](figures/block_diagram.svg)

## 2. Specifications

| Id | Requirement | Verified by | Status | Measured |
|---|---|---|---|---|
| AUD-1 | THD+N below -110 dB (1 kHz, 0 dBFS-1 dB, 20 Hz-20 kHz bandwidth) at the balanced output | analysis | open | - |
| AUD-2 | Dynamic range above 120 dB A-weighted (-60 dBFS method) at the balanced output | analysis | open | - |
| AUD-3 | Single-ended RCA output 2.0 Vrms +-0.2 dB at 0 dBFS into 10 kohm | test | open | - |
| AUD-4 | Balanced XLR output 4.0 Vrms +-0.2 dB at 0 dBFS into 600 ohm | test | open | - |
| AUD-5 | Frequency response 20 Hz-20 kHz within +-0.1 dB at 44.1 kHz and above | analysis | open | - |
| AUD-6 | No pop above 1 mV at the outputs on power-up, power-down, input or sample-rate change (relay mute) | test | open | - |
| DSP-1 | No DAC chip: conversion by the FPGA's 5th-order (or higher) 1-bit delta-sigma modulator at 128 fs and a 4-tap semi-digital FIR in discrete flip-flops | inspection | open | - |
| DSP-2 | Oversampling interpolation filter: halfband 2x with passband ripple +-0.01 dB to 0.4535 fs and stopband above 90 dB from 0.5465 fs, then CIC3 to 128 fs | analysis | open | - |
| DSP-3 | Output bits reclocked by flip-flops clocked from the master oscillator (MCLK/8), on their own regulated rail (+3V3_REF) | inspection | open | - |
| DSP-4 | Two master oscillators, 45.1584 MHz and 49.152 MHz; the unused one is unpowered | test | open | - |
| DSP-5 | Gateware in Verilog: simulated with iverilog (bit-exact against the model) and synthesized with yosys for the iCE40UP5K | analysis | open | - |
| DSP-6 | Digital volume control in 0.5 dB steps, 0 to -80 dB and mute, with at least 32-bit internal precision | demo | open | - |
| IO-1 | USB-C, USB Audio Class 2 (USB 2.0 high speed, 90 ohm D+/D- pair), 2 channels out (44.1 to 384 kHz, up to 32-bit, to the DAC) and 2 channels in (44.1 to 96 kHz, 24-bit, from the PCM1863), through an XMOS XU316 on the board (QSPI boot flash, xSYS2 JTAG header), asynchronous, clocked by the DAC's MCLK | test | open | - |
| IO-2 | S/PDIF coax input (75 ohm, 0.5 Vpp) and Toslink optical input, 32 to 192 kHz, decoded in the FPGA | test | open | - |
| IO-3 | Input select button; LEDs show the active input (USB, coax, optical) | demo | open | - |
| IO-4 | Sample-rate LEDs: 44.1 kHz or 48 kHz family and the multiple (x1, x2, x4, x8) | demo | open | - |
| IO-5 | Volume up / down buttons | demo | open | - |
| HP-1 | Headphone output on the front: 6.35 mm stereo jack and 3.5 mm 4-pole headset jack (CTIA), from the single-ended output through a TPA6120A2 on +-12 V; level set by the digital volume | inspection | open | - |
| HP-2 | Headphone level at 0 dBFS: at least 2.5 Vrms into 300 ohm and 1.6 Vrms (80 mW) into 32 ohm; output impedance 22 ohm | test | open | - |
| HP-3 | Headphone THD+N below -90 dB at 1 kHz, 100 mW into 32 ohm, and below -100 dB at 2 Vrms into 300 ohm (20 Hz-20 kHz) | test | open | - |
| HP-4 | Headphone output noise below 5 uVrms A-weighted with digital silence; no pop above 3 mV at power-up, power-down, input or sample-rate change (relay mute with the line outputs) | test | open | - |
| MIC-1 | Studio microphone input on the front: XLR / 6.35 mm combo (balanced), INA217 preamp with switchable gain 20 / 40 / 60 dB, then the ADC's PGA -12 to +32 dB | test | open | - |
| MIC-2 | Microphone EIN better than -125 dBu (150 ohm source, 60 dB gain, 20 Hz-20 kHz unweighted) | analysis | open | - |
| MIC-3 | Switchable 48 V phantom power, 48 V +-4 V through 6.81 kohm 0.1 % feeds (IEC 61938 P48), up to 10 mA per microphone, off by default, indicated by an LED | test | open | - |
| MIC-4 | Headset microphone on the 3.5 mm jack's sleeve (CTIA) with plug-in power: about 2.6 V through 2.2 kohm | test | open | - |
| MIC-5 | Recording ADC PCM1863, 24-bit, 44.1 to 96 kHz, its input mux picking the headset microphone or the XLR preamp on each channel; recorded over USB (IO-1) | test | open | - |
| PWR-1 | Runs from 12 V DC (10.8 to 13.2 V) through a 5.5 x 2.1 mm barrel jack, reverse-polarity protected | test | open | - |
| PWR-2 | Input current below 900 mA at 12 V with the line outputs and the headphones (32 ohm) at full scale and phantom power on | test | open | - |
| PWR-3 | Analog rails +-12 V within 2 %, from isolated modules and LT3045 / LT3094 ultra-low-noise regulators | test | open | - |
| PWR-4 | Flip-flop reference rail +3V3_REF within 1 %, noise below 2 uVrms (10 Hz-100 kHz) | test | open | - |
| PWR-5 | Digital rails: +5 V, +3.3 V within 3 %, FPGA core +1.2 V within 5 % | test | open | - |
| MECH-1 | 160 x 120 mm four-layer board (JLC04161H-7628), four M3 holes; inputs and line outputs on the rear edge; buttons, headphone jacks, microphone combo jack and its switches on the front edge | inspection | open | - |
| COST-1 | Board unit cost below 120 USD at 10 units (PCB + assembly + parts, FPGA and XLR jacks included) | analysis | open | - |


0 met, 33 open, 0 failed, 0 waived. The `measured` column is filled in from bring-up results (`requirements.toml`).

## 3. Power

![Power tree: sources, regulators, rails and their loads](figures/power_tree.svg)

- VIN_RAW enters at J1 (12V DC).
- +3V3_OPT enters at J6 (TORX1353).
- +1V8 enters at J4 (XSYS2).
- PS1 (B1215S-2WR3) makes +15V_RAW from VIN.
- PS2 (B1215S-2WR3) makes ? from VIN.
- U3 (K7805-1000R3) makes +5V from VIN.
- U4 (AMS1117-3.3) makes +3V3 from +5V.
- U31 (TLV62569) makes ? from +5V.
- U37 (LM3478) makes ? from ?.
- +1V8 feeds TP12, U29, U32.
- +0V9 feeds FB1, TP11, U29.
- +15V_RAW feeds U1.
- +1V2 feeds TP7, U5, U8.
- +3V3 feeds TP6, U5, D10 (through R37), D11 (through R38), D12 (through R39), J2, SW1 (through R28), SW2 (through R29), SW3 (through R30), U8, U11, U12, U29, U32, SW6, U35.
- +3V3_CLK feeds U7, U15, U16.
- +3V3_O44 feeds U13, X1.
- +3V3_O48 feeds U14, X2.
- +3V3_REF feeds TP8, U6, U17, U18, U19, U20, U21, U22, U23, U24.
- +5V feeds D3 (through R7), TP5, U6, U7, U13, U14, U36.
- VBUS feeds U10.
- VCCPLL feeds U8.
- VIN feeds TP1, Q3.

## 4. Connectors and pinouts

### J1: 12V DC

Connector_BarrelJack:BarrelJack_Horizontal, top side at (14, 15) mm, rotation -90°. Nets: GND, VIN_RAW.

| Pin | Name | Net |
|---|---|---|
| 1 | - | VIN_RAW |
| 2 | - | GND |
| 3 | - | - |


![J1 pinout, board top view](figures/pinout_J1.svg)

### J2: PROG

Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical, top side at (5, 62) mm, rotation 0°. Nets: +3V3, CDONE, CRESET_N, FLASH_MISO, FLASH_MOSI, FLASH_SCK, FLASH_SS, GND, UART_RX, UART_TX.

| Pin | Name | Net |
|---|---|---|
| 1 | Pin_1 | +3V3 |
| 2 | Pin_2 | GND |
| 3 | Pin_3 | FLASH_SCK |
| 4 | Pin_4 | FLASH_MOSI |
| 5 | Pin_5 | FLASH_MISO |
| 6 | Pin_6 | FLASH_SS |
| 7 | Pin_7 | CRESET_N |
| 8 | Pin_8 | CDONE |
| 9 | Pin_9 | UART_TX |
| 10 | Pin_10 | UART_RX |


![J2 pinout, board top view](figures/pinout_J2.svg)

### J3: USB-C

Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12, top side at (26, 4) mm, rotation 180°. Nets: GND, USB_CC1, USB_CC2, USB_DN, USB_DP, VBUS, unconnected-(J3-SBU1-PadA8), unconnected-(J3-SBU2-PadB8).

| Pin | Name | Net |
|---|---|---|
| A1 | GND | GND |
| A4 | VBUS | VBUS |
| A5 | CC1 | USB_CC1 |
| A6 | D+ | USB_DP |
| A7 | D- | USB_DN |
| A8 | SBU1 | unconnected-(J3-SBU1-PadA8) |
| A9 | VBUS | VBUS |
| A12 | GND | GND |
| B1 | GND | GND |
| B4 | VBUS | VBUS |
| B5 | CC2 | USB_CC2 |
| B6 | D+ | USB_DP |
| B7 | D- | USB_DN |
| B8 | SBU2 | unconnected-(J3-SBU2-PadB8) |
| B9 | VBUS | VBUS |
| B12 | GND | GND |
| SH | SHIELD | GND |


![J3 pinout, board top view](figures/pinout_J3.svg)

### J4: XSYS2

Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD, top side at (42.25, 18) mm, rotation -90°. Nets: +1V8, GND, XU_RST_N, XU_TCK, XU_TDI, XU_TDO, XU_TMS.

| Pin | Name | Net |
|---|---|---|
| 1 | Pin_1 | +1V8 |
| 2 | Pin_2 | XU_TMS |
| 3 | Pin_3 | GND |
| 4 | Pin_4 | XU_TCK |
| 5 | Pin_5 | GND |
| 6 | Pin_6 | XU_TDO |
| 7 | Pin_7 | GND |
| 8 | Pin_8 | XU_TDI |
| 9 | Pin_9 | GND |
| 10 | Pin_10 | XU_RST_N |


![J4 pinout, board top view](figures/pinout_J4.svg)

### J5: RCJ-041

fpga_dac:RCA_SameSky_RCJ-04x_Horizontal, top side at (39, 0.5) mm, rotation 0°. Nets: GND, SPDIF_COAX_IN.

| Pin | Name | Net |
|---|---|---|
| 1 | SHIELD | GND |
| 2 | SIG | SPDIF_COAX_IN |


![J5 pinout, board top view](figures/pinout_J5.svg)

### J6: TORX1353

OptoDevice:Toshiba_TORX170_TORX173_TORX193_TORX194, top side at (50, 10.4) mm, rotation 0°. Nets: +3V3_OPT, GND, SPDIF_OPT_IN, unconnected-(J6-NC-Pad4).

| Pin | Name | Net |
|---|---|---|
| 1 | VOUT | SPDIF_OPT_IN |
| 2 | GND | GND |
| 3 | VCC | +3V3_OPT |
| 4 | NC | unconnected-(J6-NC-Pad4) |
| 5 | MP | GND |
| 6 | MP | GND |


![J6 pinout, board top view](figures/pinout_J6.svg)

### J7: RCJ-043

fpga_dac:RCA_SameSky_RCJ-04x_Horizontal, top side at (68, 0.5) mm, rotation 0°. Nets: GND, RCA_L.

| Pin | Name | Net |
|---|---|---|
| 1 | SHIELD | GND |
| 2 | SIG | RCA_L |


![J7 pinout, board top view](figures/pinout_J7.svg)

### J8: NC3MAH-0

Connector_Audio:Jack_XLR_Neutrik_NC3MAH-0_Horizontal, top side at (106, 20.6) mm, rotation 180°. Nets: GND, XLR_L_COLD, XLR_L_HOT.

| Pin | Name | Net |
|---|---|---|
| 1 | - | GND |
| 2 | - | XLR_L_HOT |
| 3 | - | XLR_L_COLD |
| G | - | GND |


![J8 pinout, board top view](figures/pinout_J8.svg)

### J9: NC3MAH-0

Connector_Audio:Jack_XLR_Neutrik_NC3MAH-0_Horizontal, top side at (136, 20.6) mm, rotation 180°. Nets: GND, XLR_R_COLD, XLR_R_HOT.

| Pin | Name | Net |
|---|---|---|
| 1 | - | GND |
| 2 | - | XLR_R_HOT |
| 3 | - | XLR_R_COLD |
| G | - | GND |


![J9 pinout, board top view](figures/pinout_J9.svg)

### J10: RCJ-043

fpga_dac:RCA_SameSky_RCJ-04x_Horizontal, top side at (80, 0.5) mm, rotation 0°. Nets: GND, RCA_R.

| Pin | Name | Net |
|---|---|---|
| 1 | SHIELD | GND |
| 2 | SIG | RCA_R |


![J10 pinout, board top view](figures/pinout_J10.svg)

### J11: NMJ6HCD2

fpga_dac:Jack_6.35mm_Neutrik_NMJ6HCD2_FrontEdge, top side at (90, 120) mm, rotation 0°. Nets: GND, HP_L, HP_R, unconnected-(J11-PadRN), unconnected-(J11-PadSN), unconnected-(J11-PadTN).

| Pin | Name | Net |
|---|---|---|
| R | R | HP_R |
| RN | RN | unconnected-(J11-PadRN) |
| S | S | GND |
| SN | SN | unconnected-(J11-PadSN) |
| T | T | HP_L |
| TN | TN | unconnected-(J11-PadTN) |


![J11 pinout, board top view](figures/pinout_J11.svg)

### J12: SJ-43514

fpga_dac:Jack_3.5mm_SameSky_SJ-43514_Horizontal, top side at (74, 117.1) mm, rotation 0°. Nets: GND, HP_L, HP_R, HS_MIC.

| Pin | Name | Net |
|---|---|---|
| R1 | - | HP_R |
| R2 | - | GND |
| S | - | HS_MIC |
| T | - | HP_L |


![J12 pinout, board top view](figures/pinout_J12.svg)

### J13: NCJ6FI-H

fpga_dac:Jack_XLR-6.35mm_Neutrik_NCJ6FI-H_FrontEdge, top side at (22.5, 120) mm, rotation 0°. Nets: GND, XLR_IN_C, XLR_IN_H.

| Pin | Name | Net |
|---|---|---|
| 1 | - | GND |
| 2 | - | XLR_IN_H |
| 3 | - | XLR_IN_C |
| G | - | GND |
| R | - | XLR_IN_C |
| S | - | GND |
| T | - | XLR_IN_H |


![J13 pinout, board top view](figures/pinout_J13.svg)


## 5. Mechanical

| | |
|---|---|
| Board size | 160 x 120 mm |
| Thickness | 1.6 mm |
| Tallest part, top | 30 mm |
| Tallest part, bottom | 0 mm |
| Dissipation (sum of the parts' rated losses) | 4.4 W |
| Assembly sides | top |

Mounting holes (board origin, KiCad frame: y down):

| Ref | X (mm) | Y (mm) | Drill (mm) | Plated | Thread |
|---|---|---|---|---|---|
| H1 | 3.5 | 3.5 | 3.2 | no | M3 |
| H3 | 3.5 | 116.5 | 3.2 | no | M3 |
| H2 | 156.5 | 3.5 | 3.2 | no | M3 |
| H4 | 156.5 | 116.5 | 3.2 | no | M3 |


## 6. Bill of materials

104 lines, 425 parts placed, 12 lines hand-soldered. Decisions (DNP, hand-solder, notes) come from `parts.toml`.

| Refs | Qty | Value | MPN | LCSC | Footprint | Notes |
|---|---|---|---|---|---|---|
| C1, C7, C8 | 3 | 100uF | - | C4747964 | CP_Elec_6.3x5.4 | 5.4 mm tall |
| C2, C16, C18, C108 | 4 | 22uF | - | C12891 | C_1206_3216Metric | - |
| C3, C4, C5, C6, C10, C11, C13, C14, C15, C17, C20, C22, C23, C24, C26, C29, C36, C42, C55, C60, C70, C71, C81, C82, C91, C96, C101, C107, C114, C115, C121, C123, C125, C127, C129, C131, C133, C137 | 38 | 10uF | - | C15850 | C_0805_2012Metric | - |
| C9, C12, C21, C38 | 4 | 4.7uF | - | C1779 | C_0805_2012Metric | - |
| C19, C25, C30, C43, C44, C46, C47, C92, C109, C126, C136, C138 | 12 | 1uF | - | C15849 | C_0603_1608Metric | - |
| C27, C28, C31, C32, C33, C34, C35, C37, C39, C40, C41, C45, C48, C49, C50, C51, C52, C53, C54, C56, C57, C58, C59, C66, C67, C68, C69, C77, C78, C79, C80, C83, C84, C85, C86, C87, C88, C89, C90, C93, C94, C95, C97, C98, C99, C100, C102, C105, C106, C110, C111, C112, C113, C118, C119, C120, C122, C124, C135 | 59 | 100nF | - | C14663 | C_0603_1608Metric | - |
| C61, C62, C72, C73, C128, C130, C132, C134 | 8 | 10nF C0G | - | C527201 | C_0805_2012Metric | - |
| C63, C74 | 2 | 6.8nF C0G | - | C326913 | C_0805_2012Metric | - |
| C64, C75 | 2 | 3.3nF C0G | - | C113816 | C_0805_2012Metric | Audio-path filter capacitor: must stay C0G/NP0. |
| C65, C76, C142 | 3 | 100pF | - | C14858 | C_0603_1608Metric | - |
| C103, C104 | 2 | 22pF | - | C1653 | C_0603_1608Metric | - |
| C116, C117, C144 | 3 | 47uF 63V | RV63V47M6X8 | C48971005 | CP_Elec_6.3x7.7 | Microphone input coupling (+ toward the jack, as the INA217 datasheet's figure 16: the jack side never goes below the preamp side) and the phantom filter.; 7.7 mm tall |
| C139 | 1 | 1nF | - | C1588 | C_0603_1608Metric | - |
| C140, C141 | 2 | 2.2uF 100V | FS32X225K101EGG | C153036 | C_1210_3225Metric | - |
| C143 | 1 | 22nF | - | C21122 | C_0603_1608Metric | - |
| D1 | 1 | SS34 | SS34 | C8678 | D_SMA | - |
| D2 | 1 | SMAJ15CA | SMAJ15CA | C110044 | D_SMA | - |
| D3, D10, D11, D12, D19 | 5 | red | - | C2286 | LED_0603_1608Metric | - |
| D4, D5, D6, D7, D8, D9 | 6 | white | - | C2290 | LED_0603_1608Metric | - |
| D13, D14, D15, D16, D17 | 5 | 1N4148W | 1N4148W | C81598 | D_SOD-123 | - |
| D18 | 1 | SS110 | SS110 | C2482 | D_SMA | - |
| FB1 | 1 | GZ1608D601 | GZ1608D601TF | C1002 | L_0603_1608Metric | XU316 PLL_AVDD filter: 600 ohm at 100 MHz, as the datasheet's section 13 (BKH1005LM601 class) + 1 uF. |
| J1 | 1 | 12V DC | DC-005 | C16214 | BarrelJack_Horizontal | hand-solder: through-hole barrel jack; 11.0 mm tall |
| J2 | 1 | PROG | - | C42431818 | PinHeader_2x05_P2.54mm_Vertical | hand-solder: through-hole 2x5 header: iceprog / FTDI SPI programming and UART; 8.5 mm tall |
| J3 | 1 | USB-C | TYPE-C-31-M-12 | C165948 | USB_C_Receptacle_HRO_TYPE-C-31-M-12 | through-hole |
| J4 | 1 | XSYS2 | HX PZ1.27-2x5P TP | C41376037 | PinHeader_2x05_P1.27mm_Vertical_SMD | XMOS JTAG-only xSYS2 header (XU316 datasheet F.3), 2x5 1.27 mm SMD: 1 VREF = +1V8, 2 TMS, 4 TCK, 6 TDO, 8 TDI, 10 RST_N, odd pins GND. The XU316's JTAG is in its 1.8 V domain: use a 1.8 V XTAG4 only.; 4.0 mm tall |
| J5 | 1 | RCJ-041 | RCJ-041 | C4992759 | RCA_SameSky_RCJ-04x_Horizontal | through-hole; S/PDIF coax input (J5), black: the orange RCJ-047 (C4992210) has 0 stock. Same footprint as the outputs.; 13.0 mm tall |
| J6 | 1 | TORX1353 | TORX1353(F) | - | Toshiba_TORX170_TORX173_TORX193_TORX194 | hand-solder: Toslink receiver, through-hole on the rear edge: JLCPCB / LCSC stock none (TORX1353 C17452741, TORX173, Cliff FCR684205R/206R/208R, PLR135, DLR1150 all 0); buy from Digi-Key / Mouser; Land pattern: KiCad OptoDevice:Toshiba_TORX170_TORX173_TORX193_TORX194. Wired 1 VOUT, 2 GND, 3 VCC (3.3 V through 10R + 10uF), 4 NC, 5/6 support pins to GND: check the chosen receiver's pin 4 and supply range against its datasheet before ordering. 3D: hardware/gen_models.py box.; 9.6 mm tall |
| J7, J10 | 2 | RCJ-043 | RCJ-043 | C4992825 | RCA_SameSky_RCJ-04x_Horizontal | through-hole; RCA out L (J7) and R (J10), white. The red RCJ-042 (C22359751 / C4991949) is the intended right-channel part but has 0 stock: same footprint, swap when it is back. Land pattern and 3D model from docs/datasheets/rcj-04.pdf: hardware/lib/fpga_dac.pretty/RCA_SameSky_RCJ-04x_Horizontal, gen_models.py.; 13.0 mm tall |
| J8, J9 | 2 | NC3MAH-0 | NC3MAH-0 | - | Jack_XLR_Neutrik_NC3MAH-0_Horizontal | hand-solder: through-hole XLR, not stocked by JLCPCB: buy from Neutrik distributors; 21.0 mm tall |
| J11 | 1 | NMJ6HCD2 | NMJ6HCD2 | C368502 | Jack_6.35mm_Neutrik_NMJ6HCD2_FrontEdge | through-hole; 6.35 mm stereo headphone jack, front edge (J11). Land pattern from docs/datasheets/nmj6hcd2.pdf; normalling contacts unused.; 15.7 mm tall |
| J12 | 1 | SJ-43514 | SJ-43514 | C20182909 | Jack_3.5mm_SameSky_SJ-43514_Horizontal | through-hole; 3.5 mm 4-pole headset jack, CTIA (tip L, ring 1 R, ring 2 ground, sleeve mic), front edge (J12). Land pattern from docs/datasheets/sj-43514.pdf. A 3-pole headphone plug grounds the mic contact: plain headphones work.; 5.0 mm tall |
| J13 | 1 | NCJ6FI-H | NCJ6FI-H | C368484 | Jack_XLR-6.35mm_Neutrik_NCJ6FI-H_FrontEdge | through-hole; XLR / 6.35 mm combo for the studio microphone, front edge (J13). Land pattern drawn from docs/datasheets/ncj6fi-h.pdf (gen_audio_io.py), cross-checked against KiCad's NCJ6FI-H footprint. Phantom power also reaches the 6.35 mm T / R contacts: switch it off before plugging a line or instrument cable.; 30.0 mm tall |
| K1, K2, K3, K4 | 4 | G6K-2F-Y 12V | G6K-2F-Y-TR DC12 | C397192 | Relay_DPDT_Omron_G6K-2F-Y | Mute relays: NC contact shorts the jack to ground, NO contact connects the output stage.; 5.2 mm tall |
| L1 | 1 | 2.2uH | SMNR4020-2.2UH | C135262 | L_Changjiang_FNR4020S | 0.9 V buck inductor, 3.4 A saturation, 4x4 mm (KiCad land pattern: Changjiang FNR4020S, same size).; 2.0 mm tall |
| L2 | 1 | 100uH | CKCS4018-100uH/M | C5291806 | L_Cenker_CKCS4018 | Phantom boost inductor: 0.4 A saturation against 0.21 A peak. |
| PS1, PS2 | 2 | B1215S-2WR3 | B1215S-2WR3 | C5369480 | Converter_DCDC_Murata_MEE3SxxxxSC_THT | through-hole; Isolated 12 V -> 15 V, 2 W SIP-4 (pinout 1 -Vin, 2 +Vin, 3 0V, 4 +Vout). Two of them make +-15 V raw. Footprint: Murata MEE3S (same pins; the module body is 19.5 x 7 mm, longer than the footprint's outline).; 10.0 mm tall |
| Q1, Q2 | 2 | AO3400A | AO3400A | C20917 | SOT-23 | - |
| Q3 | 1 | AO3401A | AO3401A | C15127 | SOT-23 | - |
| Q4 | 1 | AS2324 | AS2324 | C232272 | SOT-23 | - |
| R1, R4 | 2 | 120k | - | C25808 | R_0603_1608Metric | - |
| R2, R5, R149 | 3 | 330k | - | C23137 | R_0603_1608Metric | - |
| R3, R6, R10, R11, R13, R14, R15, R16, R17, R28, R29, R30, R42, R45, R146, R150 | 16 | 10k | - | C25804 | R_0603_1608Metric | - |
| R7, R31, R32, R33, R34, R35, R36, R37, R38, R39, R54, R61, R71, R78, R88, R95, R105, R112, R153, R157 | 20 | 1k | - | C21190 | R_0603_1608Metric | - |
| R8 | 1 | 33k | - | C4216 | R_0603_1608Metric | - |
| R9 | 1 | 82k | - | C23254 | R_0603_1608Metric | - |
| R12, R135, R174, R175, R176, R177, R183, R188 | 8 | 100R | - | C22775 | R_0603_1608Metric | - |
| R18, R19, R50, R65, R67, R82, R84, R99, R101, R116 | 10 | 5.1k | - | C23186 | R_0603_1608Metric | - |
| R20, R25, R41, R44, R46, R49, R66, R83, R100, R173 | 10 | 33R | - | C23140 | R_0603_1608Metric | - |
| R21, R22, R40, R43, R136, R137, R138, R139, R140, R141, R142, R143, R160, R161, R179 | 15 | 100k | - | C25803 | R_0603_1608Metric | - |
| R23 | 1 | 75R | - | C4275 | R_0603_1608Metric | - |
| R24, R144 | 2 | 1M | - | C22935 | R_0603_1608Metric | - |
| R26, R47, R48, R168 | 4 | 10R | - | C22859 | R_0603_1608Metric | - |
| R27, R123, R124, R125, R132, R133, R134, R152, R156 | 9 | 47R | - | C23182 | R_0603_1608Metric | - |
| R51, R64, R68, R81, R85, R98, R102, R115 | 8 | 2.7k | - | C13167 | R_0603_1608Metric | - |
| R52, R63, R69, R80, R86, R97, R103, R114 | 8 | 1.8k | - | C4177 | R_0603_1608Metric | - |
| R53, R62, R70, R79, R87, R96, R104, R113 | 8 | 1.2k | - | C22765 | R_0603_1608Metric | - |
| R55, R60, R72, R77, R89, R94, R106, R111 | 8 | 820R | - | C23253 | R_0603_1608Metric | - |
| R56, R59, R73, R76, R90, R93, R107, R110, R145 | 9 | 680R | - | C23228 | R_0603_1608Metric | - |
| R57, R58, R74, R75, R91, R92, R108, R109 | 8 | 560R | - | C23204 | R_0603_1608Metric | - |
| R117, R118, R126, R127 | 4 | 220R | - | C22962 | R_0603_1608Metric | - |
| R119, R120, R128, R129 | 4 | 470R | - | C23179 | R_0603_1608Metric | - |
| R121, R122, R130, R131 | 4 | 300R | - | C23025 | R_0603_1608Metric | - |
| R147, R180, R181, R189, R190 | 5 | 47k | - | C25819 | R_0603_1608Metric | - |
| R148 | 1 | 220k | - | C22961 | R_0603_1608Metric | - |
| R151 | 1 | 20k | - | C4184 | R_0603_1608Metric | - |
| R154, R158 | 2 | 3.3k | - | C22978 | R_0603_1608Metric | - |
| R155, R159 | 2 | 22R | - | C23345 | R_0603_1608Metric | - |
| R162, R163 | 2 | 6.81k 0.1% | RT0603BRD076K81L | C861538 | R_0603_1608Metric | Phantom feed resistors, thin film 0.1 % (matched for the input's common-mode rejection). |
| R164, R165, R170, R178 | 4 | 2.2k | - | C4190 | R_0603_1608Metric | - |
| R166 | 1 | 1.1k | - | C22764 | R_0603_1608Metric | - |
| R167 | 1 | 110R | - | C2906985 | R_0603_1608Metric | - |
| R169, R171, R172, R186 | 4 | 4.7k | - | C23162 | R_0603_1608Metric | - |
| R182 | 1 | 0.27R | - | C2934263 | R_0805_2012Metric | - |
| R184 | 1 | 470k | - | C23178 | R_0603_1608Metric | - |
| R185 | 1 | 12.4k | - | C2930060 | R_0603_1608Metric | - |
| R187 | 1 | 39k | - | C23153 | R_0603_1608Metric | - |
| SW1, SW2, SW3 | 3 | BTN | - | C318884 | SW_Push_1P1T_XKB_TS-1187A | - |
| SW4, SW5, SW6 | 3 | MSK12C02 | MSK12C02 | C431540 | SW_SPDT_Shouhan_MSK12C02 | Side-actuated SPDT slide switches on the front edge: GAIN +20 dB (SW4), GAIN +40 dB (SW5), PHANTOM 48 V (SW6, signal level only: it switches a FET). KiCad's own Shouhan MSK12C02 land pattern (no datasheet in docs/datasheets). |
| U1, U6 | 2 | LT3045 | LT3045EMSE#TRPBF | C666577 | MSOP-12-1EP_3x4.039mm_P0.65mm_EP1.651x2.845mm | +12VA (from +15 V raw) and +3V3_REF (from +5 V). Vout = 100 uA x Rset. |
| U2 | 1 | LT3094 | LT3094EMSE#TRPBF | C670494 | MSOP-12-1EP_3x4.039mm_P0.65mm_EP1.651x2.845mm | -12VA from -15 V raw. EN/UV tied to IN (-15 V): the datasheet's bipolar enable; check before ordering. |
| U3 | 1 | K7805-1000R3 | K7805-1000R3 | C2992391 | Converter_DCDC_RECOM_R-78E-0.5_THT | through-hole; R-78E-compatible 5 V / 1 A switching module (pins 1 IN, 2 GND, 3 OUT).; 10.2 mm tall |
| U4 | 1 | AMS1117-3.3 | AMS1117-3.3 | C6186 | SOT-223-3_TabPin2 | - |
| U5 | 1 | LP5907-1.2 | L-LP5907MFX-1.2/NOPB | C49190431 | SOT-23-5 | - |
| U7, U13, U14, U36 | 4 | LP5907-3.3 | LP5907MFX-3.3/NOPB | C80670 | SOT-23-5 | - |
| U8 | 1 | iCE40UP5K-SG48I | ICE40UP5K-SG48I | - | QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm_Vias | hand-solder: consigned: JLCPCB lists it (C2678152) with 0 stock; buy from Digi-Key/Mouser and solder by hot air (QFN-48, 0.5 mm) or send it as a consigned part; Chosen over the ECP5: 5280 LUTs, 8 DSP MACs and 1 Mbit SPRAM fit interpolation + 5th-order modulator + S/PDIF FIFO, QFN-48 routes on 4 layers. The in-stock ECP5-25F (C1550762) is caBGA-256 and KiCad has no symbol for it. |
| U9, U30 | 2 | W25Q32JV | W25Q32JVSSIQ | C179173 | SOIC-8_5.3x5.3mm_P1.27mm | Two: the FPGA's configuration flash (U9) and the XU316's QSPI boot flash (U30, 3.3 V VDDIOL domain). The -IQ part ships with quad enable set, which the XU316's QSPI boot (Quad I/O read 0xEB at power-up) needs. |
| U10 | 1 | USBLC6-2SC6 | USBLC6-2SC6 | C7519 | SOT-23-6 | - |
| U11 | 1 | 74LVC1GU04 | SN74LVC1GU04DBVR | C81934 | SOT-23-5 | - |
| U12 | 1 | 74LVC1G14 | SN74LVC1G14DBVR | C7835 | SOT-23-5 | - |
| U15 | 1 | 74LVC1G32 | SN74LVC1G32DBVR | C10096 | SOT-23-5 | - |
| U16 | 1 | 74LVC163 | 74LVC163PW,118 | C548180 | TSSOP-16_4.4x5mm_P0.65mm | MCLK/8 divider (Q2) on +3V3_CLK. Stock 119 at check time: fine for 10 boards, line up an alternate before 100. |
| U17, U18, U19, U20, U21, U22, U23, U24 | 8 | 74LVC574 | SN74LVC574APWR | C7672 | TSSOP-20_4.4x6.5mm_P0.65mm | Reclocking flip-flops and FIR delay line, one per channel, on +3V3_REF only. Upgrade path: 74AUC/NC7SZ74 singles. |
| U25, U26, U27, U28 | 4 | OPA1612 | OPA1612AIDR | C94590 | SOIC-8_3.9x4.9mm_P1.27mm | Two per channel: difference amp + Sallen-Key, then the balanced buffer / inverter. |
| U29 | 1 | XU316-1024-QF60B | XU316-1024-QF60B-C24 | C6617472 | XMOS_QFN-60_7x7mm_P0.4mm_EP3.6x3.6mm_4VDD | through-hole; USB Audio Class 2 bridge: USB 2.0 HS in, I2S out (master, from the FPGA's MCLK/2 on X1D00), FS44 / MUTE status to the FPGA. QFN-60 7x7 mm 0.4 mm with four VDD paddles bridged to their VDD pins and a GND paddle with 12 vias: hardware/gen_xu316.py writes the symbol and land pattern from docs/datasheets/xu316-1024-qf60b.pdf. MSL 3: bake if the bag was open more than 168 h. Needs firmware (XMOS lib_xua, xflash over the xSYS2 header).; 0.9 mm tall |
| U31 | 1 | TLV62569 | TLV62569DBVR | C141836 | SOT-23-5 | XU316 VDD + PLL_AVDD 0.9 V from +5 V, 2 A (the datasheet's G.1 asks for a 1 A capable core supply). Vout = 0.6 V x (1 + 10k / 20k). |
| U32 | 1 | LP5907-1.8 | LP5907MFX-1.8 | C23380872 | SOT-23-5 | XU316 VDDIOB18 + USB_VDD18 from +3V3 (so 1.8 V never leads the 3.3 V IO). |
| U33 | 1 | TPA6120A2 | TPA6120A2DWPR | C70439 | TI_DWP0020B_HSOP-20-1EP_7.5x12.8mm_P1.27mm_EP2.79x3.81mm | through-hole; Headphone amp on +-12VA, non-inverting gain 1.30 (Rf 1k, Ri 3.3k, Rs 47R, Ro 22R; datasheet figure 14 and section 10.2.1.2.1). DWP PowerPAD land pattern from the datasheet's example board layout (gen_audio_io.py), thermal pad to ground.; 2.65 mm tall |
| U34 | 1 | INA217 | INA217AIDWR | C1849416 | SOIC-16W_7.5x10.3mm_P1.27mm | Microphone preamp on +-12VA as the datasheet's figure 16: 6.81k phantom feeds, 47 uF 63 V coupling, 1N4148 clamps to the rails, 2.2k bias resistors. Gain 20 dB (RG 1.1k), +20 dB switch (110R in parallel), +40 dB switch (10R in parallel). |
| U35 | 1 | PCM1863 | PCM1863DBTR | C529569 | TSSOP-30_4.4x7.8mm_P0.5mm | Recording ADC, I2C-controlled (MD0 low, address pin low) by the XU316, I2S slave to the XU316's BCLK / LRCK, SCKI = MCLK/2. Same pinout as the PCM1862 (KiCad symbol Audio:PCM1862DBT). AVDD on its own LP5907 (+3V3_ADC). |
| U37 | 1 | LM3478 | LM3478MAX/NOPB | C115907 | SOIC-8_3.9x4.9mm_P1.27mm | 48 V phantom boost from VIN: 400 kHz (39k), 100 uH, AS2324 100 V FET, SS110, RSEN 0.27R, Vout 49.0 V (470k / 12.4k), compensation 4.7k + 22 nF as the datasheet's figure 27. Switched off by cutting its input (AO3401A), off by default. |
| X1 | 1 | 45.1584MHz | SX3M45.1584M20F30TNN | C2901589 | Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm | SCTF SX3M CMOS XO, 3225. Placeholder for a low-phase-noise part (Crystek CCHD-575 / NDK NZ2520SDA class) once JLCPCB stocks one.; 1.0 mm tall |
| X2 | 1 | 49.152MHz | SX3M49.152M20F30TNN | C2901591 | Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm | SCTF SX3M CMOS XO, 3225 (same family as the 45.1584 MHz one).; 1.0 mm tall |
| Y1 | 1 | 24MHz | X322524MOB4SI | C70590 | Crystal_SMD_3225-4Pin_3.2x2.5mm | XU316 crystal: 24 MHz, 12 pF load, ESR 50 ohm (datasheet figure 11 asks <= 60 ohm, 12 pF): Rd 680R, Rf 1M, 22 pF + 22 pF as figure 11.; 0.8 mm tall |


Not in the assembly BOM (holes, fiducials, test points): FID1, FID2 Fiducial (Fiducial_1mm_Mask2mm); H1, H2, H3, H4 M3 (MountingHole_3.2mm_M3); TP1 VIN (TestPoint_Pad_D1.5mm); TP2 GND (TestPoint_Pad_D1.5mm); TP3 +12VA (TestPoint_Pad_D1.5mm); TP4 -12VA (TestPoint_Pad_D1.5mm); TP5 +5V (TestPoint_Pad_D1.5mm); TP6 +3V3 (TestPoint_Pad_D1.5mm); TP7 +1V2 (TestPoint_Pad_D1.5mm); TP8 3V3_REF (TestPoint_Pad_D1.5mm); TP9 MCLK (TestPoint_Pad_D1.5mm); TP10 DSM_CLK (TestPoint_Pad_D1.5mm); TP11 +0V9 (TestPoint_Pad_D1.5mm); TP12 +1V8 (TestPoint_Pad_D1.5mm); TP13 P48 (TestPoint_Pad_D1.5mm).

## 7. Cost

Estimate for JLCPCB (160 x 120 mm, 4 layers, HASL; PCB prices read 2026-10-14, assembly 2026-09-09), USD before shipping and tax:

| Boards | PCB | Assembly | Parts | Total | Per board |
|---|---|---|---|---|---|
| 1 | $36.84 | $185.87 | $103.27 | $325.98 | **$325.98** |
| 10 | $48.67 | $247.07 | $881.90 | $1,177.64 | **$117.76** |
| 100 | $240.04 | $629.07 | $7,073.55 | $7,942.66 | **$79.43** |


What drives the price at 1 board:

- feeder loading, 54 extended parts: $165.78. swap extended parts for basic ones (each saves the loading fee)
- PCB (low-volume rate x 1.92 dm² x 5 + fees): $36.84. fewer layers, a smaller board, or more boards per order (the engineering fee is fixed)
- LT3045 (C666577) x2/board: $16.17. a cheaper or basic-library alternative, or fewer of them; price ladder drops at higher quantities

3 BOM lines had no price (no LCSC number or not in the parts database) and count as zero.

## 8. Reliability: top risks (DFMEA)

The 10 highest-priority rows of 291 in the design FMEA (`studio/dfmea.json`), sorted by action priority then RPN. Severity, occurrence and detection are 1 to 10; RPN is their product; AP is H when S >= 9 and O >= 3 or RPN >= 120, M when RPN >= 60 or S >= 9.

| AP | RPN | Id | Class | Item | Failure mode | Effect | S | O | D | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| H | 210 | Q1.short | mosfet | Q1 | drain-source short | bus shorted: fire or fuse risk, other switches destroyed | 10 | 3 | 7 | open |
| H | 168 | J10.esd | external | J10 | ESD or surge from the outside | transceiver or MCU pin destroyed (1 of 1 signal nets of J10 unprotected) | 7 | 3 | 8 | open |
| H | 168 | J11.esd | external | J11 | ESD or surge from the outside | transceiver or MCU pin destroyed (2 of 2 signal nets of J11 unprotected) | 7 | 3 | 8 | open |
| H | 168 | J12.esd | external | J12 | ESD or surge from the outside | transceiver or MCU pin destroyed (3 of 3 signal nets of J12 unprotected) | 7 | 3 | 8 | open |
| H | 168 | J13.esd | external | J13 | ESD or surge from the outside | transceiver or MCU pin destroyed (2 of 2 signal nets of J13 unprotected) | 7 | 3 | 8 | open |
| H | 168 | J2.esd | external | J2 | ESD or surge from the outside | transceiver or MCU pin destroyed (8 of 8 signal nets of J2 unprotected) | 7 | 3 | 8 | open |
| H | 168 | J3.esd | external | J3 | ESD or surge from the outside | transceiver or MCU pin destroyed (4 of 4 signal nets of J3 unprotected) | 7 | 3 | 8 | open |
| H | 168 | J4.esd | external | J4 | ESD or surge from the outside | transceiver or MCU pin destroyed (5 of 5 signal nets of J4 unprotected) | 7 | 3 | 8 | open |
| H | 168 | J5.esd | external | J5 | ESD or surge from the outside | transceiver or MCU pin destroyed (1 of 1 signal nets of J5 unprotected) | 7 | 3 | 8 | open |
| H | 168 | J6.esd | external | J6 | ESD or surge from the outside | transceiver or MCU pin destroyed (2 of 2 signal nets of J6 unprotected) | 7 | 3 | 8 | open |


## 9. Theory of operation

*To write: `docs/theory.md` is missing. Put there how the circuit works, stage by stage in the order of the power tree and block diagram: input protection, regulation, the controller, each interface; the numbers that matter (voltages, currents, timings) with the requirement id they satisfy. The generator pastes the file here on the next run; the file is prose only (tables and figures come from the pipeline).*


## 10. Safety

*To write: `docs/safety.md` is missing. Put there voltages and currents present, what is hot, what is isolated and what is not, the fuse or limit upstream, handling (ESD), disposal, and the standards the design follows. The generator pastes the file here on the next run; the file is prose only (tables and figures come from the pipeline).*


## 11. Revision

| | |
|---|---|
| Board revision | A |
| Product version | 1 |
| Phase | concept |
| Manufacturer profile | jlcpcb-4l |
| Schematic | `fpga_dac.kicad_sch` (6 sheets: Power: 12 V input, +-12 V analog, 5 / 3.3 / 1.2 V digital, reference and clock rails, FPGA, configuration flash, inputs (USB bridge, S/PDIF), controls, Master clocks, MCLK/8 divider, reclocking flip-flops and the FIR taps, Output stages: difference amplifier, Sallen-Key low-pass, balanced drivers, mute, USB audio bridge: XMOS XU316, QSPI boot flash, 24 MHz crystal, 0.9 / 1.8 V rails, Headphone amplifier, microphone preamp, phantom power, recording ADC) |
| Board | `fpga_dac.kicad_pcb` |
| Generated | 2026-12-17, npi.docs |

The changelog of this revision, the ECOs and the waived findings are in the release package (`release/rev-A/03_review/CHANGELOG.md`).
