# FPGA DAC user manual

Board rev A · product version 1 · 2026-12-17

## 1. Introduction

*To write: `docs/intro.md` is missing. Put there what the product is, who it is for, what it connects to and what it must not be used for; two or three paragraphs, the first one quotable on its own. The generator pastes the file here on the next run; the file is prose only (tables and figures come from the pipeline).*


## 2. Safety

*To write: `docs/safety.md` is missing. Put there voltages and currents present, what is hot, what is isolated and what is not, the fuse or limit upstream, handling (ESD), disposal, and the standards the design follows. The generator pastes the file here on the next run; the file is prose only (tables and figures come from the pipeline).*


Power enters through J1 (12V DC, VIN_RAW), J6 (TORX1353, +3V3_OPT), J4 (XSYS2, +1V8). Check the polarity against the pinout below before applying power: the connectors are not keyed unless the enclosure says so.

## 3. What is in the box

- The FPGA DAC board, rev A (160 x 120 mm)
- Fitted by hand after assembly: J1 (12V DC), J2 (PROG), J3 (USB-C), J5 (RCJ-041), J6 (TORX1353), J7, J10 (RCJ-043), J8, J9 (NC3MAH-0), J11 (NMJ6HCD2), J12 (SJ-43514), J13 (NCJ6FI-H), PS1, PS2 (B1215S-2WR3), U8 (iCE40UP5K-SG48I)

## 4. Connections

![Block diagram](figures/block_diagram.svg)

### J1: 12V DC

| Pin | Name | Net |
|---|---|---|
| 1 | - | VIN_RAW |
| 2 | - | GND |
| 3 | - | - |


![J1 pinout, board top view](figures/pinout_J1.svg)

### J2: PROG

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

| Pin | Name | Net |
|---|---|---|
| 1 | SHIELD | GND |
| 2 | SIG | SPDIF_COAX_IN |


![J5 pinout, board top view](figures/pinout_J5.svg)

### J6: TORX1353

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

| Pin | Name | Net |
|---|---|---|
| 1 | SHIELD | GND |
| 2 | SIG | RCA_L |


![J7 pinout, board top view](figures/pinout_J7.svg)

### J8: NC3MAH-0

| Pin | Name | Net |
|---|---|---|
| 1 | - | GND |
| 2 | - | XLR_L_HOT |
| 3 | - | XLR_L_COLD |
| G | - | GND |


![J8 pinout, board top view](figures/pinout_J8.svg)

### J9: NC3MAH-0

| Pin | Name | Net |
|---|---|---|
| 1 | - | GND |
| 2 | - | XLR_R_HOT |
| 3 | - | XLR_R_COLD |
| G | - | GND |


![J9 pinout, board top view](figures/pinout_J9.svg)

### J10: RCJ-043

| Pin | Name | Net |
|---|---|---|
| 1 | SHIELD | GND |
| 2 | SIG | RCA_R |


![J10 pinout, board top view](figures/pinout_J10.svg)

### J11: NMJ6HCD2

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

| Pin | Name | Net |
|---|---|---|
| R1 | - | HP_R |
| R2 | - | GND |
| S | - | HS_MIC |
| T | - | HP_L |


![J12 pinout, board top view](figures/pinout_J12.svg)

### J13: NCJ6FI-H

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


## 5. Power and indicators

![Power tree](figures/power_tree.svg)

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

Indicators:

| LED | Colour / value | On the rail | Meaning |
|---|---|---|---|
| D3 | red | +5V | lit when that rail is up |
| D10 | red | +3V3 | lit when that rail is up |
| D11 | red | +3V3 | lit when that rail is up |
| D12 | red | +3V3 | lit when that rail is up |
| D19 | red |  | lit when that rail is up |
| D4 | white |  | lit when that rail is up |
| D5 | white |  | lit when that rail is up |
| D6 | white |  | lit when that rail is up |
| D7 | white |  | lit when that rail is up |
| D8 | white |  | lit when that rail is up |
| D9 | white |  | lit when that rail is up |

Test points for a meter or a scope (board coordinates in mm, KiCad frame):

