"""This product's configuration of the shared schematic library, npi.sch (~/.local/share/product-studio/npi/sch/lib.py).

The generators import this module (`from sch_lib import Design, R, C, LED`); the library itself is shared by every
product. R(), C() and LED() place the common two-pin parts with this product's default footprints; any keyword of
Sheet.place() passes through, footprint= included (it overrides the default).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NPI_HOME = os.environ.get("NPI_HOME") or os.path.expanduser("~/.local/share/product-studio")
if NPI_HOME not in sys.path:
    sys.path.insert(0, NPI_HOME)

import npi.sch as _npi  # noqa: E402

_npi.configure(project="fpga_dac", company="FPGA DAC", generator="hardware/gen_sch.py", paper="A3",
               lib="fpga_dac", lib_dir=os.path.join(HERE, "lib"), lib_descr="FPGA DAC parts KiCad lacks",
               power={"GND": "power:GND", "+3V3": "power:+3V3", "+5V": "power:+5V", "+1V2": "power:+1V2",
                      "VIN": "power:VCC"})

from npi.sch import *  # noqa: E402,F401,F403
from npi.sch import CONFIG, POWER_SYMBOLS, _find  # noqa: E402,F401

FP_R = "Resistor_SMD:R_0603_1608Metric"
FP_C = "Capacitor_SMD:C_0603_1608Metric"
FP_C_BULK = "Capacitor_SMD:C_0805_2012Metric"  # values in uF
FP_LED = "LED_SMD:LED_0603_1608Metric"


def _two_pin(name, s, lib_id, prefix, value, args, kw, pins, footprint):
    """args: (net1, net2), or (x, y, net1, net2) to place at a position."""
    if len(args) not in (2, 4):
        raise TypeError(f"{name}(s, value, net1, net2, **place_options), or {name}(s, value, x, y, net1, net2, ...)")
    kw.setdefault("footprint", footprint)
    nets = {pins[0]: args[-2], pins[1]: args[-1]}
    return s.place(lib_id, prefix, value, *args[:-2], nets, **kw)


def R(s, value, *args, **kw):
    """A resistor between two nets: R(s, "10k", "SDA", "+3V3"); R(s, "10k", x, y, "SDA", "+3V3") places it."""
    return _two_pin("R", s, "Device:R", "R", value, args, kw, ("1", "2"), FP_R)


def C(s, value, *args, **kw):
    """A capacitor between two nets: C(s, "100nF", "+3V3", "GND"); uF values get the 0805 footprint."""
    return _two_pin("C", s, "Device:C", "C", value, args, kw, ("1", "2"), FP_C_BULK if value.endswith("uF") else FP_C)


def LED(s, value, *args, **kw):
    """An LED, anode net first: LED(s, "green", "LED_A", "GND")."""
    return _two_pin("LED", s, "Device:LED", "D", value, args, kw, ("A", "K"), FP_LED)
