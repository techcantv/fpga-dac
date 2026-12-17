"""Generate the FPGA DAC board from the schematic: placement, routing with pcbroute, GND pours, DRC.

    PYTHONPATH=~/.local/share/product-studio /usr/bin/python3 hardware/gen_pcb.py              # place + route + pours + DRC
    PYTHONPATH=~/.local/share/product-studio /usr/bin/python3 hardware/gen_pcb.py --no-route   # placement only: pours, save, DRC
    ... --work DIR                                                      # keep the DSN, SES and router log

Runs with the system Python (KiCad's pcbnew). The floorplan is configuration, in studio.toml:
- [board]: the outline. recipe = "rect" with size = [W, H] (M2.5 holes in the corners for the H parts), or a
  form factor: "pi_hat", "feather", "qwiic", "dip" (outline, holes and the header or connectors where the spec
  puts them).
- [placement.pins]: the parts that must be somewhere (connectors at the edges): ref = { x, y, rot, side }.
- [placement]: mode = "optimize" places everything else by static simulation; hot_loops, decouple and
  same_orientation are the layout rules it keeps (README: Placement).
This file keeps what is not placement: layers, net classes, router options, silkscreen, power pours.

Stackup: 4 copper layers, JLCPCB's default 1.6 mm build (JLC04161H-7628, profiles/jlcpcb-4l.toml):
  F.Cu    parts, signals
  In1.Cu  solid GND plane (the router never uses it): every signal on F.Cu has its return path right under it
  In2.Cu  power and signal routing, GND-filled where free (pour a rail here once one carries real current:
          b.finish(pours=lambda b: b.pour([(0, 0), (b.W, 0), (b.W, b.H), (0, b.H)], "In2.Cu", "+3V3",
          priority=1, thermal=True)))
  B.Cu    signals, GND fill
Back to two layers: LAYERS = 2 below, then [product] fab = "jlcpcb-2l" and the DFM step's profile = "jlcpcb-2l" in
studio.toml (the DFM and docs steps also follow the board's layer count on their own).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sch_lib  # noqa: E402,F401  (puts npi on the path)
from npi.pcb.build import Board  # noqa: E402

OUT = os.environ.get("PRODUCT_STUDIO_BUILD") or os.path.join(HERE, "fpga_dac")
LAYERS = 4                                                      # 2: a two-layer board (no plane, GND pours only)
PLANE = ("In1.Cu", "GND") if LAYERS >= 4 else None

b = Board(OUT, "fpga_dac", layers=LAYERS, plane=PLANE,           # size and outline: [board] in studio.toml
          stackup="JLC04161H-7628" if LAYERS == 4 else None,     # JLCPCB's default 4-layer 1.6 mm stackup
          # Default clearance 0.18 mm: the FPGA's QFN-48 pads are 0.177 mm apart, so U8 gets a 0.17 mm local
          # clearance, which DRC applies to every track and via near it; at the stock 0.15 mm the router came closer
          netclasses={"Default": (0.15, 0.18, 0.56, 0.3),          # 0.56/0.3 via: 0.13 mm annular ring
                      "Power": (0.5, 0.2, 0.8, 0.4),               # track, clearance, via diameter, via drill
                      # logic rails and GND (< 200 mA): 0.3 mm still leaves the FPGA's 0.25 mm pads at 0.5 mm
                      # pitch; the 0.5 mm Power track could not, which left +1V2 / +3V3 / EP GND unrouted
                      # 0.2 mm: the XU316's 0.4 mm pitch pads (0.2 wide, 0.2 apart) take a 0.2 mm track at 0.2 mm
                      # clearance; 0.25 mm did not fit them (it was sized for the FPGA's VCCIO pin 33)
                      "Rail": (0.2, 0.15, 0.6, 0.3),  # 0.15 mm: USB_DP passes the XU316's +3V3 pin 30 at 0.4 mm
                                                     # pitch (a track keeps the larger class clearance to a pad)
                     
                      "Clock": (0.2, 0.25, 0.6, 0.3),              # MCLK / DSM_CLK: kept clear of neighbours
                      "Audio": (0.2, 0.2, 0.6, 0.3),               # 18-way summing nodes: 0.2 mm clearance
                      # USB 2.0 high speed, J3 -> U10 -> XU316: 90 ohm differential is wanted (XU316 datasheet 13.1).
                      # On this stackup (F.Cu 0.21 mm over the In1 GND plane) 0.25 mm tracks 0.10-0.15 mm apart give
                      # 90-99 ohm; 0.25 mm is also the widest that leaves the XU316's 0.4 mm pitch pins. F.Cu only:
                      # no vias, no stubs, over the unbroken In1 plane
                      "USB": (0.2, 0.15, 0.6, 0.3),      # 0.2 mm: room beside the XU316's 0.4 mm-pitch D+ / D- pins
                      # 48 V phantom power and the microphone lines it feeds: IPC-2221B B2 (external, uncoated)
                      # asks 0.6 mm between conductors for 31-150 V
                      "HV": (0.25, 0.6, 0.8, 0.4)},
          net_patterns={"Power": ["VIN", "VIN_RAW", "+5V", "+15V_RAW", "-15V_RAW", "+12VA", "-12VA", "VBUS"],
                        "Rail": ["+3V3", "+1V2", "+3V3_REF", "+3V3_CLK", "+3V3_O44", "+3V3_O48", "GND",
                                 "+0V9", "+1V8", "XU_PLL_AVDD", "+3V3_ADC", "ADC_LDO", "P48_VIN"],
                        "USB": ["USB_DP", "USB_DN"],
                        "HV": ["P48", "P48_RAW", "P48_SWN", "XLR_IN_H", "XLR_IN_C", "P48_LED_A"],
                        "Clock": ["MCLK", "MCLK44", "MCLK48", "MCLK_FPGA", "MCLK_DIV", "DSM_CLK", "DSM_CLK_O",
                                  "XO44", "XO48"],   # not ADC_SCKI: its 0.25 mm would exceed the PCM1863's
                                                     # 0.2 mm pad gap and force a local clearance on U35 that the
                                                     # router then undercut (DRC 0.17-0.199 mm round U35)
                        "Audio": ["DS_L*", "DS_R*", "SUM_*", "L?_T*", "R?_T*", "DIFF_*", "SK?_*", "SE_*", "HOT_*",
                                  "COLD_*", "INV_*", "RCA_*", "XLR_L_*", "XLR_R_*",
                                  # headphone amp, microphone preamp, ADC inputs
                                  "HPA_*", "HP_L", "HP_R", "MIC_H", "MIC_C", "INA_*", "PRE_OUT", "PRE_ATT", "HS_MIC",
                                  "ADC_L1*", "ADC_L2*", "ADC_R1*", "ADC_R2*", "ADC_MICBIAS", "ADC_VREF"]},
          # In2.Cu carries no tracks: it fills as a second GND plane, so B.Cu signals keep a continuous return path
          # (si.return-path); the audio nets use the outer layers only, each over a solid plane (F.Cu-only left
          # 10 FIR / summing connections unrouted; the router has no pair mode)
          route_layers=["F.Cu", "B.Cu"],
          # audio and logic rails may also use In2 (right under the In1 GND plane): two signal layers left the 18-way
          # summing nodes and the FPGA's VCC pins with an unroutable connection; the rest keep In2 as a GND fill
          class_layers={"Audio": ["F.Cu", "In2.Cu", "B.Cu"], "Rail": ["F.Cu", "In2.Cu", "B.Cu"], "USB": ["F.Cu"],
                        "HV": ["F.Cu", "In2.Cu", "B.Cu"]},   # P48 crosses the board from the boost to the combo
          fp_dirs=[os.path.join(HERE, "lib")],                      # fpga_dac.pretty: the FPGA's and XU316's QFNs
          gap=0.6,                                                # courtyard spacing: room for the QFN-48's escapes
          router_args=("-it", "250", "--patience", "80",      # the XU316 corner is dense: more rip-up rounds,
                       "--order", os.path.join(HERE, "route_order.txt")))  # and its boxed-in nets routed first
b.load(os.path.join(OUT, "fpga_dac.kicad_sch"))
# The XU316's 0.4 mm-pitch QFN-60 land pattern has 0.2 mm wide pads; the JLCPCB profile asks 0.25 mm (DFM
# dfm.smd-pad). 0.25 mm pads still leave 0.15 mm between neighbours (JLCPCB: 0.127 mm pad to pad), and the paste
# stays 0.2 mm wide (-0.025 mm a side) so the stencil does not bridge the fine pitch
import pcbnew  # noqa: E402
for _p in b.fps["U29"].Pads():
    _sz = _p.GetSize()
    if _p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and min(_sz.x, _sz.y) < pcbnew.FromMM(0.25) - 10:
        if _sz.x < _sz.y:
            _p.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.25), _sz.y))
        else:
            _p.SetSize(pcbnew.VECTOR2I(_sz.x, pcbnew.FromMM(0.25)))
        _p.SetLocalSolderPasteMargin(pcbnew.FromMM(-0.025))
b._tight_pads()                 # load() sized the local clearances before the widening: again for the 0.15 mm gaps
b.auto()                        # [board] recipe parts + [placement.pins], then the optimizer for the rest

# 3D models KiCad's library lacks: the closest library body where one matches the real part, else a generated one
import gen_models  # noqa: E402
GEN = gen_models.write_all()
KM = "${KICAD10_3DMODEL_DIR}/"
MODEL_SUBST = {
    "Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm.step": KM + "Crystal.3dshapes/Crystal_SMD_3225-4Pin_3.2x2.5mm.step",
    "SW_Push_1P1T_XKB_TS-1187A.step": KM + "Button_Switch_SMD.3dshapes/SW_SPST_TL3342.step",
    "USB_C_Receptacle_HRO_TYPE-C-31-M-12.step":
        KM + "Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step",
    "Jack_XLR_Neutrik_NC3MAH-0_Horizontal.step": GEN["Neutrik_NC3MAH-0_box"],
    "Converter_DCDC_Murata_MEE3SxxxxSC_THT.step": GEN["B1215S-2WR3_SIP4_box"],
    "Toshiba_TORX170_TORX173_TORX193_TORX194.step": GEN["Toslink_RX_TORX17x_box"],
    "RCA_SameSky_RCJ-04x_box.step": GEN["RCA_SameSky_RCJ-04x_box"],
    "Jack_3.5mm_SJ-43514_box.step": GEN["Jack_3.5mm_SJ-43514_box"],
    "Jack_6.35mm_NMJ6HCD2_box.step": GEN["Jack_6.35mm_NMJ6HCD2_box"],
    "Jack_XLR-6.35mm_NCJ6FI-H_box.step": GEN["Jack_XLR-6.35mm_NCJ6FI-H_box"],
    "SW_SPDT_Shouhan_MSK12C02.step": GEN["SW_SPDT_Shouhan_MSK12C02_box"],   # KiCad has the footprint, no model
}
for _fp in b.fps.values():
    _ms = list(_fp.Models())             # SWIG hands out copies: rebuild the list, do not edit in place
    if any(os.path.basename(_m.m_Filename) in MODEL_SUBST for _m in _ms):
        _fp.Models().clear()
        for _m in _ms:
            _m.m_Filename = MODEL_SUBST.get(os.path.basename(_m.m_Filename), _m.m_Filename)
            _fp.Models().push_back(_m)
b.hide_refs()
b.outline()
b.text("FPGA DAC rev A", 137, b.H - 2.5, 1.0)
for _label, _x in (("+20dB", 42.0), ("+40dB", 52.2), ("48V", 62.4)):   # above the front slide switches
    b.text(_label, _x - 0.6 * len(_label) / 2, b.H - 6.0, 0.8)
for _label, _x in (("L", 68), ("R", 80)):                    # behind the rear-edge RCA output jacks
    b.text(_label, _x - 0.6 * len(_label) / 2, 14.0, 1.0)


def merge_close_vias(board, min_gap_mm=0.25):
    """pcbroute can drop two same-net through vias almost on top of each other (DFM hole-to-hole: 0.127 mm between
    +1V2 holes by the FPGA). KiCad's DRC lets same-net holes touch; the fab does not. Keep one via of each such pair
    and move the other's track ends onto it: the same connection, one hole."""
    import pcbnew
    vias = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    gone, merged = set(), 0
    for i, a in enumerate(vias):
        if i in gone:
            continue
        for j in range(i + 1, len(vias)):
            c = vias[j]
            if j in gone or c.GetNetCode() != a.GetNetCode():
                continue
            pa, pc = a.GetPosition(), c.GetPosition()
            gap = (pa - pc).EuclideanNorm() - (a.GetDrillValue() + c.GetDrillValue()) / 2
            if gap >= pcbnew.FromMM(min_gap_mm):
                continue
            reach = c.GetWidth(pcbnew.F_Cu) // 2
            for t in board.GetTracks():
                if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetCode() == a.GetNetCode():
                    if (t.GetStart() - pc).EuclideanNorm() <= reach:
                        t.SetStart(pa)
                    if (t.GetEnd() - pc).EuclideanNorm() <= reach:
                        t.SetEnd(pa)
            board.Remove(c)
            gone.add(j)
            merged += 1
    # the link between the two vias is now zero length: a stub DRC reports as crossing whatever runs past the via
    for t in list(board.GetTracks()):
        if t.Type() == pcbnew.PCB_TRACE_T and t.GetStart() == t.GetEnd():
            board.Remove(t)
    print(f"vias: merged {merged} same-net pair(s) closer than {min_gap_mm} mm hole to hole", flush=True)


_argv = sys.argv[1:]
if "--no-route" not in _argv:          # route here so the vias can be cleaned before the pours and DRC
    b.route(_argv[_argv.index("--work") + 1] if "--work" in _argv else None)
    merge_close_vias(b.board)
b.finish(["--no-route"] + [a for a in _argv if a != "--no-route"])   # pours, save, tidy references, DRC
