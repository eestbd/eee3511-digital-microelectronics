# Step 2 approved plan — group-level Brent-Kung prefix

Parent selected actual Step1 `s1_07_p0p75`: 0.75 ns / 1333.333333333333 MHz / 2189 um^2, setup +0.00884443, hold +0.0837823; 0.70 ns complete but setup FAIL 39. Frozen manifests parent Step0 453/453 and Step1 986/986 checked before edit.

Measured evidence: selected Step1 global DONE op_r[0] -> Result[3], 26 comb arcs, logic 0.575012 ns, wire 0.012400 ns; 12 connected NAND2_X4 serial arcs total 0.169765 ns. CALC q_prev -> R[29] +0.019173 ns (slack gap only 10.329ps), 23 comb arcs, logic .585457/wire .003050 ns. At 0.80 ns the actual worst global path is CALC. A local-only optimization risks a bottleneck swap. At static unchanged clock/skew, to reach 0.70 ns we need approx 41.156ps extra global DONE and 30.827ps CALC timing improvement; not a P&R prediction.

## Structure comparison (symbolic group P/G graph, not mapped counts)

| W | Actual groups N | Serial group chain (group combine dependency) | BK prefix merges / max active merge depth | KS prefix merges / max active merge depth |
|---|---:|---:|---:|---:|
|32|8|sequential up to 8 carry steps|11 / 4|17 / 3|
|41|11 (10 full + 1-bit)|sequential up to 11 carry steps|15 / 5|29 / 4|

BK: upsweep on pair/doubling boundaries, downsweep fill missing prefixes, truncate to actual N; fewer logical merge nodes and connections, one more dependency depth than KS for these widths. KS full dense prefixes shorter depth but 17/29 vs 11/15 predicted prefix merges and more routing/fanout-area pressure. These are explicitly derived graph operation counts, ignoring final carry-in combining and local P/G/sum; actual synthesis may restructure. Select sparse **Brent-Kung** as first single architecture, aiming to reduce long shared group chain while limiting area/wires. Not a deliberate underperforming experiment; actual minimum PASS sought. No guaranteed fmax or area.

Only inter-block carry network in common `adder.v` changes. Keep exact existing local 4-bit group P/G and local carry expansion, actual tail width logic, interface/default W40, all 32/41/other parameter width behavior, no new registers, level index arithmetic elaboration only. Booth encoder / PP / FSM / reset / overflow saturation / external E0..E10 protocol untouched. No other structural change.

Verification plan: source diff/hash, Verilog-2005 elaboration and existing unit 28/28, same standalone CLA width suite 50724 planned across 19 widths (all tail remainders and nonpower group N), frozen common full 34045/34045 and wave31/31, actual VCD218/218. No physical flow until G4 actual PASS. Same config/SDC (only period)/environment, first 0.75ns identical parent clock, ~15% coarse if headroom then 0.05 grid fine until minimum tested complete PASS and adjacent lower actual FAIL. Target <=0.70ns, but do not early stop. At failure or <5%, retain attempt and previous parent, no unrecognized attempt used as accepted parent. Selected same-variant ODB/SDC/SPEF STA, all logs/snapshots actual, no Step3 executed.
