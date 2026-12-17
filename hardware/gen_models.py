"""STEP models for the parts KiCad's 3D library lacks, as unions of boxes (one B-rep solid per box), in
lib/fpga_dac.3dshapes/. gen_pcb.py runs write_all() and points the footprints at them.

Coordinates are the footprint's (mm, x right, y down, z up from the board); STEP wants y up, so y is negated.
- NC3MAH-0 (Neutrik XLR male, horizontal): body from the footprint courtyard (rear housing, the 26 mm flange, the
  22 mm nose), flange 31 mm tall (Neutrik A-series panel flange 26 x 31 mm).
- B1215S-2WR3 (isolated DC/DC, SIP-4): 19.5 x 7.0 x 10.0 mm (LCSC C5369480), centred along the pin row, on the
  courtyard's side of the pins, 0.5 mm stand-off, pins 0.5 mm square x 3.5 mm.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "lib", "fpga_dac.3dshapes")

MODELS = {
    "Neutrik_NC3MAH-0_box": [            # (x0, y0, z0, x1, y1, z1)
        (-5.4, -1.5, 0.0, 13.0, 11.3, 21.0),    # rear housing
        (-9.1, 11.3, 0.0, 16.4, 13.8, 31.0),    # panel flange
        (-7.3, 13.8, 4.5, 14.9, 20.6, 26.5),    # nose
    ],
    "RCA_SameSky_RCJ-04x_box": [         # docs/datasheets/rcj-04.pdf: housing 10 x 10 x 13 on 1.5 mm feet, sleeve
        (-5.0, 0.0, 1.5, 5.0, 10.0, 13.0),      # housing                     dia 8.3 x 9.4 on an axis 8.0 up
        (-5.0, 0.0, 0.0, -3.5, 10.0, 1.5),      # feet (outer edges of the 10.3 / 6.7 layout)
        (3.5, 0.0, 0.0, 5.0, 10.0, 1.5),
        (-2.93, -9.4, 5.07, 2.93, 0.0, 10.93),  # sleeve: dia 8.3 as its inscribed square + the cross below
        (-4.15, -9.4, 6.33, 4.15, 0.0, 9.67),
        (-1.0, 3.5, -2.5, 1.0, 4.5, 1.5),       # terminal 1 (sleeve), 2 x 1 blade
        (-0.5, 7.25, -2.4, 0.5, 9.75, 1.5),     # terminal 2 (signal)
    ],
    "Toslink_RX_TORX17x_box": [          # body on the TORX17x footprint's fab outline, 9.6 mm tall, port at -y
        (-2.69, -8.6, 0.0, 10.31, 5.7, 9.6),     # body
        (1.81, -9.85, 1.6, 5.81, -8.6, 8.4),     # optical port collar
    ] + [(2.54 * i - 0.25, -0.25, -3.0, 2.54 * i + 0.25, 0.25, 0.0) for i in range(4)],
    "B1215S-2WR3_SIP4_box": [
        (-1.2, -5.94, 0.5, 5.8, 13.56, 10.5),    # body
    ] + [(-0.25, 2.54 * i - 0.25, -3.0, 0.25, 2.54 * i + 0.25, 0.5) for i in range(4)],
    # front-edge jacks (gen_audio_io.py footprints: origin on the axis, plug from +y)
    "Jack_3.5mm_SJ-43514_box": [         # sj-43514.pdf: housing 9.3 wide, 14.0 long, 5.0 tall; 6.0 bushing
        (-4.8, -10.5, 0.0, 4.5, 3.0, 5.0),
        (-2.12, 3.0, 0.38, 2.12, 3.5, 4.62),
    ],
    "Jack_6.35mm_NMJ6HCD2_box": [        # nmj6hcd2.pdf: 18.2 wide, 23.53 deep behind the panel, axis 8.14 up;
        (-9.1, -23.53, 0.0, 9.1, 0.0, 15.67),   # threaded nose 5.79 through the panel (A/F 11 nut)
        (-4.0, 0.0, 4.14, 4.0, 5.79, 12.14),
    ],
    "SW_SPDT_Shouhan_MSK12C02_box": [    # KiCad's footprint fab outline (body 6.7 x 2.8, slider 1.3 x 1.45 at +y),
        (-3.35, -1.4, 0.0, 3.35, 1.4, 1.4),     # body 1.4 mm tall (LCSC C431540)
        (0.15, 1.4, 0.3, 1.45, 2.85, 1.1),      # slider
    ],
    "Jack_XLR-6.35mm_NCJ6FI-H_box": [    # ncj6fi-h.pdf: 23.4 body behind a 27 x 30 front flange, axis 15 up
        (-11.7, -25.4, 3.3, 11.7, -1.5, 26.7),
        (-13.5, -1.5, 0.0, 13.5, 0.0, 30.0),
    ],
}


def _step(name, boxes):
    ents, n = [], [0]

    def e(s):
        n[0] += 1
        ents.append(f"#{n[0]}={s};")
        return f"#{n[0]}"

    def pt(p):
        return e(f"CARTESIAN_POINT('',({p[0]:.4f},{-p[1]:.4f},{p[2]:.4f}))")

    def dr(v):
        return e(f"DIRECTION('',({v[0]:.1f},{-v[1]:.1f},{v[2]:.1f}))")

    ctx = e("APPLICATION_CONTEXT('automotive design')")
    e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{ctx})")
    pc = e(f"PRODUCT_CONTEXT('',{ctx},'mechanical')")
    prod = e(f"PRODUCT('{name}','{name}','',({pc}))")
    pdf = e(f"PRODUCT_DEFINITION_FORMATION('','',{prod})")
    pdc = e(f"PRODUCT_DEFINITION_CONTEXT('part definition',{ctx},'design')")
    pd = e(f"PRODUCT_DEFINITION('design','',{pdf},{pdc})")
    pds = e(f"PRODUCT_DEFINITION_SHAPE('','',{pd})")
    lu = e("(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))")
    au = e("(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))")
    su = e("(NAMED_UNIT(*)SI_UNIT($,.STERADIAN.)SOLID_ANGLE_UNIT())")
    unc = e(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-07),{lu},'distance_accuracy_value','')")
    gctx = e(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3)GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({unc}))"
             f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({lu},{au},{su}))REPRESENTATION_CONTEXT('',''))")
    origin = e(f"AXIS2_PLACEMENT_3D('',{pt((0, 0, 0))},{dr((0, 0, 1))},{dr((1, 0, 0))})")
    # faces: corner index = x + 2y + 4z, loops counter-clockwise seen from outside (y as in the footprint, which the
    # y flip mirrors: the loops are reversed below to keep the normals outward in STEP's right-handed frame)
    faces = [((0, 2, 3, 1), (0, 0, -1)), ((4, 5, 7, 6), (0, 0, 1)), ((0, 1, 5, 4), (0, -1, 0)),
             ((2, 6, 7, 3), (0, 1, 0)), ((0, 4, 6, 2), (-1, 0, 0)), ((1, 3, 7, 5), (1, 0, 0))]
    breps = []
    for (x0, y0, z0, x1, y1, z1) in boxes:
        c = [(x1 if i & 1 else x0, y1 if i & 2 else y0, z1 if i & 4 else z0) for i in range(8)]
        cp = [pt(p) for p in c]
        vx = [e(f"VERTEX_POINT('',{p})") for p in cp]
        edges = {}

        def edge(a, b):
            k = (min(a, b), max(a, b))
            if k not in edges:
                d = tuple(c[k[1]][i] - c[k[0]][i] for i in range(3))
                ln = max(abs(v) for v in d)
                u = tuple(v / ln for v in d)
                line = e(f"LINE('',{cp[k[0]]},{e(f'VECTOR({chr(39)}{chr(39)},{dr(u)},{ln:.4f})')})")
                edges[k] = e(f"EDGE_CURVE('',{vx[k[0]]},{vx[k[1]]},{line},.T.)")
            return edges[k], ".T." if a < b else ".F."

        fl = []
        for loop, nrm in faces:
            loop = tuple(reversed(loop))                  # y mirrored -> reverse the winding
            oes = []
            for i in range(4):
                a, b = loop[i], loop[(i + 1) % 4]
                ec, sense = edge(a, b)
                oes.append(e(f"ORIENTED_EDGE('',*,*,{ec},{sense})"))
            el = e(f"EDGE_LOOP('',({','.join(oes)}))")
            fb = e(f"FACE_OUTER_BOUND('',{el},.T.)")
            ref = (0, 1, 0) if nrm[0] else (1, 0, 0)
            plane = e(f"PLANE('',{e(f'AXIS2_PLACEMENT_3D({chr(39)}{chr(39)},{cp[loop[0]]},{dr(nrm)},{dr(ref)})')})")
            fl.append(e(f"ADVANCED_FACE('',({fb}),{plane},.T.)"))
        shell = e(f"CLOSED_SHELL('',({','.join(fl)}))")
        breps.append(e(f"MANIFOLD_SOLID_BREP('',{shell})"))
    rep = e(f"ADVANCED_BREP_SHAPE_REPRESENTATION('',({origin},{','.join(breps)}),{gctx})")
    e(f"SHAPE_DEFINITION_REPRESENTATION({pds},{rep})")
    head = ("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('" + name + "'),'2;1');\n"
            "FILE_NAME('" + name + ".step','2026-12-14T00:00:00',(''),(''),'gen_models.py','','');\n"
            "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n")
    return head + "\n".join(ents) + "\nENDSEC;\nEND-ISO-10303-21;\n"


def write_all():
    os.makedirs(DIR, exist_ok=True)
    out = {}
    for name, boxes in MODELS.items():
        path = os.path.join(DIR, name + ".step")
        with open(path, "w") as f:
            f.write(_step(name, boxes))
        out[name] = path
    return out


if __name__ == "__main__":
    print(write_all())
