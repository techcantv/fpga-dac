"""Write the XMOS XU316-1024-QF60B symbol (into lib/fpga_dac.kicad_sym) and land pattern (lib/fpga_dac.pretty).

gen_sch.py imports this first, like gen_qfn_fp. Everything here is from the XMOS datasheet
(docs/datasheets/xu316-1024-qf60b.pdf): pin list section 4 / figure 1, package section 15.

Package (section 15): 7 x 7 mm, 60 pins at 0.4 mm (b 0.20, L 0.40), centre ground paddle D2 = E2 = 3.60 (pad 65, VSS),
four VDD paddles D3 x E3 = 3.60 x 0.60, 0.40 from the centre paddle (61 left, 62 bottom, 63 right, 64 top, top view).
Land pattern: pins 0.20 x 0.70 (0.05 heel inside the package edge, 0.25 toe), paddles 1:1.
- Each VDD paddle sits between two VDD pins of its side (4/12, 19/27, 34/42, 49/57, all at +-1.6 mm): a 0.2 mm
  copper bridge under the mask joins each of those pins to its paddle, so the paddles are fed through the pins and
  carry no vias (paste stays whole on the 0.6 mm strips).
- Centre paddle: 12 GND vias round its edge (section 13.4 asks for many under the slug; 0.3 mm drill, 0.7 mm pad, as
  the FPGA's) and one 1.8 x 1.8 mm paste window clear of them.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "XMOS_QFN-60_7x7mm_P0.4mm_EP3.6x3.6mm_4VDD"
SYMBOL = "XU316-1024-QF60B"

PINS = {
    1: "X0D05", 2: "X0D07", 3: "X0D01", 4: "VDD", 5: "X0D10", 6: "X0D00", 7: "X0D11", 8: "VDDIOL", 9: "X1D00",
    10: "X1D01", 11: "X1D09", 12: "VDD", 13: "X1D10", 14: "X1D11", 15: "XOUT", 16: "XIN", 17: "VDDIOB18", 18: "TDI",
    19: "VDD", 20: "TDO", 21: "RST_N", 22: "PLL_AVDD", 23: "TMS", 24: "TCK", 25: "NC", 26: "VDDIOB18", 27: "VDD",
    28: "USB_DM", 29: "USB_DP", 30: "USB_VDD33", 31: "USB_VDD18", 32: "X1D13", 33: "X1D16", 34: "VDD", 35: "X1D17",
    36: "X1D18", 37: "X1D19", 38: "VDDIOR", 39: "X1D22", 40: "X0D29", 41: "X0D35", 42: "VDD", 43: "X0D36",
    44: "X0D37", 45: "X0D38", 46: "X0D40", 47: "X0D39", 48: "X0D42", 49: "VDD", 50: "X0D41", 51: "X0D43",
    52: "VDDIOT", 53: "X1D34", 54: "X0D30", 55: "X0D31", 56: "X0D32", 57: "VDD", 58: "X0D33", 59: "X0D04",
    60: "X0D06", 61: "VDD", 62: "VDD", 63: "VDD", 64: "VDD", 65: "GND",
}
POWER = {"VDD", "VDDIOL", "VDDIOR", "VDDIOT", "VDDIOB18", "PLL_AVDD", "USB_VDD33", "USB_VDD18", "GND"}
TYPES = {"XIN": "input", "XOUT": "output", "TDI": "input", "TMS": "input", "TCK": "input", "TDO": "output",
         "RST_N": "input", "NC": "no_connect"}


# ---------------------------------------------------------------------------------------------------- footprint
fp = [f'(footprint "{NAME}"', '\t(version 20240108)', '\t(generator "gen_xu316.py")', '\t(layer "F.Cu")',
      '\t(descr "XMOS QFN-60 7x7 mm 0.4 mm pitch: 3.6 mm GND paddle with 12 vias, four 3.6 x 0.6 mm VDD paddles '
      'bridged to their VDD pins (XU316-1024-QF60B datasheet section 15)")',
      '\t(tags "QFN 0.4 XMOS xcore.ai XU316 QF60")', '\t(attr smd)',
      '\t(property "Reference" "REF**" (at 0 -4.9 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
      f'\t(property "Value" "{NAME}" (at 0 4.9 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']


def line(x1, y1, x2, y2, layer, w):
    fp.append(f'\t(fp_line (start {x1:g} {y1:g}) (end {x2:g} {y2:g}) (stroke (width {w}) (type solid)) '
              f'(layer "{layer}"))')


for a, b in (((-3.5, -2.5), (-2.5, -3.5)), ((-2.5, -3.5), (3.5, -3.5)), ((3.5, -3.5), (3.5, 3.5)),
             ((3.5, 3.5), (-3.5, 3.5)), ((-3.5, 3.5), (-3.5, -2.5))):
    line(*a, *b, "F.Fab", 0.1)
for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    line(sx * 3.15, sy * 3.61, sx * 3.61, sy * 3.61, "F.SilkS", 0.12)
    if (sx, sy) != (-1, -1):
        line(sx * 3.61, sy * 3.61, sx * 3.61, sy * 3.15, "F.SilkS", 0.12)
fp.append('\t(fp_circle (center -3.9 -3.3) (end -3.75 -3.3) (stroke (width 0.3) (type solid)) (fill solid) '
          '(layer "F.SilkS"))')                        # pin 1
c = 4.15
for a, b in (((-c, -c), (c, -c)), ((c, -c), (c, c)), ((c, c), (-c, c)), ((-c, c), (-c, -c))):
    line(*a, *b, "F.CrtYd", 0.05)


def smd(num, x, y, w, h, layers='"F.Cu" "F.Paste" "F.Mask"', shape="roundrect"):
    extra = " (roundrect_rratio 0.25)" if shape == "roundrect" else ""
    fp.append(f'\t(pad "{num}" smd {shape} (at {x:g} {y:g}) (size {w:g} {h:g}) (layers {layers}){extra})')


PITCH, ROW, PL, PW = 0.4, 3.4, 0.7, 0.2               # pin pads: centre 3.05 .. 3.75 from the package centre
pos = {}
for i in range(15):
    o = -2.8 + PITCH * i
    pos[1 + i] = (-ROW, o, PL, PW)                      # left, top to bottom
    pos[16 + i] = (o, ROW, PW, PL)                      # bottom, left to right
    pos[31 + i] = (ROW, -o, PL, PW)                     # right, bottom to top
    pos[46 + i] = (-o, -ROW, PW, PL)                    # top, right to left
for n in range(1, 61):
    smd(n, *pos[n])
# VDD paddles 61 left, 62 bottom, 63 right, 64 top
PAD = {61: (-2.5, 0, 0.6, 3.6), 62: (0, 2.5, 3.6, 0.6), 63: (2.5, 0, 0.6, 3.6), 64: (0, -2.5, 3.6, 0.6)}
for n, (x, y, w, h) in PAD.items():
    smd(n, x, y, w, h, shape="rect")
# bridges (copper only, under the mask): each VDD pin to its side's paddle, from the paddle's outer edge into the pin
for n in (4, 12, 19, 27, 34, 42, 49, 57):
    x, y, w, h = pos[n]
    if w > h:                                          # left / right side: horizontal bridge 2.75 .. 3.2
        smd(n, (2.975 if x > 0 else -2.975), y, 0.45, 0.2, '"F.Cu"', "rect")
    else:
        smd(n, x, (2.975 if y > 0 else -2.975), 0.2, 0.45, '"F.Cu"', "rect")
# centre GND paddle: copper + mask, one paste window, 12 vias round the edge
smd(65, 0, 0, 3.6, 3.6, '"F.Cu" "F.Mask"', "rect")
fp.append('\t(pad "" smd roundrect (at 0 0) (size 1.8 1.8) (layers "F.Paste") (roundrect_rratio 0.1))')
vias = [(x, y) for x in (-1.35, -0.45, 0.45, 1.35) for y in (-1.35, 1.35)] + \
       [(x, y) for x in (-1.35, 1.35) for y in (-0.45, 0.45)]
for x, y in vias:
    fp.append(f'\t(pad "65" thru_hole circle (at {x:g} {y:g}) (size 0.7 0.7) (drill 0.3) (layers "*.Cu") '
              '(zone_connect 2))')
# 3-D body: KiCad ships no QFN-60 model; its QFN-56 7x7 mm 0.4 mm body has the same outline, height and pitch
fp.append('\t(model "${KICAD10_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm.step"')
fp.append('\t\t(offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
fp.append(')')
with open(os.path.join(HERE, "lib", "fpga_dac.pretty", NAME + ".kicad_mod"), "w") as f:
    f.write("\n".join(fp) + "\n")


# ---------------------------------------------------------------------------------------------------- symbol
# left: supplies, clock, reset, JTAG, USB; right: GPIO in pin order. 2.54 mm grid.
left_order = ["VDD"] * 12 + ["VDDIOL", "VDDIOR", "VDDIOT", "VDDIOB18", "VDDIOB18", "USB_VDD33", "USB_VDD18",
                             "PLL_AVDD", "XIN", "XOUT", "RST_N", "TCK", "TMS", "TDI", "TDO", "USB_DP", "USB_DM",
                             "NC", "GND"]
by_name = {}
for n, name in PINS.items():
    by_name.setdefault(name, []).append(n)
left = []
for name in dict.fromkeys(left_order):
    left += [(n, name) for n in by_name[name]]
gpio = [n for n in PINS if PINS[n].startswith(("X0D", "X1D"))]
right = [(n, PINS[n]) for n in sorted(gpio, key=lambda k: (PINS[k][1], int(PINS[k][3:])))]
rows = max(len(left), len(right))
top = (rows // 2) * 2.54
W = 12.7


def pin(n, name, x, y, ang, hidden=False):
    if name in POWER:
        typ = "power_in"
    else:
        typ = TYPES.get(name, "bidirectional")
    hide = " (hide yes)" if hidden else ""
    return (f'\t\t\t(pin {typ} line (at {x:g} {y:g} {ang}) (length 2.54){hide}\n'
            f'\t\t\t\t(name "{name}" (effects (font (size 1.27 1.27))))\n'
            f'\t\t\t\t(number "{n}" (effects (font (size 1.27 1.27)))))')


pins = []
seen = set()
for i, (n, name) in enumerate(left):
    pins.append(pin(n, name, -W - 2.54, top - 2.54 * i, 0))
for i, (n, name) in enumerate(right):
    pins.append(pin(n, name, W + 2.54, top - 2.54 * i, 180))
bottom = top - 2.54 * (rows - 1) - 2.54
sym = f'''	(symbol "{SYMBOL}"
		(pin_names (offset 1.016))
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(property "Reference" "U" (at 0 {top + 3.81:g} 0) (effects (font (size 1.27 1.27))))
		(property "Value" "{SYMBOL}" (at 0 {bottom - 1.27:g} 0) (effects (font (size 1.27 1.27))))
		(property "Footprint" "fpga_dac:{NAME}" (at 0 {bottom - 3.81:g} 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Datasheet" "docs/datasheets/xu316-1024-qf60b.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Description" "XMOS xcore.ai XU316-1024-QF60B: 16 logical cores, 1 MB RAM, USB 2.0 HS PHY, QFN-60 7x7 mm with four VDD paddles and a GND paddle" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "ki_keywords" "XMOS xcore xcore.ai XU316 USB audio" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(symbol "{SYMBOL}_0_1"
			(rectangle (start {-W:g} {top + 2.54:g}) (end {W:g} {bottom:g}) (stroke (width 0.254) (type default)) (fill (type background)))
		)
		(symbol "{SYMBOL}_1_1"
{chr(10).join(pins)}
		)
	)
'''
path = os.path.join(HERE, "lib", "fpga_dac.kicad_sym")
text = open(path).read()
text = re.sub(r'\t\(symbol "' + re.escape(SYMBOL) + r'"\n.*?\n\t\)\n', "", text, flags=re.S)
text = text.rstrip()
assert text.endswith(")")
text = text[:-1].rstrip() + "\n" + sym + ")\n"
with open(path, "w") as f:
    f.write(text)