| Net | Ref | Pad | X | Y | Side | Kind |
|---|---|---|---|---|---|---|
| +0V9 | TP11 | 1 | 15.5 | 29.0 | top | testpoint |
| +15V_RAW | PS1 | 4 | 146.0 | 63.62 | both | tht |
| +1V2 | TP7 | 1 | 52.75 | 64.5 | top | testpoint |
| +1V8 | J4 | 1 | 44.79 | 16.05 | top | header |
| +1V8 | TP12 | 1 | 10.0 | 18.5 | top | testpoint |
| +3V3 | J2 | 1 | 5.0 | 62.0 | both | header |
| +3V3 | TP6 | 1 | 37.5 | 52.5 | top | testpoint |
| +3V3_O44 | X1 | 1 | 101.95 | 75.825 | top | connector |
| +3V3_O44 | X1 | 4 | 101.95 | 74.175 | top | connector |
| +3V3_O48 | X2 | 1 | 109.95 | 75.825 | top | connector |
| +3V3_O48 | X2 | 4 | 109.95 | 74.175 | top | connector |
| +3V3_OPT | J6 | 3 | 55.08 | 10.4 | both | connector |
| +3V3_REF | TP8 | 1 | 112.25 | 61.5 | top | testpoint |
| +5V | TP5 | 1 | 75.25 | 75.75 | top | testpoint |
| +5V | U3 | 3 | 92.0 | 83.33 | both | tht |
| CRESET_N | J2 | 7 | 5.0 | 69.62 | both | header |
| DSM_CLK | TP10 | 1 | 105.75 | 55.25 | top | testpoint |
| GND | J1 | 2 | 14.0 | 9.0 | both | connector |
| GND | J10 | 1 | 80.0 | 4.5 | both | connector |
| GND | J11 | S | 98.115 | 116.0 | both | connector |
| GND | J12 | R2 | 78.5 | 117.1 | both | connector |
| GND | J13 | 1 | 28.6 | 101.6 | both | connector |
| GND | J13 | G | 22.5 | 108.9 | both | connector |
| GND | J13 | S | 17.3 | 108.9 | both | connector |
| GND | J2 | 2 | 7.54 | 62.0 | both | header |
| GND | J3 | A1 | 29.25 | 8.045 | top | connector |
| GND | J3 | A12 | 22.75 | 8.045 | top | connector |
| GND | J3 | B1 | 22.75 | 8.045 | top | connector |
| GND | J3 | B12 | 29.25 | 8.045 | top | connector |
| GND | J3 | SH | 30.32 | 7.13 | both | connector |
| GND | J3 | SH | 30.32 | 2.95 | both | connector |
| GND | J3 | SH | 21.68 | 7.13 | both | connector |
| GND | J3 | SH | 21.68 | 2.95 | both | connector |
| GND | J4 | 3 | 43.52 | 16.05 | top | header |
| GND | J4 | 5 | 42.25 | 16.05 | top | header |
| GND | J4 | 7 | 40.98 | 16.05 | top | header |
| GND | J4 | 9 | 39.71 | 16.05 | top | header |
| GND | J5 | 1 | 39.0 | 4.5 | both | connector |
| GND | J6 | 2 | 52.54 | 10.4 | both | connector |
| GND | J6 | 5 | 59.01 | 6.2 | both | connector |
| GND | J6 | 6 | 48.61 | 6.2 | both | connector |
| GND | J7 | 1 | 68.0 | 4.5 | both | connector |
| GND | J8 | 1 | 106.0 | 20.6 | both | connector |
| GND | J8 | G | 102.19 | 15.52 | both | connector |
| GND | J9 | 1 | 136.0 | 20.6 | both | connector |
| GND | J9 | G | 132.19 | 15.52 | both | connector |
| GND | PS1 | 1 | 146.0 | 56.0 | both | tht |
| GND | PS1 | 3 | 146.0 | 61.08 | both | tht |
| GND | PS2 | 1 | 146.0 | 78.0 | both | tht |
| GND | PS2 | 4 | 146.0 | 85.62 | both | tht |
| GND | TP2 | 1 | 2.25 | 9.0 | top | testpoint |
| GND | U29 | 65 | 27.35 | 25.75 | both | tht |
| GND | U29 | 65 | 27.35 | 24.85 | both | tht |
| GND | U29 | 65 | 27.35 | 23.95 | both | tht |
| GND | U29 | 65 | 27.35 | 23.05 | both | tht |
| GND | U29 | 65 | 26.45 | 25.75 | both | tht |
| GND | U29 | 65 | 26.45 | 23.05 | both | tht |
| GND | U29 | 65 | 25.55 | 25.75 | both | tht |
| GND | U29 | 65 | 25.55 | 23.05 | both | tht |
| GND | U29 | 65 | 24.65 | 25.75 | both | tht |
| GND | U29 | 65 | 24.65 | 24.85 | both | tht |
| GND | U29 | 65 | 24.65 | 23.95 | both | tht |
| GND | U29 | 65 | 24.65 | 23.05 | both | tht |
| GND | U3 | 2 | 92.0 | 80.79 | both | tht |
| GND | U33 | 21 | 84.0 | 85.8 | both | tht |
| GND | U33 | 21 | 84.0 | 87.0 | both | tht |
| GND | U33 | 21 | 84.0 | 88.2 | both | tht |
| GND | U8 | 49 | 44.6 | 54.6 | both | tht |
| GND | U8 | 49 | 44.6 | 56.0 | both | tht |
| GND | U8 | 49 | 44.6 | 57.4 | both | tht |
| GND | U8 | 49 | 46.0 | 54.6 | both | tht |
| GND | U8 | 49 | 46.0 | 56.0 | both | tht |
| GND | U8 | 49 | 46.0 | 57.4 | both | tht |
| GND | U8 | 49 | 47.4 | 54.6 | both | tht |
| GND | U8 | 49 | 47.4 | 56.0 | both | tht |
| GND | U8 | 49 | 47.4 | 57.4 | both | tht |
| GND | X1 | 2 | 104.05 | 75.825 | top | connector |
| GND | X2 | 2 | 112.05 | 75.825 | top | connector |
| MCLK | TP9 | 1 | 111.0 | 78.75 | top | testpoint |
| UART_RX | J2 | 10 | 7.54 | 72.16 | both | header |
| UART_TX | J2 | 9 | 5.0 | 72.16 | both | header |
| USB_CC1 | J3 | A5 | 27.25 | 8.045 | top | connector |
| USB_CC2 | J3 | B5 | 24.25 | 8.045 | top | connector |
| USB_DN | J3 | A7 | 25.75 | 8.045 | top | connector |
| USB_DN | J3 | B7 | 26.75 | 8.045 | top | connector |
| USB_DP | J3 | A6 | 26.25 | 8.045 | top | connector |
| USB_DP | J3 | B6 | 25.25 | 8.045 | top | connector |
| VBUS | J3 | A4 | 28.45 | 8.045 | top | connector |
| VBUS | J3 | A9 | 23.55 | 8.045 | top | connector |
| VBUS | J3 | B4 | 23.55 | 8.045 | top | connector |
| VBUS | J3 | B9 | 28.45 | 8.045 | top | connector |
| VIN | PS1 | 2 | 146.0 | 58.54 | both | tht |
| VIN | PS2 | 2 | 146.0 | 80.54 | both | tht |
| VIN | TP1 | 1 | 115.5 | 27.25 | top | testpoint |
| VIN | U3 | 1 | 92.0 | 78.25 | both | tht |
| VIN_RAW | J1 | 1 | 14.0 | 15.0 | both | connector |
| XU_TCK | J4 | 4 | 43.52 | 19.95 | top | header |
| XU_TDI | J4 | 8 | 40.98 | 19.95 | top | header |
| XU_TDO | J4 | 6 | 42.25 | 19.95 | top | header |
| XU_TMS | J4 | 2 | 44.79 | 19.95 | top | header |

