# fw/

Pin maps exported from the schematic by the `pinmap` step (`npi.fw.pinmap`), plus the firmware when it lives here:
`pinmap.h` (one define per MCU pin that carries a signal, in the MCU family's idiom, and `NET_*` for every net),
`pinmap.json` (what the docs, bring-up and test steps read), and with an STM32 / ESP32 / RP2040 / nRF part also
`pinmap.ioc` (CubeMX labels) and `pinmap.overlay` (Zephyr `zephyr,user` GPIOs). Regenerated on every schematic
change: hardware and firmware never disagree on a pin.
