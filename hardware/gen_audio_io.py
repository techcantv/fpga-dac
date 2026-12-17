"""Symbols and land patterns for the headphone / microphone parts KiCad lacks, from the datasheets in docs/datasheets.

gen_sch.py imports this (like gen_xu316). Writes into lib/fpga_dac.kicad_sym and lib/fpga_dac.pretty:

TPA6120A2 (tpa6120a2.pdf, SLOS431B): DWP 20-pin PowerPAD SOIC (DWP0020B).
  Pins (section 6): 1 LVCC-, 2 LOUT, 3 LVCC+, 4 LIN+, 5 LIN-, 6-15 NC, 16 RIN-, 17 RIN+, 18 RVCC+, 19 ROUT, 20 RVCC-;
  thermal pad to ground ("Connect to ground", pad 21 here).
  Land pattern ("Example board layout" DWP0020B): pads 2.0 x 0.6 at 1.27 mm, 9.4 mm over the pad outer ends (rows at
  +-3.7), solder-mask-defined thermal pad 2.79 x 3.81. Three 0.3 mm vias down the pad's centre line to the planes,
  paste in two windows clear of them.
INA217 (ina217.pdf, SBOS247C), DW SOL-16 (figure "DW Package 16-Pin SOIC"): 1 NC, 2 RG1, 3 NC, 4 VIN-, 5 VIN+, 6 NC,
  7 V-, 8 NC, 9 NC, 10 REF, 11 VOUT, 12 NC, 13 V+, 14 NC, 15 RG2, 16 NC. Land pattern: KiCad's SOIC-16W 7.5 x 10.3.
Jacks: every land pattern drawn from the maker's PCB layout drawing, origin on the jack axis at the board's front
edge, the plug entering from +y (the footprint is placed at the front edge, y = board height, rot 0).
  SJ-43514 (sj-43514.pdf, PCB layout top view): 7 holes dia 1.10; first column (pins 1, 4 and a boss) 2.90 behind
    the PCB edge, second (pin 2, boss) 7.90 behind it, pins 3 / 5 11.0 behind it; pin 1 4.80 to one side of the
    axis, 4 and 2 4.50 to the other, 3 3.20 / 5 3.60. Pins: 1 sleeve, 2 tip, 3 ring 1, 4 ring 2 (5 = tip switch,
    not on the SJ-43514). Pads are named as the KiCad AudioJack4 symbol's pins: S, T, R1, R2.
  NMJ6HCD2 (nmj6hcd2.pdf, PCB layout component side): 6 holes dia 1.4 in two rows 16.23 apart about the axis,
    T / TN 16.7, R / RN 10.35, S / SN 4.0 behind the panel (here the board edge).
  NCJ6FI-H (ncj6fi-h.pdf, PCB layout component side): 7 holes dia 1.2 and a dia 2.1 peg, behind the panel: peg 7.0
    (4.0 left of the axis seen from above with the panel up), G 11.1 (on the axis) and S 11.1 (5.2 right),
    R 14.5 (5.2 left), XLR 1 / 3 / 2 18.4 (6.1 left, axis, 6.1 right), T 25.0 (9.2 right).
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PRETTY = os.path.join(HERE, "lib", "fpga_dac.pretty")
SYMLIB = os.path.join(HERE, "lib", "fpga_dac.kicad_sym")

TPA_FP = "TI_DWP0020B_HSOP-20-1EP_7.5x12.8mm_P1.27mm_EP2.79x3.81mm"
TRRS_FP = "Jack_3.5mm_SameSky_SJ-43514_Horizontal"
NMJ_FP = "Jack_6.35mm_Neutrik_NMJ6HCD2_FrontEdge"
NCJ_FP = "Jack_XLR-6.35mm_Neutrik_NCJ6FI-H_FrontEdge"


# ---------------------------------------------------------------------------------------------------- footprints
def footprint(name, descr, tags, attr, body):
    head = [f'(footprint "{name}"', '\t(version 20240108)', '\t(generator "gen_audio_io.py")', '\t(layer "F.Cu")',
            f'\t(descr "{descr}")', f'\t(tags "{tags}")', f'\t(attr {attr})']
    with open(os.path.join(PRETTY, name + ".kicad_mod"), "w") as f:
        f.write("\n".join(head + body + [")"]) + "\n")


def rect(x0, y0, x1, y1, layer, w):
    return (f'\t(fp_rect (start {x0:g} {y0:g}) (end {x1:g} {y1:g}) (stroke (width {w}) (type solid)) (fill none) '
            f'(layer "{layer}"))')


def line(x0, y0, x1, y1, layer, w):
    return f'\t(fp_line (start {x0:g} {y0:g}) (end {x1:g} {y1:g}) (stroke (width {w}) (type solid)) (layer "{layer}"))'


def text(kind, s, x, y, layer):
    return (f'\t(property "{kind}" "{s}" (at {x:g} {y:g} 0) (layer "{layer}") '
            '(effects (font (size 1 1) (thickness 0.15))))')


def th(num, x, y, drill, size, shape="circle"):
    return (f'\t(pad "{num}" thru_hole {shape} (at {x:g} {y:g}) (size {size:g} {size:g}) (drill {drill:g}) '
            '(layers "*.Cu" "*.Mask"))')


def npth(x, y, d):
    return f'\t(pad "" np_thru_hole circle (at {x:g} {y:g}) (size {d:g} {d:g}) (drill {d:g}) (layers "*.Cu" "*.Mask"))'


def model(path):
    return f'\t(model "{path}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'


# TPA6120A2 DWP
b = [text("Reference", "REF**", 0, -7.6, "F.SilkS"), text("Value", TPA_FP, 0, 7.6, "F.Fab"),
     rect(-3.75, -6.4, 3.75, 6.4, "F.Fab", 0.1), line(-3.75, -5.4, -2.75, -6.4, "F.Fab", 0.1),
     rect(-5.0, -6.7, 5.0, 6.7, "F.CrtYd", 0.05),
     line(-3.86, -6.51, 3.86, -6.51, "F.SilkS", 0.12), line(-3.86, 6.51, 3.86, 6.51, "F.SilkS", 0.12),
     line(-3.86, -6.51, -3.86, -6.2, "F.SilkS", 0.12), line(-3.86, -6.2, -4.9, -6.2, "F.SilkS", 0.12)]
for i in range(10):
    y = -5.715 + 1.27 * i
    b.append(f'\t(pad "{1 + i}" smd roundrect (at -3.7 {y:g}) (size 2 0.6) (layers "F.Cu" "F.Paste" "F.Mask") '
             '(roundrect_rratio 0.08))')
    b.append(f'\t(pad "{20 - i}" smd roundrect (at 3.7 {y:g}) (size 2 0.6) (layers "F.Cu" "F.Paste" "F.Mask") '
             '(roundrect_rratio 0.08))')
b.append('\t(pad "21" smd rect (at 0 0) (size 2.79 3.81) (layers "F.Cu" "F.Mask"))')
for x in (-0.95, 0.95):
    b.append(f'\t(pad "" smd rect (at {x:g} 0) (size 0.85 3.6) (layers "F.Paste"))')
for y in (-1.2, 0, 1.2):
    b.append(f'\t(pad "21" thru_hole circle (at 0 {y:g}) (size 0.7 0.7) (drill 0.3) (layers "*.Cu") (zone_connect 2))')
b.append(model("${KICAD10_3DMODEL_DIR}/Package_SO.3dshapes/SOIC-20W_7.5x12.8mm_P1.27mm.step"))
footprint(TPA_FP, "TI DWP0020B PowerPAD SOIC-20 (TPA6120A2DWP): pads and thermal pad from the datasheet's example "
          "board layout, 3 thermal vias", "TPA6120A2 DWP PowerPAD HSOP-20", "smd", b)

# SJ-43514 3.5 mm TRRS
b = [text("Reference", "REF**", 0, -13.0, "F.SilkS"), text("Value", TRRS_FP, 0, 5.2, "F.Fab"),
     rect(-4.8, -10.5, 4.5, 3.5, "F.Fab", 0.1), rect(-5.3, -11.8, 5.0, 3.8, "F.CrtYd", 0.05),
     line(-4.92, -10.62, 4.62, -10.62, "F.SilkS", 0.12),
     th("S", -4.8, 0, 1.1, 1.9), th("R2", 4.5, 0, 1.1, 1.9), th("T", 4.5, -7.9, 1.1, 1.9),
     th("R1", -3.2, -11.0, 1.1, 1.9), npth(0, 0, 1.1), npth(0, -7.9, 1.1),
     model("Jack_3.5mm_SJ-43514_box.step")]
footprint(TRRS_FP, "Same Sky SJ-43514 3.5 mm 4-conductor jack, through-hole, from docs/datasheets/sj-43514.pdf PCB "
          "layout: pins S (1 sleeve), T (2 tip), R1 (3 ring 1), R2 (4 ring 2), two 1.1 mm bosses. Origin: first "
          "pin column on the jack axis, 2.9 mm behind the board's front edge (y +2.9); plug from +y",
          "3.5mm TRRS headset jack SJ-43514 CUI", "through_hole", b)

# NMJ6HCD2 6.35 mm stereo with normalling contacts
b = [text("Reference", "REF**", 0, -25.0, "F.SilkS"), text("Value", NMJ_FP, 0, 1.6, "F.Fab"),
     rect(-9.1, -23.53, 9.1, 0, "F.Fab", 0.1), rect(-9.4, -23.8, 9.4, 0.3, "F.CrtYd", 0.05),
     line(-9.22, -23.65, 9.22, -23.65, "F.SilkS", 0.12),
     line(-9.22, -23.65, -9.22, -19.0, "F.SilkS", 0.12), line(9.22, -23.65, 9.22, -19.0, "F.SilkS", 0.12)]
for name, d in (("T", 16.7), ("R", 10.35), ("S", 4.0)):
    b.append(th(name, 8.115, -d, 1.4, 2.6))
    b.append(th(name + "N", -8.115, -d, 1.4, 2.6))
b.append(model("Jack_6.35mm_NMJ6HCD2_box.step"))
footprint(NMJ_FP, "Neutrik NMJ6HCD2 6.35 mm stereo jack, horizontal, from docs/datasheets/nmj6hcd2.pdf PCB layout "
          "(component side): T / R / S and the normalling contacts TN / RN / SN, 1.4 mm holes. Origin: jack axis "
          "at the board's front edge (the panel's rear face); plug from +y", "6.35mm jack stereo NMJ6HCD2 Neutrik",
          "through_hole", b)

# NCJ6FI-H XLR + 6.35 mm combo
b = [text("Reference", "REF**", 0, -27.5, "F.SilkS"), text("Value", NCJ_FP, 0, 1.6, "F.Fab"),
     rect(-13.5, -25.4, 13.5, 0, "F.Fab", 0.1), rect(-13.8, -26.4, 13.8, 0.3, "F.CrtYd", 0.05),
     line(-13.62, -25.52, 13.62, -25.52, "F.SilkS", 0.12),
     npth(4.0, -7.0, 2.1)]
for name, x, d in (("G", 0, 11.1), ("S", -5.2, 11.1), ("R", 5.2, 14.5), ("1", 6.1, 18.4), ("3", 0, 18.4),
                   ("2", -6.1, 18.4), ("T", -9.2, 25.0)):
    b.append(th(name, x, -d, 1.2, 2.2))
b.append(model("Jack_XLR-6.35mm_NCJ6FI-H_box.step"))
footprint(NCJ_FP, "Neutrik NCJ6FI-H XLR female / 6.35 mm stereo combo, horizontal, from docs/datasheets/ncj6fi-h.pdf "
          "PCB layout (component side): XLR 1 2 3, G, jack T R S, 1.2 mm holes, 2.1 mm peg. Origin: jack axis at "
          "the board's front edge (the panel's rear face); plug from +y", "XLR combo NCJ6FI-H Neutrik",
          "through_hole", b)


# ---------------------------------------------------------------------------------------------------- symbols
def symbol(name, ref, descr, fp, left, right, width=10.16):
    """left / right: lists of (number, name, type) top to bottom; None = a gap."""
    rows = max(len(left), len(right))
    top = (rows // 2) * 2.54
    pins = []
    for side, lst in ((-1, left), (1, right)):
        for i, p in enumerate(lst):
            if p is None:
                continue
            n, nm, typ = p
            x = side * (width + 2.54)
            pins.append(f'\t\t\t(pin {typ} line (at {x:g} {top - 2.54 * i:g} {0 if side < 0 else 180}) (length 2.54)\n'
                        f'\t\t\t\t(name "{nm}" (effects (font (size 1.27 1.27))))\n'
                        f'\t\t\t\t(number "{n}" (effects (font (size 1.27 1.27)))))')
    bottom = top - 2.54 * rows
    return f'''	(symbol "{name}"
		(pin_names (offset 1.016))
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(property "Reference" "{ref}" (at 0 {top + 3.81:g} 0) (effects (font (size 1.27 1.27))))
		(property "Value" "{name}" (at 0 {bottom - 1.27:g} 0) (effects (font (size 1.27 1.27))))
		(property "Footprint" "{fp}" (at 0 {bottom - 3.81:g} 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Description" "{descr}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(symbol "{name}_0_1"
			(rectangle (start {-width:g} {top + 2.54:g}) (end {width:g} {bottom:g}) (stroke (width 0.254) (type default)) (fill (type background)))
		)
		(symbol "{name}_1_1"
{chr(10).join(pins)}
		)
	)
'''


SYMS = {
    "TPA6120A2": symbol(
        "TPA6120A2", "U", "TI TPA6120A2 current-feedback stereo headphone amplifier, DWP PowerPAD SOIC-20 "
        "(thermal pad 21 to ground)", "fpga_dac:" + TPA_FP,
        [("4", "LIN+", "input"), ("5", "LIN-", "input"), ("2", "LOUT", "output"), None,
         ("17", "RIN+", "input"), ("16", "RIN-", "input"), ("19", "ROUT", "output"), None,
         ("21", "PAD", "power_in")] + [(str(n), "NC", "no_connect") for n in (6, 7, 8, 9, 10)],
        [("3", "LVCC+", "power_in"), ("1", "LVCC-", "power_in"), None, ("18", "RVCC+", "power_in"),
         ("20", "RVCC-", "power_in"), None] + [(str(n), "NC", "no_connect") for n in (11, 12, 13, 14, 15)]),
    "INA217_SOL16": symbol(
        "INA217_SOL16", "U", "TI INA217 low-noise instrumentation amplifier (microphone preamp), SOL-16 wide (DW)",
        "Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm",
        [("5", "VIN+", "input"), ("4", "VIN-", "input"), None, ("2", "RG1", "passive"), ("15", "RG2", "passive"),
         None, ("10", "REF", "input")] + [(str(n), "NC", "no_connect") for n in (1, 3, 6)],
        [("13", "V+", "power_in"), ("7", "V-", "power_in"), None, ("11", "VOUT", "output"), None]
        + [(str(n), "NC", "no_connect") for n in (8, 9, 12, 14, 16)]),
    "JACK_6.35_TRS_SW": symbol(
        "JACK_6.35_TRS_SW", "J", "6.35 mm stereo jack with normalling contacts (Neutrik NMJ6HCD2): T, R, S and "
        "TN / RN / SN", "fpga_dac:" + NMJ_FP,
        [("T", "T", "passive"), ("R", "R", "passive"), ("S", "S", "passive")],
        [("TN", "TN", "passive"), ("RN", "RN", "passive"), ("SN", "SN", "passive")], width=5.08),
}

text_ = open(SYMLIB).read()
for name, sym in SYMS.items():
    text_ = re.sub(r'\t\(symbol "' + re.escape(name) + r'"\n.*?\n\t\)\n', "", text_, flags=re.S)
    text_ = text_.rstrip()
    assert text_.endswith(")")
    text_ = text_[:-1].rstrip() + "\n" + sym + ")"
with open(SYMLIB, "w") as f:
    f.write(text_ + "\n")