## 6. Specifications

| Id | Requirement | Verified by | Status |
|---|---|---|---|
| AUD-1 | THD+N below -110 dB (1 kHz, 0 dBFS-1 dB, 20 Hz-20 kHz bandwidth) at the balanced output | analysis | open |
| AUD-2 | Dynamic range above 120 dB A-weighted (-60 dBFS method) at the balanced output | analysis | open |
| AUD-3 | Single-ended RCA output 2.0 Vrms +-0.2 dB at 0 dBFS into 10 kohm | test | open |
| AUD-4 | Balanced XLR output 4.0 Vrms +-0.2 dB at 0 dBFS into 600 ohm | test | open |
| AUD-5 | Frequency response 20 Hz-20 kHz within +-0.1 dB at 44.1 kHz and above | analysis | open |
| AUD-6 | No pop above 1 mV at the outputs on power-up, power-down, input or sample-rate change (relay mute) | test | open |
| DSP-1 | No DAC chip: conversion by the FPGA's 5th-order (or higher) 1-bit delta-sigma modulator at 128 fs and a 4-tap semi-digital FIR in discrete flip-flops | inspection | open |
| DSP-2 | Oversampling interpolation filter: halfband 2x with passband ripple +-0.01 dB to 0.4535 fs and stopband above 90 dB from 0.5465 fs, then CIC3 to 128 fs | analysis | open |
| DSP-3 | Output bits reclocked by flip-flops clocked from the master oscillator (MCLK/8), on their own regulated rail (+3V3_REF) | inspection | open |
| DSP-4 | Two master oscillators, 45.1584 MHz and 49.152 MHz; the unused one is unpowered | test | open |
| DSP-5 | Gateware in Verilog: simulated with iverilog (bit-exact against the model) and synthesized with yosys for the iCE40UP5K | analysis | open |
| DSP-6 | Digital volume control in 0.5 dB steps, 0 to -80 dB and mute, with at least 32-bit internal precision | demo | open |
| IO-1 | USB-C, USB Audio Class 2 (USB 2.0 high speed, 90 ohm D+/D- pair), 2 channels out (44.1 to 384 kHz, up to 32-bit, to the DAC) and 2 channels in (44.1 to 96 kHz, 24-bit, from the PCM1863), through an XMOS XU316 on the board (QSPI boot flash, xSYS2 JTAG header), asynchronous, clocked by the DAC's MCLK | test | open |
| IO-2 | S/PDIF coax input (75 ohm, 0.5 Vpp) and Toslink optical input, 32 to 192 kHz, decoded in the FPGA | test | open |
| IO-3 | Input select button; LEDs show the active input (USB, coax, optical) | demo | open |
| IO-4 | Sample-rate LEDs: 44.1 kHz or 48 kHz family and the multiple (x1, x2, x4, x8) | demo | open |
| IO-5 | Volume up / down buttons | demo | open |
| HP-1 | Headphone output on the front: 6.35 mm stereo jack and 3.5 mm 4-pole headset jack (CTIA), from the single-ended output through a TPA6120A2 on +-12 V; level set by the digital volume | inspection | open |
| HP-2 | Headphone level at 0 dBFS: at least 2.5 Vrms into 300 ohm and 1.6 Vrms (80 mW) into 32 ohm; output impedance 22 ohm | test | open |
| HP-3 | Headphone THD+N below -90 dB at 1 kHz, 100 mW into 32 ohm, and below -100 dB at 2 Vrms into 300 ohm (20 Hz-20 kHz) | test | open |
| HP-4 | Headphone output noise below 5 uVrms A-weighted with digital silence; no pop above 3 mV at power-up, power-down, input or sample-rate change (relay mute with the line outputs) | test | open |
| MIC-1 | Studio microphone input on the front: XLR / 6.35 mm combo (balanced), INA217 preamp with switchable gain 20 / 40 / 60 dB, then the ADC's PGA -12 to +32 dB | test | open |
| MIC-2 | Microphone EIN better than -125 dBu (150 ohm source, 60 dB gain, 20 Hz-20 kHz unweighted) | analysis | open |
| MIC-3 | Switchable 48 V phantom power, 48 V +-4 V through 6.81 kohm 0.1 % feeds (IEC 61938 P48), up to 10 mA per microphone, off by default, indicated by an LED | test | open |
| MIC-4 | Headset microphone on the 3.5 mm jack's sleeve (CTIA) with plug-in power: about 2.6 V through 2.2 kohm | test | open |
| MIC-5 | Recording ADC PCM1863, 24-bit, 44.1 to 96 kHz, its input mux picking the headset microphone or the XLR preamp on each channel; recorded over USB (IO-1) | test | open |
| PWR-1 | Runs from 12 V DC (10.8 to 13.2 V) through a 5.5 x 2.1 mm barrel jack, reverse-polarity protected | test | open |
| PWR-2 | Input current below 900 mA at 12 V with the line outputs and the headphones (32 ohm) at full scale and phantom power on | test | open |
| PWR-3 | Analog rails +-12 V within 2 %, from isolated modules and LT3045 / LT3094 ultra-low-noise regulators | test | open |
| PWR-4 | Flip-flop reference rail +3V3_REF within 1 %, noise below 2 uVrms (10 Hz-100 kHz) | test | open |
| PWR-5 | Digital rails: +5 V, +3.3 V within 3 %, FPGA core +1.2 V within 5 % | test | open |
| MECH-1 | 160 x 120 mm four-layer board (JLC04161H-7628), four M3 holes; inputs and line outputs on the rear edge; buttons, headphone jacks, microphone combo jack and its switches on the front edge | inspection | open |
| COST-1 | Board unit cost below 120 USD at 10 units (PCB + assembly + parts, FPGA and XLR jacks included) | analysis | open |


