# test/prodtest/

The production test of FPGA DAC rev A: `prodtest.py` (generated once by `npi.test.prodtest` from `test/bringup.json`,
then yours), `results.jsonl` (one line per unit tested), `label_sample.svg` (the 50 x 25 mm label layout).

    python3 prodtest.py --transport manual          # operator types the values
    python3 prodtest.py --transport serial --port /dev/ttyUSB0
    python3 prodtest.py --label fpga_dac-A-2651-0001        # the label of a unit
    python3 -m npi.test.prodtest yield results.jsonl

When the bring-up plan changes, the `prodtest` step writes `prodtest.generated.py` next to your script; merge the
new or changed tests by hand and delete it.
