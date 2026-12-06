# Project #3 skeleton (booth_mac_seq)

Download the zip to your home directory on the server, unzip it there, then protect the folder first:
```
cd ~ && unzip booth_mac_skeleton.zip
chmod 700 ~/booth_mac
```

```
booth_mac/
├── rtl/                 design files (synthesized)
│   ├── booth_mac_seq.v  top module: name and ports fixed
│   ├── booth_enc.v      example interface (you may change it)
│   └── adder.v          example interface (you may change it)
├── tb/
│   └── tb_booth_mac.v   testbench skeleton: write the golden model and tests
└── orfs/seq/
    ├── config.mk        ORFS config (ABC_AREA = 1 is required)
    └── constraint.sdc   change only clk_period
```

## 1. Simulation (Icarus Verilog)
```
export PATH="$PATH:/opt/oss-cad-suite/bin"     # once (add to the END of PATH)
cd ~/booth_mac
iverilog -g2005 -Wall -o tb.vvp tb/tb_booth_mac.v rtl/*.v
vvp -n tb.vvp
```
Waveform (only when needed, the file can be large): add `-DDUMP` to iverilog, then open `tb.vcd`.

## 2. RTL -> GDS (ORFS)
Set `clk_period` in `orfs/seq/constraint.sdc`, then run with the same value in FLOW_VARIANT
(e.g. period 1.35 ns -> `clk_1.35`):
```
source /home/OpenROAD-flow-scripts/env.sh
cd ~/booth_mac/orfs/seq
nice -n 19 make --file=/home/OpenROAD-flow-scripts/flow/Makefile \
     DESIGN_CONFIG=$PWD/config.mk NUM_CORES=2 FLOW_VARIANT=clk_<period>
```
Results: `reports/nangate45/booth_mac_seq/clk_<period>/6_finish.rpt` (timing),
`results/nangate45/booth_mac_seq/clk_<period>/6_final.gds` (layout).
Use a new FLOW_VARIANT for every period (otherwise old results are overwritten).
One run uses about 100 MB: delete the folders you no longer need.
If the period is too short, the log shows thousands of `RSZ-0073` / `RSZ-0075` warnings: this is not an error, check `6_finish.rpt`.

## Rules
- No `*` in rtl/. No `+` / `-` in the datapath (use your own adders).
  Allowed: the FSM counter, and generate / for loop variables and bit-index constants (`i+1`, `2*j`).
- Do not change the top module name or ports.
- op, A, B are loaded only at a clock edge where state == IDLE and in_valid == 1.
  Inputs during CALC and DONE are ignored.
- Work in your own folder (`chmod 700 ~/booth_mac`). Never share RTL.
- If you add a new file in rtl/, put `` `timescale 1ns/1ps `` at the top (otherwise iverilog warns; the warning is harmless).