## 7. Enclosure and mounting

*No enclosure: run the mech step for the two-shell box and its dimensions.*

| Ref | X (mm) | Y (mm) | Drill (mm) | Plated | Thread |
|---|---|---|---|---|---|
| H1 | 3.5 | 3.5 | 3.2 | no | M3 |
| H3 | 3.5 | 116.5 | 3.2 | no | M3 |
| H2 | 156.5 | 3.5 | 3.2 | no | M3 |
| H4 | 156.5 | 116.5 | 3.2 | no | M3 |


## 8. Troubleshooting

What the design FMEA expects to fail first, what you would see, and what to check:

| Symptom (effect) | Likely cause (failure mode) | Where | Check |
|---|---|---|---|
| bus shorted: fire or fuse risk, other switches destroyed | drain-source short | Q1 | current sense trip, fuse, bring-up current limit |
| transceiver or MCU pin destroyed (1 of 1 signal nets of J10 unprotected) | ESD or surge from the outside | J10 | ESD test (IEC 61000-4-2) |
| transceiver or MCU pin destroyed (2 of 2 signal nets of J11 unprotected) | ESD or surge from the outside | J11 | ESD test (IEC 61000-4-2) |
| transceiver or MCU pin destroyed (3 of 3 signal nets of J12 unprotected) | ESD or surge from the outside | J12 | ESD test (IEC 61000-4-2) |
| transceiver or MCU pin destroyed (2 of 2 signal nets of J13 unprotected) | ESD or surge from the outside | J13 | ESD test (IEC 61000-4-2) |
| transceiver or MCU pin destroyed (8 of 8 signal nets of J2 unprotected) | ESD or surge from the outside | J2 | ESD test (IEC 61000-4-2) |
| transceiver or MCU pin destroyed (4 of 4 signal nets of J3 unprotected) | ESD or surge from the outside | J3 | ESD test (IEC 61000-4-2) |
| transceiver or MCU pin destroyed (5 of 5 signal nets of J4 unprotected) | ESD or surge from the outside | J4 | ESD test (IEC 61000-4-2) |
| transceiver or MCU pin destroyed (1 of 1 signal nets of J5 unprotected) | ESD or surge from the outside | J5 | ESD test (IEC 61000-4-2) |
| transceiver or MCU pin destroyed (2 of 2 signal nets of J6 unprotected) | ESD or surge from the outside | J6 | ESD test (IEC 61000-4-2) |

## 9. Theory of operation

*To write: `docs/theory.md` is missing. Put there how the circuit works, stage by stage in the order of the power tree and block diagram: input protection, regulation, the controller, each interface; the numbers that matter (voltages, currents, timings) with the requirement id they satisfy. The generator pastes the file here on the next run; the file is prose only (tables and figures come from the pipeline).*


## 10. Revision

Board rev A, product version 1, phase concept; generated 2026-12-17 by npi.docs. The changelog is in `release/rev-A/03_review/CHANGELOG.md`.
