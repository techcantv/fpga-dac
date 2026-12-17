# FPGA DAC assembly guide

Board rev A · 2026-12-17 · what the fab places, what you solder, how the board goes into its box

## 1. Summary

| | |
|---|---|
| Board | 160 x 120 mm, 4 layers, 1.6 mm |
| Assembly sides | top |
| Placed by the fab | 89 lines |
| Hand-soldered | 12 lines |
| Not populated (DNP) | 0 lines |
| Mechanical (holes, fiducials) | 15 lines |
| DFA findings | 0 high, 44 medium, 38 low |

## 2. Placed by the assembler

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
| J4 | 1 | XSYS2 | HX PZ1.27-2x5P TP | C41376037 | PinHeader_2x05_P1.27mm_Vertical_SMD | XMOS JTAG-only xSYS2 header (XU316 datasheet F.3), 2x5 1.27 mm SMD: 1 VREF = +1V8, 2 TMS, 4 TCK, 6 TDO, 8 TDI, 10 RST_N, odd pins GND. The XU316's JTAG is in its 1.8 V domain: use a 1.8 V XTAG4 only.; 4.0 mm tall |
| K1, K2, K3, K4 | 4 | G6K-2F-Y 12V | G6K-2F-Y-TR DC12 | C397192 | Relay_DPDT_Omron_G6K-2F-Y | Mute relays: NC contact shorts the jack to ground, NO contact connects the output stage.; 5.2 mm tall |
| L1 | 1 | 2.2uH | SMNR4020-2.2UH | C135262 | L_Changjiang_FNR4020S | 0.9 V buck inductor, 3.4 A saturation, 4x4 mm (KiCad land pattern: Changjiang FNR4020S, same size).; 2.0 mm tall |
| L2 | 1 | 100uH | CKCS4018-100uH/M | C5291806 | L_Cenker_CKCS4018 | Phantom boost inductor: 0.4 A saturation against 0.21 A peak. |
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
| U4 | 1 | AMS1117-3.3 | AMS1117-3.3 | C6186 | SOT-223-3_TabPin2 | - |
| U5 | 1 | LP5907-1.2 | L-LP5907MFX-1.2/NOPB | C49190431 | SOT-23-5 | - |
| U7, U13, U14, U36 | 4 | LP5907-3.3 | LP5907MFX-3.3/NOPB | C80670 | SOT-23-5 | - |
| U9, U30 | 2 | W25Q32JV | W25Q32JVSSIQ | C179173 | SOIC-8_5.3x5.3mm_P1.27mm | Two: the FPGA's configuration flash (U9) and the XU316's QSPI boot flash (U30, 3.3 V VDDIOL domain). The -IQ part ships with quad enable set, which the XU316's QSPI boot (Quad I/O read 0xEB at power-up) needs. |
| U10 | 1 | USBLC6-2SC6 | USBLC6-2SC6 | C7519 | SOT-23-6 | - |
| U11 | 1 | 74LVC1GU04 | SN74LVC1GU04DBVR | C81934 | SOT-23-5 | - |
| U12 | 1 | 74LVC1G14 | SN74LVC1G14DBVR | C7835 | SOT-23-5 | - |
| U15 | 1 | 74LVC1G32 | SN74LVC1G32DBVR | C10096 | SOT-23-5 | - |
| U16 | 1 | 74LVC163 | 74LVC163PW,118 | C548180 | TSSOP-16_4.4x5mm_P0.65mm | MCLK/8 divider (Q2) on +3V3_CLK. Stock 119 at check time: fine for 10 boards, line up an alternate before 100. |
| U17, U18, U19, U20, U21, U22, U23, U24 | 8 | 74LVC574 | SN74LVC574APWR | C7672 | TSSOP-20_4.4x6.5mm_P0.65mm | Reclocking flip-flops and FIR delay line, one per channel, on +3V3_REF only. Upgrade path: 74AUC/NC7SZ74 singles. |
| U25, U26, U27, U28 | 4 | OPA1612 | OPA1612AIDR | C94590 | SOIC-8_3.9x4.9mm_P1.27mm | Two per channel: difference amp + Sallen-Key, then the balanced buffer / inverter. |
| U31 | 1 | TLV62569 | TLV62569DBVR | C141836 | SOT-23-5 | XU316 VDD + PLL_AVDD 0.9 V from +5 V, 2 A (the datasheet's G.1 asks for a 1 A capable core supply). Vout = 0.6 V x (1 + 10k / 20k). |
| U32 | 1 | LP5907-1.8 | LP5907MFX-1.8 | C23380872 | SOT-23-5 | XU316 VDDIOB18 + USB_VDD18 from +3V3 (so 1.8 V never leads the 3.3 V IO). |
| U34 | 1 | INA217 | INA217AIDWR | C1849416 | SOIC-16W_7.5x10.3mm_P1.27mm | Microphone preamp on +-12VA as the datasheet's figure 16: 6.81k phantom feeds, 47 uF 63 V coupling, 1N4148 clamps to the rails, 2.2k bias resistors. Gain 20 dB (RG 1.1k), +20 dB switch (110R in parallel), +40 dB switch (10R in parallel). |
| U35 | 1 | PCM1863 | PCM1863DBTR | C529569 | TSSOP-30_4.4x7.8mm_P0.5mm | Recording ADC, I2C-controlled (MD0 low, address pin low) by the XU316, I2S slave to the XU316's BCLK / LRCK, SCKI = MCLK/2. Same pinout as the PCM1862 (KiCad symbol Audio:PCM1862DBT). AVDD on its own LP5907 (+3V3_ADC). |
| U37 | 1 | LM3478 | LM3478MAX/NOPB | C115907 | SOIC-8_3.9x4.9mm_P1.27mm | 48 V phantom boost from VIN: 400 kHz (39k), 100 uH, AS2324 100 V FET, SS110, RSEN 0.27R, Vout 49.0 V (470k / 12.4k), compensation 4.7k + 22 nF as the datasheet's figure 27. Switched off by cutting its input (AO3401A), off by default. |
| X1 | 1 | 45.1584MHz | SX3M45.1584M20F30TNN | C2901589 | Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm | SCTF SX3M CMOS XO, 3225. Placeholder for a low-phase-noise part (Crystek CCHD-575 / NDK NZ2520SDA class) once JLCPCB stocks one.; 1.0 mm tall |
| X2 | 1 | 49.152MHz | SX3M49.152M20F30TNN | C2901591 | Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm | SCTF SX3M CMOS XO, 3225 (same family as the 45.1584 MHz one).; 1.0 mm tall |
| Y1 | 1 | 24MHz | X322524MOB4SI | C70590 | Crystal_SMD_3225-4Pin_3.2x2.5mm | XU316 crystal: 24 MHz, 12 pF load, ESR 50 ohm (datasheet figure 11 asks <= 60 ohm, 12 pF): Rd 680R, Rf 1M, 22 pF + 22 pF as figure 11.; 0.8 mm tall |


The fab's BOM and pick-and-place files (`jlc_bom.csv`, `jlc_cpl.csv`, rotations corrected per footprint) are in `02_assembly/` of the release package.

## 3. Hand-soldered after assembly

| Refs | Qty | Value | MPN | LCSC | Footprint | Notes |
|---|---|---|---|---|---|---|
| J1 | 1 | 12V DC | DC-005 | C16214 | BarrelJack_Horizontal | hand-solder: through-hole barrel jack; 11.0 mm tall |
| J2 | 1 | PROG | - | C42431818 | PinHeader_2x05_P2.54mm_Vertical | hand-solder: through-hole 2x5 header: iceprog / FTDI SPI programming and UART; 8.5 mm tall |
| J3 | 1 | USB-C | TYPE-C-31-M-12 | C165948 | USB_C_Receptacle_HRO_TYPE-C-31-M-12 | through-hole |
| J5 | 1 | RCJ-041 | RCJ-041 | C4992759 | RCA_SameSky_RCJ-04x_Horizontal | through-hole; S/PDIF coax input (J5), black: the orange RCJ-047 (C4992210) has 0 stock. Same footprint as the outputs.; 13.0 mm tall |
| J6 | 1 | TORX1353 | TORX1353(F) | - | Toshiba_TORX170_TORX173_TORX193_TORX194 | hand-solder: Toslink receiver, through-hole on the rear edge: JLCPCB / LCSC stock none (TORX1353 C17452741, TORX173, Cliff FCR684205R/206R/208R, PLR135, DLR1150 all 0); buy from Digi-Key / Mouser; Land pattern: KiCad OptoDevice:Toshiba_TORX170_TORX173_TORX193_TORX194. Wired 1 VOUT, 2 GND, 3 VCC (3.3 V through 10R + 10uF), 4 NC, 5/6 support pins to GND: check the chosen receiver's pin 4 and supply range against its datasheet before ordering. 3D: hardware/gen_models.py box.; 9.6 mm tall |
| J7, J10 | 2 | RCJ-043 | RCJ-043 | C4992825 | RCA_SameSky_RCJ-04x_Horizontal | through-hole; RCA out L (J7) and R (J10), white. The red RCJ-042 (C22359751 / C4991949) is the intended right-channel part but has 0 stock: same footprint, swap when it is back. Land pattern and 3D model from docs/datasheets/rcj-04.pdf: hardware/lib/fpga_dac.pretty/RCA_SameSky_RCJ-04x_Horizontal, gen_models.py.; 13.0 mm tall |
| J8, J9 | 2 | NC3MAH-0 | NC3MAH-0 | - | Jack_XLR_Neutrik_NC3MAH-0_Horizontal | hand-solder: through-hole XLR, not stocked by JLCPCB: buy from Neutrik distributors; 21.0 mm tall |
| J11 | 1 | NMJ6HCD2 | NMJ6HCD2 | C368502 | Jack_6.35mm_Neutrik_NMJ6HCD2_FrontEdge | through-hole; 6.35 mm stereo headphone jack, front edge (J11). Land pattern from docs/datasheets/nmj6hcd2.pdf; normalling contacts unused.; 15.7 mm tall |
| J12 | 1 | SJ-43514 | SJ-43514 | C20182909 | Jack_3.5mm_SameSky_SJ-43514_Horizontal | through-hole; 3.5 mm 4-pole headset jack, CTIA (tip L, ring 1 R, ring 2 ground, sleeve mic), front edge (J12). Land pattern from docs/datasheets/sj-43514.pdf. A 3-pole headphone plug grounds the mic contact: plain headphones work.; 5.0 mm tall |
| J13 | 1 | NCJ6FI-H | NCJ6FI-H | C368484 | Jack_XLR-6.35mm_Neutrik_NCJ6FI-H_FrontEdge | through-hole; XLR / 6.35 mm combo for the studio microphone, front edge (J13). Land pattern drawn from docs/datasheets/ncj6fi-h.pdf (gen_audio_io.py), cross-checked against KiCad's NCJ6FI-H footprint. Phantom power also reaches the 6.35 mm T / R contacts: switch it off before plugging a line or instrument cable.; 30.0 mm tall |
| PS1, PS2 | 2 | B1215S-2WR3 | B1215S-2WR3 | C5369480 | Converter_DCDC_Murata_MEE3SxxxxSC_THT | through-hole; Isolated 12 V -> 15 V, 2 W SIP-4 (pinout 1 -Vin, 2 +Vin, 3 0V, 4 +Vout). Two of them make +-15 V raw. Footprint: Murata MEE3S (same pins; the module body is 19.5 x 7 mm, longer than the footprint's outline).; 10.0 mm tall |
| U8 | 1 | iCE40UP5K-SG48I | ICE40UP5K-SG48I | - | QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm_Vias | hand-solder: consigned: JLCPCB lists it (C2678152) with 0 stock; buy from Digi-Key/Mouser and solder by hot air (QFN-48, 0.5 mm) or send it as a consigned part; Chosen over the ECP5: 5280 LUTs, 8 DSP MACs and 1 Mbit SPRAM fit interpolation + 5th-order modulator + S/PDIF FIFO, QFN-48 routes on 4 layers. The in-stock ECP5-25F (C1550762) is caBGA-256 and KiCad has no symbol for it. |


Order: tallest last. Through-hole connectors go in from the top side, soldered from the bottom; check the footprint's pin 1 against the pinout drawings in the datasheet.

## 4. Not populated

*Nothing marked DNP in the BOM or `parts.toml`.*

## 5. Connector positions

| Ref | Value | Footprint | Side | X (mm) | Y (mm) | Rotation | Pins |
|---|---|---|---|---|---|---|---|
| J1 | 12V DC | Connector_BarrelJack:BarrelJack_Horizontal | top | 14 | 15 | -90 | 3 |
| J2 | PROG | Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical | top | 5 | 62 | 0 | 10 |
| J3 | USB-C | Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12 | top | 26 | 4 | 180 | 17 |
| J4 | XSYS2 | Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD | top | 42.25 | 18 | -90 | 10 |
| J5 | RCJ-041 | fpga_dac:RCA_SameSky_RCJ-04x_Horizontal | top | 39 | 0.5 | 0 | 2 |
| J6 | TORX1353 | OptoDevice:Toshiba_TORX170_TORX173_TORX193_TORX194 | top | 50 | 10.4 | 0 | 6 |
| J7 | RCJ-043 | fpga_dac:RCA_SameSky_RCJ-04x_Horizontal | top | 68 | 0.5 | 0 | 2 |
| J8 | NC3MAH-0 | Connector_Audio:Jack_XLR_Neutrik_NC3MAH-0_Horizontal | top | 106 | 20.6 | 180 | 4 |
| J9 | NC3MAH-0 | Connector_Audio:Jack_XLR_Neutrik_NC3MAH-0_Horizontal | top | 136 | 20.6 | 180 | 4 |
| J10 | RCJ-043 | fpga_dac:RCA_SameSky_RCJ-04x_Horizontal | top | 80 | 0.5 | 0 | 2 |
| J11 | NMJ6HCD2 | fpga_dac:Jack_6.35mm_Neutrik_NMJ6HCD2_FrontEdge | top | 90 | 120 | 0 | 6 |
| J12 | SJ-43514 | fpga_dac:Jack_3.5mm_SameSky_SJ-43514_Horizontal | top | 74 | 117.1 | 0 | 4 |
| J13 | NCJ6FI-H | fpga_dac:Jack_XLR-6.35mm_Neutrik_NCJ6FI-H_FrontEdge | top | 22.5 | 120 | 0 | 7 |

## 6. Into the enclosure

*No enclosure: run the mech step.*

## 7. Inspection before power

- Compare the board with the renders in `02_assembly/renders/`: every polarised part (diodes, LEDs, ICs, electrolytics) the right way round.
- Solder bridges on the fine-pitch parts; connector pins wetted on the bottom side.
- Measure the rails at the test points before fitting the hand-soldered parts: +0V9 at TP11.1, +15V_RAW at PS1.4, +1V2 at TP7.1, +1V8 at J4.1, +1V8 at TP12.1, +3V3 at J2.1, +3V3 at TP6.1, +3V3_O44 at X1.1, +3V3_O44 at X1.4, +3V3_O48 at X2.1, +3V3_O48 at X2.4, +3V3_OPT at J6.3, +3V3_REF at TP8.1, +5V at TP5.1, +5V at U3.3, CRESET_N at J2.7, DSM_CLK at TP10.1, GND at J1.2, GND at J10.1, GND at J11.S, GND at J12.R2, GND at J13.1, GND at J13.G, GND at J13.S, GND at J2.2, GND at J3.A1, GND at J3.A12, GND at J3.B1, GND at J3.B12, GND at J3.SH, GND at J3.SH, GND at J3.SH, GND at J3.SH, GND at J4.3, GND at J4.5, GND at J4.7, GND at J4.9, GND at J5.1, GND at J6.2, GND at J6.5, GND at J6.6, GND at J7.1, GND at J8.1, GND at J8.G, GND at J9.1, GND at J9.G, GND at PS1.1, GND at PS1.3, GND at PS2.1, GND at PS2.4, GND at TP2.1, GND at U29.65, GND at U29.65, GND at U29.65, GND at U29.65, GND at U29.65, GND at U29.65, GND at U29.65, GND at U29.65, GND at U29.65, GND at U29.65, GND at U29.65, GND at U29.65, GND at U3.2, GND at U33.21, GND at U33.21, GND at U33.21, GND at U8.49, GND at U8.49, GND at U8.49, GND at U8.49, GND at U8.49, GND at U8.49, GND at U8.49, GND at U8.49, GND at U8.49, GND at X1.2, GND at X2.2, MCLK at TP9.1, UART_RX at J2.10, UART_TX at J2.9, USB_CC1 at J3.A5, USB_CC2 at J3.B5, USB_DN at J3.A7, USB_DN at J3.B7, USB_DP at J3.A6, USB_DP at J3.B6, VBUS at J3.A4, VBUS at J3.A9, VBUS at J3.B4, VBUS at J3.B9, VIN at PS1.2, VIN at PS2.2, VIN at TP1.1, VIN at U3.1, VIN_RAW at J1.1, XU_TCK at J4.4, XU_TDI at J4.8, XU_TDO at J4.6, XU_TMS at J4.2.
- DSP-1: No DAC chip: conversion by the FPGA's 5th-order (or higher) 1-bit delta-sigma modulator at 128 fs and a 4-tap semi-digital FIR in discrete flip-flops.
- DSP-3: Output bits reclocked by flip-flops clocked from the master oscillator (MCLK/8), on their own regulated rail (+3V3_REF).
- HP-1: Headphone output on the front: 6.35 mm stereo jack and 3.5 mm 4-pole headset jack (CTIA), from the single-ended output through a TPA6120A2 on +-12 V; level set by the digital volume.
- MECH-1: 160 x 120 mm four-layer board (JLC04161H-7628), four M3 holes; inputs and line outputs on the rear edge; buttons, headphone jacks, microphone combo jack and its switches on the front edge.
