"""Generate the KiCad schematic of FPGA DAC: a discrete stereo delta-sigma DAC (no DAC chip).

    PYTHONPATH=~/.local/share/product-studio python3 -m npi.sch.check hardware/gen_sch.py      # regenerate + netlist parity + ERC + BOM

Writes <out>/fpga_dac.kicad_pro, .kicad_sch, placement_groups.json (out = $PRODUCT_STUDIO_BUILD, set by the studio,
else hardware/fpga_dac/).

Signal chain (docs/theory.md has the numbers, gateware/ the FPGA side, sim/ the modulator model):
  USB-C (UAC2, XMOS XU316 bridge on the board) ─ I2S ─┐
  S/PDIF coax (J7) / Toslink (J8) ───────────────────────────┴─ iCE40UP5K: input select, digital volume,
      8x/16x... interpolation to 128 fs, 5th-order 1-bit delta-sigma (L+, L-, R+, R-)
  ─ 74LVC574 per channel, clocked by MCLK/8 from a 74LVC163 on the clock rail: the first flop reclocks the bit,
    the next three delay it by one modulator period (4-tap semi-digital FIR, weights 1:3:3:1 by resistors)
  ─ OPA1612: differential summing amplifier + 2-pole Sallen-Key low-pass ─ 2 Vrms single-ended (RCA, J5)
                                         └ unity buffer + unity inverter ─ 4 Vrms balanced (XLR J9 / J10)
  Every output goes through a G6K relay contact that shorts the jack to ground until the FPGA unmutes.

Clocks: 45.1584 MHz and 49.152 MHz oscillators, each on its own LP5907 that the FPGA switches (the idle one is
unpowered), OR-ed by a 74LVC1G32 on the clock rail into MCLK. The flip-flops' supply (+3V3_REF, LT3045) is the
DAC's voltage reference: nothing else is on it.

Power: 12 V barrel -> SS34 + TVS -> VIN. Two isolated 12 V -> 15 V modules make +-15 V raw, LT3045 / LT3094 make
+-12 V for the op-amps. VIN -> K7805 module -> +5 V -> AMS1117 +3V3 (logic), LP5907 +1V2 (FPGA core), LT3045
+3V3_REF (flip-flops), LP5907 +3V3_CLK (OR gate, divider) and one LP5907 per oscillator.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sch_lib import Design, R, C, LED  # noqa: E402
import gen_qfn_fp  # noqa: E402,F401  (writes lib/fpga_dac.pretty's QFN-48 with in-pad GND vias)

OUT = os.environ.get("PRODUCT_STUDIO_BUILD") or os.path.join(HERE, "fpga_dac")

# footprints
FP_0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_0603C = "Capacitor_SMD:C_0603_1608Metric"
FP_1206 = "Capacitor_SMD:C_1206_3216Metric"
FP_ELEC = "Capacitor_SMD:CP_Elec_6.3x5.4"
FP_SOT235 = "Package_TO_SOT_SMD:SOT-23-5"
FP_SOIC8 = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
FP_TSSOP20 = "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm"
FP_TSSOP16 = "Package_SO:TSSOP-16_4.4x5mm_P0.65mm"
FP_XO = "Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm"
FP_RELAY = "Relay_SMD:Relay_DPDT_Omron_G6K-2F-Y"
FP_XLR = "Connector_Audio:Jack_XLR_Neutrik_NC3MAH-0_Horizontal"
FP_TP = "TestPoint:TestPoint_Pad_D1.5mm"
FP_SW = "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A"

d = Design(OUT, "FPGA DAC")
# value -> manufacturer part number and LCSC number (JLCPCB), exported in the BOM; parts.toml adds heights and notes
d.mpn = {
    "iCE40UP5K-SG48I": "ICE40UP5K-SG48I", "W25Q32JV": "W25Q32JVSSIQ", "AMS1117-3.3": "AMS1117-3.3",
    "LP5907-3.3": "LP5907MFX-3.3/NOPB", "LP5907-1.2": "L-LP5907MFX-1.2/NOPB", "LT3045": "LT3045EMSE#TRPBF",
    "LT3094": "LT3094EMSE#TRPBF", "K7805-1000R3": "K7805-1000R3", "B1215S-2WR3": "B1215S-2WR3",
    "OPA1612": "OPA1612AIDR", "74LVC574": "SN74LVC574APWR", "74LVC163": "74LVC163PW,118",
    "74LVC1G32": "SN74LVC1G32DBVR", "74LVC1GU04": "SN74LVC1GU04DBVR", "74LVC1G14": "SN74LVC1G14DBVR",
    "45.1584MHz": "SX3M45.1584M20F30TNN", "49.152MHz": "SX3M49.152M20F30TNN", "G6K-2F-Y 12V": "G6K-2F-Y-TR DC12",
    "AO3400A": "AO3400A", "1N4148W": "1N4148W", "SS34": "SS34", "SMAJ15CA": "SMAJ15CA",
    "USBLC6-2SC6": "USBLC6-2SC6", "USB-C": "TYPE-C-31-M-12", "12V DC": "DC-005", "NC3MAH-0": "NC3MAH-0",
    "XU316-1024-QF60B": "XU316-1024-QF60B-C24", "TLV62569": "TLV62569DBVR", "LP5907-1.8": "LP5907MFX-1.8",
    "24MHz": "X322524MOB4SI", "2.2uH": "SMNR4020-2.2UH", "GZ1608D601": "GZ1608D601TF",
    "XSYS2": "HX PZ1.27-2x5P TP",
    "TPA6120A2": "TPA6120A2DWPR", "INA217": "INA217AIDWR", "PCM1863": "PCM1863DBTR", "LM3478": "LM3478MAX/NOPB",
    "AS2324": "AS2324", "AO3401A": "AO3401A", "SS110": "SS110", "100uH": "CKCS4018-100uH/M",
    "NCJ6FI-H": "NCJ6FI-H", "NMJ6HCD2": "NMJ6HCD2", "SJ-43514": "SJ-43514", "MSK12C02": "MSK12C02",
    "47uF 63V": "RV63V47M6X8", "2.2uF 100V": "FS32X225K101EGG", "6.81k 0.1%": "RT0603BRD076K81L",
}
d.lcsc = {
    # semiconductors (the FPGA is consigned: JLCPCB has no stock, see parts.toml)
    "W25Q32JV": "C179173", "AMS1117-3.3": "C6186", "LP5907-3.3": "C80670", "LP5907-1.2": "C49190431",
    "LT3045": "C666577", "LT3094": "C670494", "K7805-1000R3": "C2992391", "B1215S-2WR3": "C5369480",
    "OPA1612": "C94590", "74LVC574": "C7672", "74LVC163": "C548180", "74LVC1G32": "C10096",
    "74LVC1GU04": "C81934", "74LVC1G14": "C7835", "45.1584MHz": "C2901589", "49.152MHz": "C2901591",
    "G6K-2F-Y 12V": "C397192", "AO3400A": "C20917", "1N4148W": "C81598", "SS34": "C8678", "SMAJ15CA": "C110044",
    "USBLC6-2SC6": "C7519", "red": "C2286", "white": "C2290", "BTN": "C318884",
    # connectors
    "USB-C": "C165948", "12V DC": "C16214", "RCJ-043": "C4992825", "RCJ-041": "C4992759",
    "PROG": "C42431818", "XSYS2": "C41376037",
    # USB bridge (XMOS XU316 and its support parts)
    "XU316-1024-QF60B": "C6617472", "TLV62569": "C141836", "LP5907-1.8": "C23380872", "24MHz": "C70590",
    "2.2uH": "C135262", "GZ1608D601": "C1002", "22pF": "C1653", "20k": "C4184", "47k": "C25819",
    "220k": "C22961",
    # headphone amp, microphone preamp, ADC, phantom power
    "TPA6120A2": "C70439", "INA217": "C1849416", "PCM1863": "C529569", "LM3478": "C115907", "AS2324": "C232272",
    "AO3401A": "C15127", "SS110": "C2482", "100uH": "C5291806", "NCJ6FI-H": "C368484", "NMJ6HCD2": "C368502",
    "SJ-43514": "C20182909", "MSK12C02": "C431540", "47uF 63V": "C48971005", "2.2uF 100V": "C153036",
    "0.27R": "C2934263", "6.81k 0.1%": "C861538", "39k": "C23153", "12.4k": "C2930060", "470k": "C23178",
    "3.3k": "C22978", "22R": "C23345", "110R": "C2906985", "1.1k": "C22764", "1nF": "C1588", "22nF": "C21122",
    # resistors (0603 1 %, basic)
    "10R": "C22859", "33R": "C23140", "47R": "C23182", "75R": "C4275", "100R": "C22775", "1k": "C21190",
    "1.5k": "C22843", "2.2k": "C4190", "4.7k": "C23162", "5.1k": "C23186", "6.8k": "C23212", "10k": "C25804",
    "33k": "C4216", "82k": "C23254", "100k": "C25803", "120k": "C25808", "330k": "C23137", "1M": "C22935",
    # capacitors
    "100nF": "C14663", "1uF": "C15849", "4.7uF": "C1779", "10uF": "C15850", "22uF": "C12891", "100uF": "C4747964",
    "1.5nF C0G": "C123260", "3.3nF C0G": "C113816", "100pF": "C14858",
    "8.2nF C0G": "C541502", "6.8nF C0G": "C326913",
    "5.6k": "C23189", "3.6k": "C22980", "2.7k": "C13167", "1.8k": "C4177", "1.2k": "C22765", "270R": "C22966",
    "220R": "C22962", "560R": "C23204", "680R": "C23228", "820R": "C23253", "10nF C0G": "C527201",
    "470R": "C23179", "300R": "C23025",
}


def cap(s, value, a, b):
    fp = {"1uF": FP_0603C, "22uF": FP_1206, "1.5nF C0G": FP_0805, "3.3nF C0G": FP_0805, "8.2nF C0G": FP_0805, "10nF C0G": FP_0805,
          "6.8nF C0G": FP_0805}.get(value)
    return C(s, value, a, b, footprint=fp) if fp else C(s, value, a, b)


def decouple(s, rail, n=1, bulk=None, gnd="GND"):
    for _ in range(n):
        cap(s, "100nF", rail, gnd)
    if bulk:
        cap(s, bulk, rail, gnd)


def tp(s, name, net):
    s.place("Connector:TestPoint", "TP", name, {"1": net}, footprint=FP_TP)


# =====================================================================================================  power
s = d.sheet("power.kicad_sch", "Power: 12 V input, +-12 V analog, 5 / 3.3 / 1.2 V digital, reference and clock rails")

d.group = "pwr_in"
s.place("Connector:Barrel_Jack", "J", "12V DC", {"1": "VIN_RAW", "2": "GND"},
        footprint="Connector_BarrelJack:BarrelJack_Horizontal")
s.place("Device:D_Schottky", "D", "SS34", {"1": "VIN", "2": "VIN_RAW"}, footprint="Diode_SMD:D_SMA")
s.place("Device:D_TVS", "D", "SMAJ15CA", {"1": "VIN", "2": "GND"}, footprint="Diode_SMD:D_SMA")
s.place("Device:C_Polarized", "C", "100uF", {"1": "VIN", "2": "GND"}, footprint=FP_ELEC)
cap(s, "22uF", "VIN", "GND")
tp(s, "VIN", "VIN")
tp(s, "GND", "GND")

d.group = "pwr_analog"
# two isolated 12 V -> 15 V modules: the first one's 0 V on GND gives +15 V, the second one's +Vout on GND gives -15 V
s.place("fpga_dac:DCDC_ISO_SIP4", "PS", "B1215S-2WR3", {"1": "GND", "2": "VIN", "3": "GND", "4": "+15V_RAW"})
s.place("fpga_dac:DCDC_ISO_SIP4", "PS", "B1215S-2WR3", {"1": "GND", "2": "VIN", "3": "-15V_RAW", "4": "GND"})
cap(s, "10uF", "VIN", "GND")
cap(s, "10uF", "VIN", "GND")
cap(s, "10uF", "+15V_RAW", "GND")
cap(s, "10uF", "GND", "-15V_RAW")
s.place("Device:C_Polarized", "C", "100uF", {"1": "+15V_RAW", "2": "GND"}, footprint=FP_ELEC)
s.place("Device:C_Polarized", "C", "100uF", {"1": "GND", "2": "-15V_RAW"}, footprint=FP_ELEC)
# +12 V analog: LT3045, Vout = 100 uA x 120k; PG at 85 % (330k / 10k onto the 300 mV PGFB threshold)
s.place("Regulator_Linear:LT3045xMSE", "U", "LT3045",
        {"IN": "+15V_RAW", "EN/UV": "+15V_RAW", "PG": "ANA_PG", "ILIM": "GND", "PGFB": "PGFB_P12",
         "SET": "SET_P12", "GND": "GND", "OUTS": "+12VA", "OUT": "+12VA"})
R(s, "120k", "SET_P12", "GND")
cap(s, "4.7uF", "SET_P12", "GND")
R(s, "330k", "+12VA", "PGFB_P12")
R(s, "10k", "PGFB_P12", "GND")
cap(s, "10uF", "+12VA", "GND")
cap(s, "10uF", "+12VA", "GND")
# -12 V analog: LT3094, Vout = -100 uA x 120k
s.place("Regulator_Linear:LT3094xMSE", "U", "LT3094",
        {"IN": "-15V_RAW", "EN/UV": "-15V_RAW", "PG": None, "ILIM": "GND", "PGFB": "PGFB_N12", "VIOC": None,
         "SET": "SET_N12", "GND": "GND", "OUTS": "-12VA", "OUT": "-12VA"})
R(s, "120k", "SET_N12", "GND")
cap(s, "4.7uF", "GND", "SET_N12")
R(s, "330k", "-12VA", "PGFB_N12")
R(s, "10k", "PGFB_N12", "GND")
cap(s, "10uF", "GND", "-12VA")
cap(s, "10uF", "GND", "-12VA")
tp(s, "+12VA", "+12VA")
tp(s, "-12VA", "-12VA")

d.group = "pwr_digital"
s.place("Converter_DCDC:R-78E5.0-1.0", "U", "K7805-1000R3", {"IN": "VIN", "GND": "GND", "OUT": "+5V"})
cap(s, "10uF", "VIN", "GND")
cap(s, "22uF", "+5V", "GND")
s.place("Regulator_Linear:AMS1117-3.3", "U", "AMS1117-3.3", {"VI": "+5V", "GND": "GND", "VO": "+3V3"},
        footprint="Package_TO_SOT_SMD:SOT-223-3_TabPin2")
cap(s, "10uF", "+5V", "GND")
cap(s, "22uF", "+3V3", "GND")
s.place("Regulator_Linear:LP5907MFX-1.2", "U", "LP5907-1.2", {"IN": "+3V3", "GND": "GND", "EN": "+3V3", "OUT": "+1V2"})
cap(s, "1uF", "+3V3", "GND")
cap(s, "10uF", "+1V2", "GND")
R(s, "1k", "+5V", "PWR_LED_A")
LED(s, "red", "PWR_LED_A", "GND")
tp(s, "+5V", "+5V")
tp(s, "+3V3", "+3V3")
tp(s, "+1V2", "+1V2")

d.group = "pwr_ref"
# +3V3_REF: the flip-flops' supply sets the output level, so it gets the quietest regulator on the board
s.place("Regulator_Linear:LT3045xMSE", "U", "LT3045",
        {"IN": "+5V", "EN/UV": "+5V", "PG": "ANA_PG", "ILIM": "GND", "PGFB": "PGFB_REF", "SET": "SET_REF",
         "GND": "GND", "OUTS": "+3V3_REF", "OUT": "+3V3_REF"})
R(s, "33k", "SET_REF", "GND")
cap(s, "4.7uF", "SET_REF", "GND")
R(s, "82k", "+3V3_REF", "PGFB_REF")
R(s, "10k", "PGFB_REF", "GND")
cap(s, "10uF", "+5V", "GND")
cap(s, "10uF", "+3V3_REF", "GND")
cap(s, "10uF", "+3V3_REF", "GND")
R(s, "10k", "ANA_PG", "+3V3")
tp(s, "3V3_REF", "+3V3_REF")
# +3V3_CLK: OR gate and divider
s.place("Regulator_Linear:LP5907MFX-3.3", "U", "LP5907-3.3", {"IN": "+5V", "GND": "GND", "EN": "+5V", "OUT": "+3V3_CLK"})
cap(s, "1uF", "+5V", "GND")
cap(s, "10uF", "+3V3_CLK", "GND")

# =====================================================================================================  FPGA + inputs
s = d.sheet("fpga.kicad_sch", "FPGA, configuration flash, inputs (USB bridge, S/PDIF), controls")

d.group = "fpga"
FPGA = {
    # power
    "VCC": "+1V2", "VCCPLL": "VCCPLL", "VCCIO_0": "+3V3", "VCCIO_2": "+3V3", "SPI_VCCIO1": "+3V3",
    "VPP_2V5": "+3V3", "GND": "GND", "CDONE": "CDONE", "~{CRESET}": "CRESET_N",
    # configuration flash
    "IOB_32a_SPI_SO": "FLASH_MOSI", "IOB_34a_SPI_SCK": "FLASH_SCK", "IOB_35b_SPI_SS": "FLASH_SS",
    "IOB_33b_SPI_SI": "FLASH_MISO",
    # clock and reclocking (right side)
    "IOT_46b_G0": "MCLK_FPGA", "IOT_44b": "DIV_CLR_N", "IOT_48b": "OSC44_EN", "IOT_42b": "OSC48_EN",
    "IOT_43a": "DS_LP", "IOT_41a": "DS_LN", "IOT_38b": "DS_RP", "IOT_39a": "DS_RN", "IOT_36b": "MUTE_N",
    # USB bridge I2S + S/PDIF (top)
    "IOT_45a_G1": "I2S_BCLK", "IOT_50b": "I2S_LRCK", "IOT_51a": "I2S_DATA", "IOT_49a": "BR_MCLK",
    "IOB_3b_G6": "SPDIF_COAX", "IOB_5b": "SPDIF_OPT", "IOB_0a": "BR_FS44", "IOB_2a": "BR_MUTE",
    "IOB_4a": "ANA_PG",
    # input LEDs on the constant-current RGB pins
    "RGB0": "LED_USB_K", "RGB1": "LED_COAX_K", "RGB2": "LED_OPT_K",
    # controls and rate LEDs (left / bottom)
    "IOB_6a": "BTN_INPUT", "IOB_9b": "BTN_VUP", "IOB_8a": "BTN_VDN", "IOB_13b": "LED_44K", "IOB_16a": "LED_48K",
    "IOB_18a": "LED_X1", "IOB_20a": "LED_X2", "IOB_22a": "LED_X4", "IOB_24a": "LED_X8",
    "IOB_31b": "UART_TX", "IOB_29b": "UART_RX",
    "IOB_25b_G3": None, "IOB_23b": None, "IOT_37a": None,
}
s.place("FPGA_Lattice:ICE40UP5K-SG48ITR", "U", "iCE40UP5K-SG48I", FPGA, unit="all",
        footprint="fpga_dac:" + gen_qfn_fp.NAME)   # KiCad's land pattern + 9 EP vias to the GND plane
decouple(s, "+1V2", 2, "10uF")
R(s, "100R", "+1V2", "VCCPLL")            # PLL supply filter (Lattice TN1252)
cap(s, "1uF", "VCCPLL", "GND")
cap(s, "100nF", "VCCPLL", "GND")
decouple(s, "+3V3", 4, "10uF")
R(s, "10k", "CRESET_N", "+3V3")
R(s, "10k", "CDONE", "+3V3")

d.group = "flash"
s.place("Memory_Flash:W25Q32JVSS", "U", "W25Q32JV",
        {"~{CS}": "FLASH_SS", "DO/IO_{1}": "FLASH_MISO", "~{WP}/IO_{2}": "FLASH_WP", "GND": "GND",
         "DI/IO_{0}": "FLASH_MOSI", "CLK": "FLASH_SCK", "~{HOLD}/~{RESET}/IO_{3}": "FLASH_HOLD", "VCC": "+3V3"})
R(s, "10k", "FLASH_SS", "+3V3")
R(s, "10k", "FLASH_WP", "+3V3")
R(s, "10k", "FLASH_HOLD", "+3V3")
decouple(s, "+3V3")
# programming / debug header: an FTDI programmer (iceprog) holds CRESET low and writes the flash; UART for logs
s.place("Connector_Generic:Conn_02x05_Odd_Even", "J", "PROG",
        {"1": "+3V3", "2": "GND", "3": "FLASH_SCK", "4": "FLASH_MOSI", "5": "FLASH_MISO", "6": "FLASH_SS",
         "7": "CRESET_N", "8": "CDONE", "9": "UART_TX", "10": "UART_RX"},
        footprint="Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical")

d.group = "usb"
s.place("Connector:USB_C_Receptacle_USB2.0_16P", "J", "USB-C",
        {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS",
         "B9": "VBUS", "A5": "USB_CC1", "B5": "USB_CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN",
         "B7": "USB_DN", "A8": None, "B8": None, "SH": "GND"},
        footprint="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12")
R(s, "5.1k", "USB_CC1", "GND")
R(s, "5.1k", "USB_CC2", "GND")
s.place("Power_Protection:USBLC6-2SC6", "U", "USBLC6-2SC6",
        {"1": "USB_DP", "6": "USB_DP", "3": "USB_DN", "4": "USB_DN", "2": "GND", "5": "VBUS"})
# VBUS input capacitor: 1-10 uF (USB spec, XU316 datasheet 11.1: 2.2 uF typical keeps 1 uF under DC bias)
cap(s, "4.7uF", "VBUS", "GND")
# the USB Audio Class 2 bridge itself (XMOS XU316) is on its own sheet at the end of this file: its I2S, MCLK and
# status lines land here. MCLK/2 from the FPGA through 33R; both status lines default low while the XU316 is in
# reset or booting (its pins have weak pull-downs then): 44.1 kHz family off, and muted
R(s, "33R", "BR_MCLK", "BR_MCLK_O")
R(s, "100k", "BR_FS44", "GND")
R(s, "100k", "BR_MUTE", "GND")

d.group = "spdif"
# coax: 75 ohm termination, AC coupling, self-biased unbuffered inverter as the slicer, Schmitt trigger to clean it
# PCB-mount RCA jack on the rear edge (Same Sky RCJ-041, black: the orange RCJ-047 is out of stock)
s.place("fpga_dac:RCA_JACK", "J", "RCJ-041", {"2": "SPDIF_COAX_IN", "1": "GND"}, ref="J5")
R(s, "75R", "SPDIF_COAX_IN", "GND")
cap(s, "100nF", "SPDIF_COAX_IN", "SPDIF_AC")
s.place("74xGxx:74AHC1GU04", "U", "74LVC1GU04", {"2": "SPDIF_AC", "4": "SPDIF_AMP", "3": "GND", "5": "+3V3"},
        footprint=FP_SOT235)
R(s, "1M", "SPDIF_AMP", "SPDIF_AC")
s.place("74xGxx:74LVC1G14", "U", "74LVC1G14", {"2": "SPDIF_AMP", "4": "SPDIF_COAX_N", "3": "GND", "5": "+3V3"},
        footprint=FP_SOT235)
R(s, "33R", "SPDIF_COAX_N", "SPDIF_COAX")
decouple(s, "+3V3", 2)
# Toslink: a 3.3 V optical receiver on the board's rear edge, Toshiba TORX17x land pattern (hand-soldered: JLCPCB
# stocks no Toslink receiver; parts.toml)
s.place("fpga_dac:TOSLINK_RX", "J", "TORX1353", {"1": "SPDIF_OPT_IN", "2": "GND", "3": "+3V3_OPT", "4": None,
                                                 "5": "GND", "6": "GND"}, ref="J6")
R(s, "10R", "+3V3", "+3V3_OPT")
cap(s, "10uF", "+3V3_OPT", "GND")
R(s, "47R", "SPDIF_OPT_IN", "SPDIF_OPT")

d.group = "ui"
for btn in ("BTN_INPUT", "BTN_VUP", "BTN_VDN"):
    s.place("Switch:SW_Push", "SW", "BTN", {"1": btn, "2": "GND"}, footprint=FP_SW)
    R(s, "10k", btn, "+3V3")
for led in ("LED_44K", "LED_48K", "LED_X1", "LED_X2", "LED_X4", "LED_X8"):
    R(s, "1k", led, led + "_A")
    LED(s, "white", led + "_A", "GND")
for led in ("LED_USB", "LED_COAX", "LED_OPT"):       # RGB pins sink current: LED from +3V3 into the pin
    R(s, "1k", "+3V3", led + "_A")
    LED(s, "red", led + "_A", led + "_K")

# =====================================================================================================  clocks + reclocking
s = d.sheet("clock.kicad_sch", "Master clocks, MCLK/8 divider, reclocking flip-flops and the FIR taps")

d.group = "clock"
for fam, freq in (("44", "45.1584MHz"), ("48", "49.152MHz")):
    rail = "+3V3_O" + fam
    s.place("Regulator_Linear:LP5907MFX-3.3", "U", "LP5907-3.3",
            {"IN": "+5V", "GND": "GND", "EN": "OSC" + fam + "_EN", "OUT": rail})
    cap(s, "1uF", "+5V", "GND")
    cap(s, "1uF", rail, "GND")
    R(s, "100k", "OSC" + fam + "_EN", "GND")             # oscillators off until the FPGA picks one
    s.place("Oscillator:ASE-xxxMHz", "X", freq, {"EN": rail, "GND": "GND", "OUT": "XO" + fam, "Vdd": rail},
            footprint=FP_XO)
    cap(s, "100nF", rail, "GND")
    R(s, "33R", "XO" + fam, "MCLK" + fam)
    R(s, "10k", "MCLK" + fam, "GND")                     # the unpowered oscillator's input sits low
s.place("74xGxx:74LVC1G32", "U", "74LVC1G32", {"1": "MCLK44", "2": "MCLK48", "3": "GND", "4": "MCLK", "5": "+3V3_CLK"},
        footprint=FP_SOT235)
decouple(s, "+3V3_CLK")
R(s, "33R", "MCLK", "MCLK_FPGA")
R(s, "10R", "MCLK", "MCLK_DIV")
tp(s, "MCLK", "MCLK")
# MCLK / 4 = 256 fs (12.288 / 11.2896 MHz), twice the modulator rate: each bit is followed by a zero half-period
# (return-to-zero), so every 1 has exactly one rising and one falling edge and the flops' rise / fall asymmetry stays
# linear. Synchronous counter, cleared by the FPGA to align its phase.
s.place("74xx:74LS163", "U", "74LVC163",
        {"~{MR}": "DIV_CLR_N", "CP": "MCLK_DIV", "D0": "GND", "D1": "GND", "D2": "GND", "D3": "GND",
         "CEP": "+3V3_CLK", "CET": "+3V3_CLK", "~{PE}": "+3V3_CLK", "GND": "GND", "VCC": "+3V3_CLK",
         "Q0": None, "Q1": "DSM_CLK_O", "Q2": None, "Q3": None, "TC": None},   # MCLK/4: return-to-zero half-periods
        footprint=FP_TSSOP16)
decouple(s, "+3V3_CLK")
R(s, "10R", "DSM_CLK_O", "DSM_CLK")
tp(s, "DSM_CLK", "DSM_CLK")

d.group = "reclock"
# 16-tap semi-digital FIR per leg: a 16-flop shift register clocked by DSM_CLK, each output into the summing node
# through its weight resistor. Four 74LVC574 per channel; chip c holds taps 4c..4c+3 of the + leg (Q0..Q3) and the
# same taps of the - leg (Q4..Q7), so each +/- pair of flops shares one die (rise / fall matching: sim/dac_sim.py).
# Weights ~ triangle 1..8..1 (two 8-tap boxcars: nulls at multiples of fs/8), from basic 0603 values. Must match
# FIR_R in sim/dac_sim.py.
FIR_R = ("5.1k", "2.7k", "1.8k", "1.2k", "1k", "820R", "680R", "560R",
         "560R", "680R", "820R", "1k", "1.2k", "1.8k", "2.7k", "5.1k")     # Rth 67 ohm per leg (noise)
for ch in ("L", "R"):
    for c in range(4):
        nets = {"OE": "GND", "Cp": "DSM_CLK", "GND": "GND", "VCC": "+3V3_REF"}
        for half, ph in ((0, "P"), (4, "N")):
            for i in range(4):
                k = 4 * c + i
                nets[f"D{half + i}"] = f"DS_{ch}{ph}_R" if k == 0 else f"{ch}{ph}_T{k - 1}"
                nets[f"Q{half + i}"] = f"{ch}{ph}_T{k}"
        s.place("74xx:74HCT574", "U", "74LVC574", nets, footprint=FP_TSSOP20)
        decouple(s, "+3V3_REF", 1)
    cap(s, "10uF", "+3V3_REF", "GND")
    for ph in ("P", "N"):
        R(s, "33R", f"DS_{ch}{ph}", f"DS_{ch}{ph}_R")
        for k, val in enumerate(FIR_R):
            R(s, val, f"{ch}{ph}_T{k}", f"SUM_{ch}{ph}")

# =====================================================================================================  analog out
s = d.sheet("analog.kicad_sch", "Output stages: difference amplifier, Sallen-Key low-pass, balanced drivers, mute")

for ch in ("L", "R"):
    d.group = "analog_" + ch.lower()
    # A: difference amplifier, gain 270R / 145R (the 16-tap network's Thevenin resistance), pole at 72 kHz
    #    out = (P - N) x 1.86: 2.2 Vrms at the gateware's full scale (modulation index 0.5); low impedances for
    #    noise (sim/dac_sim.py stage_noise)
    # B: unity-gain Sallen-Key, 470R / 470R, 6.8 nF / 3.3 nF: 71.5 kHz, Q 0.72
    s.place("Amplifier_Operational:OPA1612AxD", "U", "OPA1612",
            {"1": f"DIFF_{ch}", "2": f"SUM_{ch}N", "3": f"SUM_{ch}P",
             "5": f"SK2_{ch}", "6": f"SE_{ch}", "7": f"SE_{ch}",
             "4": "-12VA", "8": "+12VA"}, unit="all", footprint=FP_SOIC8)
    R(s, "220R", f"DIFF_{ch}", f"SUM_{ch}N")
    cap(s, "10nF C0G", f"DIFF_{ch}", f"SUM_{ch}N")
    R(s, "220R", f"SUM_{ch}P", "GND")
    cap(s, "10nF C0G", f"SUM_{ch}P", "GND")
    R(s, "470R", f"DIFF_{ch}", f"SK1_{ch}")
    R(s, "470R", f"SK1_{ch}", f"SK2_{ch}")
    cap(s, "6.8nF C0G", f"SK1_{ch}", f"SE_{ch}")
    cap(s, "3.3nF C0G", f"SK2_{ch}", "GND")
    # C: unity buffer -> XLR pin 2 (hot); D: unity inverter -> XLR pin 3 (cold)
    s.place("Amplifier_Operational:OPA1612AxD", "U", "OPA1612",
            {"1": f"HOT_{ch}", "2": f"HOT_{ch}", "3": f"SE_{ch}",
             "5": "GND", "6": f"INV_{ch}", "7": f"COLD_{ch}",
             "4": "-12VA", "8": "+12VA"}, unit="all", footprint=FP_SOIC8)
    R(s, "300R", f"SE_{ch}", f"INV_{ch}")
    R(s, "300R", f"INV_{ch}", f"COLD_{ch}")
    cap(s, "100pF", f"INV_{ch}", f"COLD_{ch}")
    for _ in range(2):
        decouple(s, "+12VA")
        cap(s, "100nF", "GND", "-12VA")
    cap(s, "10uF", "+12VA", "GND")
    cap(s, "10uF", "GND", "-12VA")
    # build-out resistors
    R(s, "47R", f"SE_{ch}", f"SE_{ch}_O")
    R(s, "47R", f"HOT_{ch}", f"HOT_{ch}_O")
    R(s, "47R", f"COLD_{ch}", f"COLD_{ch}_O")

d.group = "mute"
# de-energized (muted, also with the power off): the jack side shorts to ground through the NC contact
s.place("Relay:Omron_G6K-2", "K", "G6K-2F-Y 12V",
        {"11": "RCA_L", "12": "GND", "14": "SE_L_O", "21": "RCA_R", "22": "GND", "24": "SE_R_O",
         "A1": "VIN", "A2": "RLY_DRV"}, footprint=FP_RELAY)
for ch in ("L", "R"):
    s.place("Relay:Omron_G6K-2", "K", "G6K-2F-Y 12V",
            {"11": f"XLR_{ch}_HOT", "12": "GND", "14": f"HOT_{ch}_O", "21": f"XLR_{ch}_COLD", "22": "GND",
             "24": f"COLD_{ch}_O", "A1": "VIN", "A2": "RLY_DRV"}, footprint=FP_RELAY)
s.place("Device:D", "D", "1N4148W", {"1": "VIN", "2": "RLY_DRV"}, footprint="Diode_SMD:D_SOD-123")
s.place("Transistor_FET:Q_NMOS_GSD", "Q", "AO3400A", {"G": "MUTE_G", "S": "GND", "D": "RLY_DRV"},
        footprint="Package_TO_SOT_SMD:SOT-23")
R(s, "100R", "MUTE_N", "MUTE_G")
R(s, "100k", "MUTE_G", "GND")

d.group = "outputs"
# single-ended outputs: two PCB-mount RCA jacks on the rear edge (Same Sky RCJ-043, white; the red RCJ-042 for
# the right channel is out of stock at JLCPCB: same footprint, swap the part when it is back; silkscreen says L / R)
s.place("fpga_dac:RCA_JACK", "J", "RCJ-043", {"2": "RCA_L", "1": "GND"}, ref="J7")
s.place("fpga_dac:RCA_JACK", "J", "RCJ-043", {"2": "RCA_R", "1": "GND"}, ref="J10")
for ch, ref in (("L", "J8"), ("R", "J9")):
    s.place("Connector_Audio:XLR3_Ground", "J", "NC3MAH-0",
            {"1": "GND", "2": f"XLR_{ch}_HOT", "3": f"XLR_{ch}_COLD", "G": "GND"}, footprint=FP_XLR, ref=ref)
    R(s, "100k", f"XLR_{ch}_HOT", "GND")
    R(s, "100k", f"XLR_{ch}_COLD", "GND")
R(s, "100k", "RCA_L", "GND")
R(s, "100k", "RCA_R", "GND")

d.group = "mech"
for i in range(4):
    s.place("Mechanical:MountingHole", "H", "M3", {}, footprint="MountingHole:MountingHole_3.2mm_M3")
for i in range(2):                     # pick-and-place references, opposite corners (studio.toml pins FID1 / FID2)
    s.place("Mechanical:Fiducial", "FID", "Fiducial", {}, footprint="Fiducial:Fiducial_1mm_Mask2mm")

# =====================================================================================================  USB bridge
# Last in the file on purpose: references are numbered in order, and the DAC core's hand placement (studio.toml)
# names U17-U28, R50-R116: nothing new may come before them.
# Everything below follows the XMOS XU316-1024-QF60B datasheet (docs/datasheets/xu316-1024-qf60b.pdf):
#   supplies (fig. 2, 13, 14.2): VDD 0.9 V (1 A capable, G.1), PLL_AVDD 0.9 V through a 600 ohm ferrite + 1 uF,
#     VDDIOB18 + USB_VDD18 1.8 V, USB_VDD33 + VDDIOL / VDDIOR / VDDIOT 3.3 V; 100 nF per supply pin, >= 8 x 100 nF on
#     VDD, >= 10 uF bulk per supply
#   reset (8, 13, G.3): separate 1.8 / 3.3 V supplies, so RST_N is held low by an RC until the 3.3 V IO is valid
#     (1.8 V comes from 3.3 V, RST_N rises ~10 ms after 1.8 V)
#   clock (7.3, fig. 10 / 11): 24 MHz crystal, 12 pF load, ESR <= 60 ohm: Rf 1M, Rd 680R, 22 pF + 22 pF
#   boot (9, 9.1, G.5): QSPI flash on X0D01 (SS), X0D04-07 (IO0-3), X0D10 (SCLK); X0D04-06 left to the internal
#     pull-downs (000 = QSPI boot), SS pulled up (fig. 16); W25Q32JV-IQ: quad enable set at the factory
#   USB (11, 11.1): self-powered device, so VBUS is sensed on a 3.3 V pin: 220k series, 330k to ground, 47k bleeder
#   JTAG (12, F.3): JTAG-only xSYS2 header, 2x5 1.27 mm: 1 VREF = VDDIOB18 1.8 V, 2 TMS, 4 TCK, 6 TDO, 8 TDI,
#     10 RST_N, odd pins GND (the JTAG pins are in the 1.8 V domain: a 1.8 V XTAG4 only)
#   pins: tile 1 (all in the 3.3 V domains) talks to the FPGA, tile 0 has the flash and the USB PHY
import gen_xu316  # noqa: E402  (writes the XU316 symbol and its QFN-60 land pattern into lib/)

s = d.sheet("usb_bridge.kicad_sch", "USB audio bridge: XMOS XU316, QSPI boot flash, 24 MHz crystal, 0.9 / 1.8 V rails")
d.group = "xmos"
XU = {n: None for n in gen_xu316.PINS.values() if n.startswith(("X0D", "X1D"))}
XU.update({
    "VDD": "+0V9", "PLL_AVDD": "XU_PLL_AVDD", "VDDIOB18": "+1V8", "USB_VDD18": "+1V8",
    "VDDIOL": "+3V3", "VDDIOR": "+3V3", "VDDIOT": "+3V3", "USB_VDD33": "+3V3", "GND": "GND",
    "XIN": "XU_XIN", "XOUT": "XU_XOUT", "RST_N": "XU_RST_N",
    "TCK": "XU_TCK", "TMS": "XU_TMS", "TDI": "XU_TDI", "TDO": "XU_TDO",
    "USB_DP": "USB_DP", "USB_DM": "USB_DN", "NC": None,
    # QSPI boot flash (fixed by the boot ROM)
    "X0D01": "XU_QSPI_CS", "X0D04": "XU_QSPI_IO0", "X0D05": "XU_QSPI_IO1", "X0D06": "XU_QSPI_IO2",
    "X0D07": "XU_QSPI_IO3", "X0D10": "XU_QSPI_CLK",
    "X0D00": "XU_VBUS_SENSE",                        # port 1A on tile 0, beside the USB PHY
    # to the FPGA, tile 1 one-bit ports: MCLK in (1A), BCLK (1B), LRCK (1C), DATA (1D, secondary PLL unused)
    "X1D00": "BR_MCLK_O", "X1D01": "I2S_BCLK", "X1D10": "I2S_LRCK", "X1D11": "I2S_DATA",
    "X1D13": "BR_FS44", "X1D22": "BR_MUTE",          # 1F, 1G: high = 44.1 kHz family, low = mute
    # recording: the PCM1863's I2S data in on tile 1 (1K, clocked by the same BCLK / LRCK the XU316 drives), its
    # I2C control on tile 0 (1L, 1M)
    "X1D34": "ADC_DOUT", "X0D35": "ADC_SCL", "X0D36": "ADC_SDA",
})
s.place("fpga_dac:XU316-1024-QF60B", "U", "XU316-1024-QF60B", XU)
for _ in range(8):                                   # VDD: at least eight 100 nF round the chip + 10 uF bulk
    cap(s, "100nF", "+0V9", "GND")
cap(s, "10uF", "+0V9", "GND")
s.place("Device:FerriteBead_Small", "FB", "GZ1608D601", {"1": "+0V9", "2": "XU_PLL_AVDD"},
        footprint="Inductor_SMD:L_0603_1608Metric")
cap(s, "1uF", "XU_PLL_AVDD", "GND")
decouple(s, "+1V8", 3, "10uF")                       # VDDIOB18 x 2, USB_VDD18
decouple(s, "+3V3", 4, "10uF")                       # VDDIOL, VDDIOR, VDDIOT, USB_VDD33
R(s, "100k", "XU_RST_N", "+1V8")                     # RST_N: 100k x 100 nF = 10 ms after the 1.8 V rail
cap(s, "100nF", "XU_RST_N", "GND")

d.group = "xmos_clk"
s.place("Device:Crystal_GND24", "Y", "24MHz", {"1": "XU_XIN", "3": "XU_XTAL", "2": "GND", "4": "GND"},
        footprint="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm")
R(s, "1M", "XU_XIN", "XU_XOUT")                      # Rf
R(s, "680R", "XU_XOUT", "XU_XTAL")                   # Rd
C(s, "22pF", "XU_XIN", "GND")
C(s, "22pF", "XU_XTAL", "GND")

d.group = "xmos_flash"
s.place("Memory_Flash:W25Q32JVSS", "U", "W25Q32JV",
        {"~{CS}": "XU_QSPI_CS", "DO/IO_{1}": "XU_QSPI_IO1", "~{WP}/IO_{2}": "XU_QSPI_IO2", "GND": "GND",
         "DI/IO_{0}": "XU_QSPI_IO0", "CLK": "XU_QSPI_CLK", "~{HOLD}/~{RESET}/IO_{3}": "XU_QSPI_IO3", "VCC": "+3V3"})
R(s, "10k", "XU_QSPI_CS", "+3V3")                    # no pulls on IO0-2: they are the boot-mode pins
decouple(s, "+3V3")

d.group = "xmos_usb"
R(s, "47k", "VBUS", "GND")                           # bleeds the VBUS capacitor when unplugged
R(s, "220k", "VBUS", "XU_VBUS_SENSE")                # 5 V -> 3.0 V on the pin, transients filtered
R(s, "330k", "XU_VBUS_SENSE", "GND")
s.place("Connector_Generic:Conn_02x05_Odd_Even", "J", "XSYS2",
        {"1": "+1V8", "2": "XU_TMS", "3": "GND", "4": "XU_TCK", "5": "GND", "6": "XU_TDO", "7": "GND",
         "8": "XU_TDI", "9": "GND", "10": "XU_RST_N"},
        footprint="Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD")
cap(s, "100nF", "+1V8", "GND")                       # the header's VREF decoupler (F.3)

d.group = "xmos_pwr"
# 0.9 V core: TLV62569 buck from +5 V, 2 A (the datasheet asks for a 1 A capable VDD supply; 300 mA typical)
# Vout = 0.6 V x (1 + 10k / 20k) = 0.9 V
s.place("Regulator_Switching:TLV62569DBV", "U", "TLV62569",
        {"EN": "+5V", "GND": "GND", "SW": "XU_SW", "VIN": "+5V", "FB": "XU_FB"})
cap(s, "10uF", "+5V", "GND")
s.place("Device:L", "L", "2.2uH", {"1": "XU_SW", "2": "+0V9"}, footprint="Inductor_SMD:L_Changjiang_FNR4020S")
cap(s, "22uF", "+0V9", "GND")
R(s, "10k", "+0V9", "XU_FB")
R(s, "20k", "XU_FB", "GND")
tp(s, "+0V9", "+0V9")
# 1.8 V: LP5907 from +3V3 (VDDIOB18 + USB_VDD18, ~45 mA), so it can never lead the 3.3 V IO
s.place("Regulator_Linear:LP5907MFX-1.8", "U", "LP5907-1.8", {"IN": "+3V3", "GND": "GND", "EN": "+3V3", "OUT": "+1V8"})
cap(s, "1uF", "+3V3", "GND")
tp(s, "+1V8", "+1V8")

# =====================================================================================================  phones + mics
# Also after everything else, for the same reason (references). Datasheets in docs/datasheets; land patterns and the
# two symbols KiCad lacks: gen_audio_io.py.
import gen_audio_io  # noqa: E402  (writes the TPA6120A2 / INA217 / jack symbols and land patterns into lib/)

s = d.sheet("phones_mics.kicad_sch", "Headphone amplifier, microphone preamp, phantom power, recording ADC")

# ---- headphone amplifier: TPA6120A2 (tpa6120a2.pdf) on +-12VA, fed from the single-ended outputs SE_L / SE_R
# Figure 14 (non-inverting, single-ended): Rs 47R into IN+, Rf 1k (TI: >= 800 ohm, typical 1k, no capacitor in the
# feedback path), Ri 3.3k to ground: gain 1 + 1k / 3.3k = 1.30, so the 2.2 Vrms line level becomes 2.86 Vrms.
# Ro 22R (TI: 10 to 100 ohm) isolates the cable: 2.66 Vrms into 300 ohm, 1.69 Vrms (89 mW) into 32 ohm, and keeps
# the +-15 V isolated modules inside their 2 W at full scale into 32 ohm. 100 nF at each of the four supply pins
# (section 11.2), thermal pad to ground.
d.group = "hp_amp"
s.place("fpga_dac:TPA6120A2", "U", "TPA6120A2",
        {"4": "HPA_L_IN", "5": "HPA_L_FB", "2": "HPA_L_OUT", "17": "HPA_R_IN", "16": "HPA_R_FB", "19": "HPA_R_OUT",
         "3": "+12VA", "18": "+12VA", "1": "-12VA", "20": "-12VA", "21": "GND",
         **{str(n): None for n in range(6, 16)}})
for ch in ("L", "R"):
    R(s, "47R", f"SE_{ch}", f"HPA_{ch}_IN")
    R(s, "1k", f"HPA_{ch}_OUT", f"HPA_{ch}_FB")
    R(s, "3.3k", f"HPA_{ch}_FB", "GND")
    R(s, "22R", f"HPA_{ch}_OUT", f"HPA_{ch}_O")
for _ in range(2):
    cap(s, "100nF", "+12VA", "GND")
    cap(s, "100nF", "GND", "-12VA")
cap(s, "10uF", "+12VA", "GND")
cap(s, "10uF", "GND", "-12VA")
# mute: a fourth G6K on the line outputs' RLY_DRV (Q1): the jacks are shorted to ground until the FPGA unmutes and
# again the moment the 12 V goes, like the RCA / XLR outputs
s.place("Relay:Omron_G6K-2", "K", "G6K-2F-Y 12V",
        {"11": "HP_L", "12": "GND", "14": "HPA_L_O", "21": "HP_R", "22": "GND", "24": "HPA_R_O",
         "A1": "VIN", "A2": "RLY_DRV"}, footprint=FP_RELAY)
# 6.35 mm stereo jack (the normalling contacts unused) and the 3.5 mm headset jack, CTIA: tip L, ring 1 R,
# ring 2 ground, sleeve microphone. A 3-pole stereo plug in it grounds the microphone contact: plain headphones work.
s.place("fpga_dac:JACK_6.35_TRS_SW", "J", "NMJ6HCD2", {"T": "HP_L", "R": "HP_R", "S": "GND", "TN": None, "RN": None,
                                                       "SN": None}, ref="J11")
s.place("Connector_Audio:AudioJack4", "J", "SJ-43514", {"T": "HP_L", "R1": "HP_R", "R2": "GND", "S": "HS_MIC"},
        footprint="fpga_dac:" + gen_audio_io.TRRS_FP, ref="J12")
R(s, "100k", "HP_L", "GND")               # the jack side never floats while the relay is open
R(s, "100k", "HP_R", "GND")

# ---- studio microphone: NCJ6FI-H combo (XLR 1 2 3 / jack T R S), INA217 (ina217.pdf figure 16) on +-12VA
d.group = "mic_pre"
s.place("Connector_Audio:NCJ6FI-H", "J", "NCJ6FI-H",
        {"1": "GND", "2": "XLR_IN_H", "3": "XLR_IN_C", "G": "GND", "T": "XLR_IN_H", "R": "XLR_IN_C", "S": "GND"},
        unit="all", footprint="fpga_dac:" + gen_audio_io.NCJ_FP, ref="J13")
R(s, "6.81k 0.1%", "P48", "XLR_IN_H")     # phantom feeds (IEC 61938 P48: 6.81k, matched)
R(s, "6.81k 0.1%", "P48", "XLR_IN_C")
s.place("Device:C_Polarized", "C", "47uF 63V", {"1": "XLR_IN_H", "2": "MIC_H"}, footprint="Capacitor_SMD:CP_Elec_6.3x7.7")
s.place("Device:C_Polarized", "C", "47uF 63V", {"1": "XLR_IN_C", "2": "MIC_C"}, footprint="Capacitor_SMD:CP_Elec_6.3x7.7")
for n in ("MIC_H", "MIC_C"):              # hot-plug / ESD clamps to the rails, bias-current paths to ground
    s.place("Device:D", "D", "1N4148W", {"1": "+12VA", "2": n}, footprint="Diode_SMD:D_SOD-123")
    s.place("Device:D", "D", "1N4148W", {"1": n, "2": "-12VA"}, footprint="Diode_SMD:D_SOD-123")
    R(s, "2.2k", n, "GND")
s.place("fpga_dac:INA217_SOL16", "U", "INA217",
        {"5": "MIC_H", "4": "MIC_C", "2": "INA_RG1", "15": "INA_RG2", "10": "GND", "13": "+12VA", "7": "-12VA",
         "11": "PRE_OUT", **{str(n): None for n in (1, 3, 6, 8, 9, 12, 14, 16)}})
cap(s, "100nF", "+12VA", "GND")
cap(s, "100nF", "GND", "-12VA")
# gain G = 1 + 10k / RG: 1.1k alone 20 dB; the +20 dB switch adds 110R in parallel (100R, 40 dB), the +40 dB switch
# 10R (9.9R, 60 dB); both 60.8 dB. Short RG loop, switches beside the jack on the front edge
R(s, "1.1k", "INA_RG1", "INA_RG2")
s.place("Switch:SW_SPDT", "SW", "MSK12C02", {"2": "INA_RG1", "1": "INA_G20", "3": None},
        footprint="Button_Switch_SMD:SW_SPDT_Shouhan_MSK12C02")
R(s, "110R", "INA_G20", "INA_RG2")
s.place("Switch:SW_SPDT", "SW", "MSK12C02", {"2": "INA_RG1", "1": "INA_G40", "3": None},
        footprint="Button_Switch_SMD:SW_SPDT_Shouhan_MSK12C02")
R(s, "10R", "INA_G40", "INA_RG2")
# to the ADC: 4.7k / 2.2k (x 0.32) so the INA217's +-10 V swing stays inside the PCM1863's input range
# (-1.7 / +5 V abs. max around its AVDD/2 bias); 6.6 Vrms at the preamp = the ADC's 2.1 Vrms full scale
R(s, "4.7k", "PRE_OUT", "PRE_ATT")
R(s, "2.2k", "PRE_ATT", "GND")

# ---- recording ADC: PCM1863 (pcm1863.pdf), I2C control (MD0 low, address pin low), I2S slave to the XU316's
# BCLK / LRCK, SCKI = MCLK/2 from the FPGA (512 fs at 48 kHz, 256 fs at 96 kHz). Single ground plane (section 12.1)
d.group = "adc"
s.place("Audio:PCM1862DBT", "U", "PCM1863",
        {"1": "ADC_L2", "2": "ADC_R2", "3": "ADC_L1", "4": "ADC_R1", "5": "ADC_MICBIAS", "6": "ADC_VREF",
         "7": "GND", "8": "+3V3_ADC", "9": None, "10": "GND", "11": "ADC_LDO", "12": "GND", "13": "+3V3",
         "14": "+3V3", "15": "ADC_SCKI", "16": "I2S_LRCK", "17": "I2S_BCLK", "18": "ADC_DOUT", "19": None,
         "20": None, "21": None, "22": None, "23": "ADC_SDA", "24": "ADC_SCL", "25": "GND", "26": "GND",
         "27": None, "28": None, "29": None, "30": None})
cap(s, "100nF", "+3V3_ADC", "GND")        # AVDD, DVDD, LDO: 0.1 uF + 10 uF each (pin table); VREF 1 uF
cap(s, "10uF", "+3V3_ADC", "GND")
cap(s, "100nF", "+3V3", "GND")
cap(s, "10uF", "+3V3", "GND")
cap(s, "100nF", "ADC_LDO", "GND")
cap(s, "10uF", "ADC_LDO", "GND")
cap(s, "1uF", "ADC_VREF", "GND")
R(s, "4.7k", "ADC_SDA", "+3V3")
R(s, "4.7k", "ADC_SCL", "+3V3")
R(s, "33R", "BR_MCLK", "ADC_SCKI")        # its own branch from the FPGA pin
# inputs (figure 61: 10 uF, 100R, 10 nF): left = headset mic (VINL1) or the preamp (VINL2), right = preamp (VINR1)
# or headset mic (VINR2): the mux picks one source on both channels or one on each
for src, pin in (("HS_MIC", "L1"), ("PRE_ATT", "L2"), ("PRE_ATT", "R1"), ("HS_MIC", "R2")):
    cap(s, "10uF", src, f"ADC_{pin}_AC")
    R(s, "100R", f"ADC_{pin}_AC", f"ADC_{pin}")
    cap(s, "10nF C0G", f"ADC_{pin}", "GND")
# headset plug-in power: MICBIAS (2.6 V) through 2.2k to the sleeve, decoupled
cap(s, "100nF", "ADC_MICBIAS", "GND")
R(s, "2.2k", "ADC_MICBIAS", "HS_MIC")
# its own quiet 3.3 V for AVDD
s.place("Regulator_Linear:LP5907MFX-3.3", "U", "LP5907-3.3", {"IN": "+5V", "GND": "GND", "EN": "+5V", "OUT": "+3V3_ADC"})
cap(s, "1uF", "+5V", "GND")

# ---- 48 V phantom: LM3478 boost (lm3478.pdf) from VIN, switched at its input, off by default
d.group = "phantom"
# the PHANTOM switch (pulled down: off unless set) turns on a P-FET in the boost's 12 V feed; off, the boost has no
# input and the 47k bleeds P48 to 0 V (a boost can only be stopped this way: with FA/SD it still passes VIN - VD)
s.place("Switch:SW_SPDT", "SW", "MSK12C02", {"2": "P48_EN", "1": "+3V3", "3": None},
        footprint="Button_Switch_SMD:SW_SPDT_Shouhan_MSK12C02")
R(s, "100k", "P48_EN", "GND")
s.place("Transistor_FET:Q_NMOS_GSD", "Q", "AO3400A", {"G": "P48_EN", "S": "GND", "D": "P48_GD"},
        footprint="Package_TO_SOT_SMD:SOT-23")
R(s, "47k", "P48_GD", "P48_G")            # gate -5.8 V on, within the AO3401's +-12 V
R(s, "47k", "P48_G", "VIN")
s.place("Transistor_FET:Q_PMOS_GSD", "Q", "AO3401A", {"G": "P48_G", "S": "VIN", "D": "P48_VIN"},
        footprint="Package_TO_SOT_SMD:SOT-23")
# boost: 12 V -> 49 V, 25 mA design load (two 6.81k feeds into a short: 14 mA). fs 400 kHz (RFA 39k, eq. 7),
# D 0.75, L 100 uH (IL 0.1 A + ripple 0.11 A), RSEN 0.27R: ISW limit 0.37 A (eq. 19) and below the eq. 21 bound
# for no external slope compensation (0.31R). Vout = 1.26 V x (1 + 470k / 12.4k) = 49.0 V. Compensation as figure 27
s.place("Regulator_Controller:LM3478MA", "U", "LM3478",
        {"1": "P48_ISEN", "2": "P48_COMP", "3": "P48_FB", "4": "GND", "5": "GND", "6": "P48_DR", "7": "P48_FA",
         "8": "P48_VIN"}, footprint="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm")
cap(s, "10uF", "P48_VIN", "GND")
cap(s, "1uF", "P48_VIN", "GND")
s.place("Device:L", "L", "100uH", {"1": "P48_VIN", "2": "P48_SWN"}, footprint="Inductor_SMD:L_Cenker_CKCS4018")
s.place("Transistor_FET:Q_NMOS_GSD", "Q", "AS2324", {"G": "P48_DR", "S": "P48_CS", "D": "P48_SWN"},
        footprint="Package_TO_SOT_SMD:SOT-23")
R(s, "0.27R", "P48_CS", "GND", footprint="Resistor_SMD:R_0805_2012Metric")
R(s, "100R", "P48_CS", "P48_ISEN")        # RC filter into ISEN (figure 23 position, 4 mV of extra slope)
cap(s, "1nF", "P48_ISEN", "GND")
s.place("Device:D_Schottky", "D", "SS110", {"1": "P48_RAW", "2": "P48_SWN"}, footprint="Diode_SMD:D_SMA")
C(s, "2.2uF 100V", "P48_RAW", "GND", footprint="Capacitor_SMD:C_1210_3225Metric")
C(s, "2.2uF 100V", "P48_RAW", "GND", footprint="Capacitor_SMD:C_1210_3225Metric")
R(s, "470k", "P48_RAW", "P48_FB")
R(s, "12.4k", "P48_FB", "GND")
cap(s, "100pF", "P48_FB", "GND")
R(s, "4.7k", "P48_COMP", "P48_CC")
cap(s, "22nF", "P48_CC", "GND")
R(s, "39k", "P48_FA", "GND")
# 100R + 47 uF: 34 Hz, ~80 dB down at 400 kHz before the feeds; 1.4 V drop at 14 mA. LED shows phantom on
R(s, "100R", "P48_RAW", "P48")
s.place("Device:C_Polarized", "C", "47uF 63V", {"1": "P48", "2": "GND"}, footprint="Capacitor_SMD:CP_Elec_6.3x7.7")
R(s, "47k", "P48", "GND")
R(s, "47k", "P48", "P48_LED_A")
LED(s, "red", "P48_LED_A", "GND")
tp(s, "P48", "P48")

d.write()

single = {n: c for n, c in d.nets().items() if len([x for x in c if not x[0].startswith("#")]) < 2}
if single:
    raise SystemExit(f"nets with a single connection: {single}")
print(f"{OUT}: {len(d.nets())} nets, {len(d.hints)} parts")
