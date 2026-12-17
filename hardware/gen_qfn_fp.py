"""Write lib/fpga_dac.pretty/QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm_Vias.kicad_mod (gen_sch.py imports this first).

KiCad's QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm (iCE40UP5K-SG48) land pattern with 9 in-pad GND vias of 0.3 mm drill /
0.6 mm (0.15 mm annular ring, JLCPCB's minimum; KiCad's _ThermalVias variant uses 0.2 mm drills, below the board's rules),
so the exposed pad reaches the In1 GND plane without the router having to leave the package.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm_Vias"
out = [f'(footprint "{NAME}"', '\t(version 20240108)', '\t(generator "gen_qfn_fp.py")', '\t(layer "F.Cu")',
       '\t(descr "QFN-48 7x7 mm, 0.5 mm pitch, 5.6 mm exposed pad with 9 GND vias (0.3 mm drill)")',
       '\t(tags "QFN 0.5 iCE40UP5K SG48")', '\t(attr smd)',
       '\t(property "Reference" "REF**" (at 0 -4.83 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
       f'\t(property "Value" "{NAME}" (at 0 4.83 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']


def line(x1, y1, x2, y2, layer, w):
    out.append(f'\t(fp_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width {w}) (type solid)) (layer "{layer}"))')


# fab body, silk corners, courtyard
for a, b in (((-3.5, -2.5), (-2.5, -3.5)), ((-2.5, -3.5), (3.5, -3.5)), ((3.5, -3.5), (3.5, 3.5)),
             ((3.5, 3.5), (-3.5, 3.5)), ((-3.5, 3.5), (-3.5, -2.5))):
    line(*a, *b, "F.Fab", 0.1)
for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    line(sx * 3.11, sy * 3.61, sx * 3.61, sy * 3.61, "F.SilkS", 0.12)
    if (sx, sy) != (-1, -1):
        line(sx * 3.61, sy * 3.61, sx * 3.61, sy * 3.11, "F.SilkS", 0.12)
c = 4.13
for a, b in (((-c, -c), (c, -c)), ((c, -c), (c, c)), ((c, c), (-c, c)), ((-c, c), (-c, -c))):
    line(*a, *b, "F.CrtYd", 0.05)


def pad(num, x, y, w, h):
    out.append(f'\t(pad "{num}" smd roundrect (at {x:g} {y:g}) (size {w} {h}) (layers "F.Cu" "F.Paste" "F.Mask") '
               '(roundrect_rratio 0.25))')


n = 1
for i in range(12):                                     # left, top to bottom
    pad(n, -3.4375, -2.75 + 0.5 * i, 0.875, 0.25); n += 1
for i in range(12):                                     # bottom, left to right
    pad(n, -2.75 + 0.5 * i, 3.4375, 0.25, 0.875); n += 1
for i in range(12):                                     # right, bottom to top
    pad(n, 3.4375, 2.75 - 0.5 * i, 0.875, 0.25); n += 1
for i in range(12):                                     # top, right to left
    pad(n, 2.75 - 0.5 * i, -3.4375, 0.25, 0.875); n += 1
# exposed pad: copper + mask, paste in 16 windows (as KiCad's), 9 vias between them
out.append('\t(pad "49" smd rect (at 0 0) (size 5.6 5.6) (layers "F.Cu" "F.Mask"))')
for x in (-2.1, -0.7, 0.7, 2.1):
    for y in (-2.1, -0.7, 0.7, 2.1):
        out.append(f'\t(pad "" smd roundrect (at {x} {y}) (size 1.08 1.08) (layers "F.Paste") (roundrect_rratio 0.23))')
for x in (-1.4, 0, 1.4):
    for y in (-1.4, 0, 1.4):
        out.append(f'\t(pad "49" thru_hole circle (at {x:g} {y:g}) (size 0.7 0.7) (drill 0.3) (layers "*.Cu") '
                   '(zone_connect 2))')
# 3-D body: KiCad's QFN-48 7x7 mm 0.5 mm model (the exposed pad size doesn't show from outside)
out.append('\t(model "${KICAD10_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/QFN-48-1EP_7x7mm_P0.5mm_EP5.15x5.15mm.step"')
out.append('\t\t(offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
out.append(')')
path = os.path.join(HERE, "lib", "fpga_dac.pretty", NAME + ".kicad_mod")
with open(path, "w") as f:
    f.write("\n".join(out) + "\n")
