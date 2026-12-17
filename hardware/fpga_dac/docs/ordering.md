# FPGA DAC: ordering guide

Board rev A · JLCPCB (Standard FR-4, multilayer) · profile `jlcpcb-4l` read 2026-10-14 · generated 2026-12-17

Every setting the quote form asks for, from the board, the manufacturer profile and the cost estimate. The *source* column says where a value came from: `board` and `cost` are measured, `profile` is the manufacturer's default for this service, `step` was set in studio.toml, `default` is the usual order option and worth a second look.

## Settings

| Setting | Value | Source |
|---|---|---|
| Layers | 4 | board |
| Dimensions (mm) | 160 x 120 | board |
| PCB thickness (mm) | 1.6 | board |
| Base material | FR-4 | profile |
| Surface finish | HASL (lead-free) | cost |
| Outer copper weight (oz) | 1 | profile |
| Inner copper weight (oz) | 0.5 | profile |
| Solder mask colour | green | profile |
| Silkscreen colour | white | profile |
| Via covering | Tented | default |
| Impedance control / stackup | Yes: JLC04161H-7628 | profile |
| Min track / space (mm) | 0.09 / 0.09, board minimum 0.15 mm; DFM high = 0 | profile |
| Min hole size (mm) | 0.15, board minimum 0.3 mm | profile |
| Delivery format | Single PCB (no panel) | default |
| Mark on PCB (order number) | Specify a location (free): the fab's order number goes where the board's silkscreen says, else remove it | default |
| Gold fingers / castellated holes | No | default |
| Assembly | JLCPCB: top side, 425 placed parts (1339 SMT joints, 84 THT joints) | cost |

## Quantities

| Boards | PCB | Assembly | Parts | Total | Per board |
|---|---|---|---|---|---|
| 1 | $36.84 | $185.87 | $103.27 | $325.98 | **$325.98** |
| 10 | $48.67 | $247.07 | $881.90 | $1,177.64 | **$117.76** |
| 100 | $240.04 | $629.07 | $7,073.55 | $7,942.66 | **$79.43** |

USD before shipping and tax, from the cost step (prices read 2026-10-14). The first quantity is the prototype run.

## Files

| What | Path | Where it goes |
|---|---|---|
| Gerbers and drill files (one zip) | `release/rev-A/01_fabrication/fpga_dac_gerbers.zip` | PCB quote: 'Add gerber file' |
| Assembly BOM (JLCPCB columns) | `release/rev-A/02_assembly/jlc_bom.csv` | Assembly: 'Add BOM file' |
| Pick-and-place (CPL) with rotation corrections | `release/rev-A/02_assembly/jlc_cpl.csv` | Assembly: 'Add CPL file' |
| Hand-solder list (not uploaded: parts you place yourself) | `release/rev-A/02_assembly/hand_solder.csv` | print it |
| Renders (compare with the fab's assembly preview) | `release/rev-A/02_assembly/renders/` | no |

The release step writes these into `release/rev-A/`; before a release they are in the build's `fab/` folder under the same names.

## Checklist

- [ ] **DRC green**: the drc step passed: 0 errors, 0 unconnected, 0 parity mismatches
- [ ] **DFM high = 0**: the dfm step against this manufacturer's profile reports no High finding (Medium ones reviewed or waived with a note)
- [ ] **DFA stock checked**: the dfa step found every assembled part in stock at the order quantity; extended parts accepted or swapped
- [ ] **CPL rotations reviewed**: every polarised part (diodes, LEDs, ICs, connectors) checked on the fab's assembly preview against renders/
- [ ] **Hand-solder list printed**: hand_solder.csv and the parts for it ordered (through-hole connectors, parts the fab does not stock)
- [ ] **Release package built**: release/rev-X/ exists, MANIFEST.sha256 verifies, the zip is what you upload
- [ ] **Quantities match**: the quantity on the quote matches [product] quantities for this phase (the first is the prototype run)

## After ordering

1. Save the quote (PDF or screenshot) and the order number next to the package: release/rev-X/01_fabrication/.
2. Answer the fab's engineering questions from the DFM report (studio/dfm.json): most are about silkscreen over pads, tented vias and missing fiducials, and the report says what was waived and why.
3. Record the order as an ECO note when a setting differed from this guide (python3 -m npi.release eco), so the next revision's guide starts from what was really built.
4. While the boards are in production: print the hand-solder list, prepare the bring-up plan from studio/testpoints.csv, and set every requirement with verify = "test" to be measured at bring-up.
5. On arrival: compare one bare board with the renders, measure the rails at the test points before fitting the hand-soldered parts, then fill in requirements.toml's measured values.

`quote.json` next to this file holds the same settings as one flat object (`form`), the quantities and the estimate, for a browser helper that fills the quote form.
