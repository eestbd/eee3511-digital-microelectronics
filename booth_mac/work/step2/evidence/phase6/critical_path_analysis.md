# Step 2 selected physical result -- measured routed critical-path comparison

## Evidence and scope

- Step 1: `s1_07_p0p75` @ 0.75 ns, parsed `booth_mac\work\step1\evidence\phase6\critical_path_paths.csv`; native `booth_mac\work\step1\evidence\phase6\s1_07_p0p75\6_report.json`.
  Observed 43 paths; classified splits: {'VERIFIED_REG_TO_REG': 38, 'VERIFIED_PORT_PATH_SEPARATE_ANCHOR': 5}.
- Step 2: `s2_02_p0p70` @ 0.70 ns, parsed `booth_mac\work\step2\evidence\phase6\critical_path_paths.csv`; native `booth_mac\work\step2\evidence\phase6\s2_02_p0p70\6_report.json`.
  Observed 43 paths; classified splits: {'VERIFIED_REG_TO_REG': 38, 'VERIFIED_PORT_PATH_SEPARATE_ANCHOR': 5}.

The raw trial and supplemental STA manifests and mapped pin checks must be separately retained with the path parser's execution log. Each comparison below uses a different actual selected routed variant and period; it is not a fixed-layout or same-period causal estimate. Only the native global metrics and complete sweep audit determine timing and minimum period.

## Exact global metrics (native 6_report.json)

| Metric | Step 1 | Step 2 |
|---|---|---|
| setup_ws | +0.00884443 | +0.005553 |
| hold_ws | +0.0837823 | +0.0701015 |
| setup_vio | 0 | 0 |
| hold_vio | 0 | 0 |
| setup_tns | 0 | 0 |
| hold_tns | 0 | 0 |

## Global and targeted family timing (observed, ns)

| Step | Path family | Launch -> capture | Class | Arrival | Required | Slack | Post-anchor cell | Post-anchor wire | Cell arcs |
|---|---|---|---|---|---|---|---|---|---|
| Step 1 | Global setup | op_r[0] -> Result[3] | REG_TO_REG | 0.810262 | 0.819106 | +0.008844 | 0.575012 | 0.012400 | 26 |
| Step 1 | Global hold | B[14] -> q[14] | IN_TO_REG | 0.197451 | 0.113668 | +0.083782 | 0.047326 | 0.000124 | 3 |
| Step 1 | CALC any | q_prev -> R[29] | REG_TO_REG | 0.803054 | 0.822227 | +0.019173 | 0.585457 | 0.003050 | 23 |
| Step 1 | CALC Booth | q_prev -> R[29] | REG_TO_REG | 0.803054 | 0.822227 | +0.019173 | 0.585457 | 0.003050 | 23 |
| Step 1 | CALC S | S[2] -> R[29] | REG_TO_REG | 0.740574 | 0.822227 | +0.081654 | 0.530402 | 0.002028 | 23 |
| Step 1 | CALC R feedback | R[0] -> R[29] | REG_TO_REG | 0.708289 | 0.818634 | +0.110345 | 0.472238 | 0.002289 | 22 |
| Step 1 | DONE any | op_r[0] -> Result[3] | REG_TO_REG | 0.810262 | 0.819106 | +0.008844 | 0.575012 | 0.012400 | 26 |
| Step 1 | DONE R | R[0] -> Result[34] | REG_TO_REG | 0.769508 | 0.818198 | +0.048690 | 0.531865 | 0.003882 | 29 |
| Step 1 | DONE control | op_r[0] -> Result[3] | REG_TO_REG | 0.810262 | 0.819106 | +0.008844 | 0.575012 | 0.012400 | 26 |
| Step 1 | DONE Result feedback | Result[2] -> Result[34] | REG_TO_REG | 0.735773 | 0.818198 | +0.082425 | 0.505075 | 0.003834 | 27 |
| Step 2 | Global setup | op_r[0] -> Result[9] | REG_TO_REG | 0.765994 | 0.771547 | +0.005553 | 0.507778 | 0.019863 | 21 |
| Step 2 | Global hold | B[15] -> q[15] | IN_TO_REG | 0.187517 | 0.117415 | +0.070102 | 0.047432 | 0.000084 | 3 |
| Step 2 | CALC any | q_prev -> R[31] | REG_TO_REG | 0.757989 | 0.772148 | +0.014160 | 0.520745 | 0.003114 | 24 |
| Step 2 | CALC Booth | q_prev -> R[31] | REG_TO_REG | 0.757989 | 0.772148 | +0.014160 | 0.520745 | 0.003114 | 24 |
| Step 2 | CALC S | S[4] -> R[31] | REG_TO_REG | 0.671224 | 0.772148 | +0.100924 | 0.441775 | 0.002470 | 20 |
| Step 2 | CALC R feedback | R[5] -> R[31] | REG_TO_REG | 0.629378 | 0.772148 | +0.142771 | 0.396747 | 0.002971 | 18 |
| Step 2 | DONE any | op_r[0] -> Result[9] | REG_TO_REG | 0.765994 | 0.771547 | +0.005553 | 0.507778 | 0.019863 | 21 |
| Step 2 | DONE R | R[0] -> Result[14] | REG_TO_REG | 0.713664 | 0.770839 | +0.057175 | 0.451962 | 0.020760 | 20 |
| Step 2 | DONE control | op_r[0] -> Result[9] | REG_TO_REG | 0.765994 | 0.771547 | +0.005553 | 0.507778 | 0.019863 | 21 |
| Step 2 | DONE Result feedback | Result[10] -> Result[14] | REG_TO_REG | 0.665661 | 0.770839 | +0.105179 | 0.419177 | 0.020294 | 18 |

'-' indicates no supported split/readout; it is not zero. 'No path' means the selected verified path CSV contains no row for that group. Targeted path slack does not substitute for global setup/hold PASS.

## Worst setup path breakdown

| Observed item | Step 1 | Step 2 |
|---|---|---|
| Launch | op_r[0]$_DFFE_PN0P_ | op_r[0]$_DFFE_PN0P_ |
| Capture | Result[3]$_DFFE_PN0P_ | Result[9]$_DFFE_PN0P_ |
| Path class | REG_TO_REG | REG_TO_REG |
| Launch clock component | 0.103884 | 0.105049 |
| Clock-to-Q | 0.118967 | 0.133303 |
| Input-port arrival | - | - |
| Data-path anchor | 0.222851 | 0.238352 |
| Post-anchor cell increments | 0.575012 | 0.507778 |
| Post-anchor wire increments | 0.012400 | 0.019863 |
| Arc-sum residual | -0.000001 | 0.000001 |
| Cell arcs | 26 | 21 |
| Wire arcs | 27 | 22 |
| Mapped cell types and arc counts | AOI21_X1:1 AOI21_X2:1 BUF_X8:2 INV_X1:1 INV_X4:1 NAND2_X1:2 NAND2_X4:13 NAND3_X1:1 NAND4_X4:1 OAI22_X1:1 XNOR2_X1:2 | AOI21_X1:2 BUF_X4:2 INV_X1:1 INV_X8:1 NAND2_X1:3 NAND2_X2:2 NAND2_X4:4 NAND3_X1:1 NAND3_X4:1 NAND4_X4:1 NOR2_X2:1 NOR2_X4:1 XNOR2_X1:1 |

- Step 1: post-anchor cell share 97.889% of observed cell+wire increments (not of total clock period).
- Step 2: post-anchor cell share 96.236% of observed cell+wire increments (not of total clock period).
- Observed worst path cell increment change: -11.693%.
- Observed worst path wire increment change: +60.185%.
- Observed worst path cell arc count change: -19.231%.

Input paths use their reported port arrival as the anchor; no fabricated FF launch/CQ component. Cell types are actual report arc counts, not counts of all cells in the design.

## Worst hold path breakdown

| Observed item | Step 1 | Step 2 |
|---|---|---|
| Launch | B[14] | B[15] |
| Capture | q[14]$_DFFE_PN0P_ | q[15]$_DFFE_PN0P_ |
| Path class | IN_TO_REG | IN_TO_REG |
| Launch clock component | - | - |
| Clock-to-Q | - | - |
| Input-port arrival | 0.150000 | 0.140000 |
| Data-path anchor | 0.150000 | 0.140000 |
| Post-anchor cell increments | 0.047326 | 0.047432 |
| Post-anchor wire increments | 0.000124 | 0.000084 |
| Arc-sum residual | 0.000001 | 0.000001 |
| Cell arcs | 3 | 3 |
| Wire arcs | 4 | 4 |
| Mapped cell types and arc counts | BUF_X1:1 NAND2_X1:1 OAI21_X1:1 | BUF_X1:1 NAND2_X1:1 OAI21_X1:1 |

- Step 1: post-anchor cell share 99.739% of observed cell+wire increments (not of total clock period).
- Step 2: post-anchor cell share 99.823% of observed cell+wire increments (not of total clock period).
- Observed worst path cell increment change: +0.224%.
- Observed worst path wire increment change: -32.258%.
- Observed worst path cell arc count change: +0.000%.

Input paths use their reported port arrival as the anchor; no fabricated FF launch/CQ component. Cell types are actual report arc counts, not counts of all cells in the design.

## Global near-critical setup paths: Step 1

| Rank | Launch -> capture | Class | Arrival (ns) | Required (ns) | Slack (ns) | Cell increments (ns) | Wire increments (ns) |
|---|---|---|---|---|---|---|---|
| 1 | op_r[0] -> Result[3] | REG_TO_REG | 0.810262 | 0.819106 | +0.008844 | 0.575012 | 0.012400 |
| 2 | op_r[0] -> Result[5] | REG_TO_REG | 0.810279 | 0.819414 | +0.009134 | 0.575129 | 0.012301 |
| 3 | op_r[0] -> Result[7] | REG_TO_REG | 0.809572 | 0.819496 | +0.009923 | 0.574495 | 0.012227 |
| 4 | op_r[0] -> Result[4] | REG_TO_REG | 0.808892 | 0.819679 | +0.010787 | 0.573810 | 0.012233 |
| 5 | op_r[0] -> Result[8] | REG_TO_REG | 0.808415 | 0.821441 | +0.013026 | 0.574121 | 0.011445 |

### Measured margin ordering at selected period

| Family | Worst endpoint pair | Slack (ns) | Gap vs global (ps) |
|---|---|---|---|
| DONE any | op_r[0] -> Result[3] | +0.008844 | +0.000 |
| DONE control | op_r[0] -> Result[3] | +0.008844 | +0.000 |
| CALC Booth | q_prev -> R[29] | +0.019173 | +10.329 |
| CALC any | q_prev -> R[29] | +0.019173 | +10.329 |
| DONE R | R[0] -> Result[34] | +0.048690 | +39.846 |
| CALC S | S[2] -> R[29] | +0.081654 | +72.810 |
| DONE Result feedback | Result[2] -> Result[34] | +0.082425 | +73.581 |
| CALC R feedback | R[0] -> R[29] | +0.110345 | +101.501 |

Families overlap; this ranking identifies measured slack proximity, not independent isolated block timing. Inspect the actual flattened mapped path (including decode/saturation/PP logic) before selecting a next optimization.

## Global near-critical setup paths: Step 2

| Rank | Launch -> capture | Class | Arrival (ns) | Required (ns) | Slack (ns) | Cell increments (ns) | Wire increments (ns) |
|---|---|---|---|---|---|---|---|
| 1 | op_r[0] -> Result[9] | REG_TO_REG | 0.765994 | 0.771547 | +0.005553 | 0.507778 | 0.019863 |
| 2 | op_r[0] -> Result[8] | REG_TO_REG | 0.764920 | 0.772499 | +0.007579 | 0.506579 | 0.019987 |
| 3 | op_r[0] -> Result[14] | REG_TO_REG | 0.762463 | 0.770839 | +0.008376 | 0.498758 | 0.025353 |
| 4 | op_r[0] -> Result[12] | REG_TO_REG | 0.764290 | 0.773528 | +0.009238 | 0.504691 | 0.021245 |
| 5 | op_r[0] -> Result[19] | REG_TO_REG | 0.764131 | 0.773898 | +0.009767 | 0.519532 | 0.006249 |

### Measured margin ordering at selected period

| Family | Worst endpoint pair | Slack (ns) | Gap vs global (ps) |
|---|---|---|---|
| DONE any | op_r[0] -> Result[9] | +0.005553 | +0.000 |
| DONE control | op_r[0] -> Result[9] | +0.005553 | +0.000 |
| CALC Booth | q_prev -> R[31] | +0.014160 | +8.607 |
| CALC any | q_prev -> R[31] | +0.014160 | +8.607 |
| DONE R | R[0] -> Result[14] | +0.057175 | +51.622 |
| CALC S | S[4] -> R[31] | +0.100924 | +95.371 |
| DONE Result feedback | Result[10] -> Result[14] | +0.105179 | +99.626 |
| CALC R feedback | R[5] -> R[31] | +0.142771 | +137.218 |

Families overlap; this ranking identifies measured slack proximity, not independent isolated block timing. Inspect the actual flattened mapped path (including decode/saturation/PP logic) before selecting a next optimization.

## Limits

The comparison above is numerical evidence from selected STA. An actual Step 3 recommendation must additionally inspect the measured logic sequence and netlist connections, and distinguish possible structure changes from approved ones. No Step 3 implementation, new timing run, or guaranteed improvement is implied.

## Interpretation supplement: verified selected mapped cones

The actual selected Step 2 trial passes 0.70 ns; the independently measured
next 0.65 ns trial fails setup (WS -0.0385227 ns, TNS -1.20256 ns,
39 violations), while hold is +0.0582402 ns. Timing improvement is
0.75 / 0.70 - 1 = +7.142857%; fmax by measured minimum passing grid
period is 1428.571429 MHz. Design area 2382 um^2 is +8.8168% versus
Step 1's 2189 um^2. This is a successful measured boundary, not an
ORFS interpolated minimum period.

Selected synthesis audit confirms the common adder is the only modified
RTL structure, frozen Booth encoder/top/TB/config, actual Yosys 3 source
frontends and 2 adder AST derivations and ABC area script. Mapped instances
1413 -> 1742, DFFR_X1 129 -> 129. Selected final mapped instances
3847 include filler and tap cells and are distinct from design area.
The selected trial + supplemental manifests pass (97/97 and 9/9).
The actual STA input hashes match the selected ODB, SDC, SPEF and
critical_paths.tcl. The parsed report covers 43 paths in 11 groups,
38 register-to-register and 5 separately classified input-port-to-register.

### DONE: global worst

- Selected setup path starts at op_r[0]/Q and ends at Result[9]/D.
  Its five global worst paths all start op_r[0] and end Result bits.
  Logic/wire selected worst sums are 0.507778 / 0.019863 ns (21/22 cell
  and wire pin arcs).
- Exact mapped cell identities: _2386_ inverts op_r[0]; _2388_ NAND2_X4
  combines the inverted bit with op_r[1]; place325 buffers its result.
  The actual net325 is ~(~op_r[0] & op_r[1]) = !sub_final, and it drives
  14 mapped input pins. The output increment at place325 is 0.043489 ns.
  The largest cell increment on the measured path is _2637_/ZN
  XNOR2_X1, 0.045390 ns, from net325. The source is thus concretely the
  final subtraction control, not merely a carry operand.
- Longest contiguous NAND2-family run is 3 actual connected cells,
  _2761_ -> _2768_ -> _2777_, sum 0.050169 ns. Step 1 selected actual
  run contained 12 consecutive NAND2_X4 arcs; this verifies shorter
  mapped carry-like series logic, not an isolated adder delay.
- Late place298 BUF_X4 output increment is 0.042719 ns, actual fanout
  22 and reported cap 65.28 (rounded native report).
  The net298 wire to _3202_/A2 has increment 0.013956 ns, largest
  on this measured path. 22 NAND3 inputs are connected to this net;
  forward tracing reaches 22 distinct Result D pins through 3 cell
  levels. The source is _2787_ NAND4_X4, whose fan-in includes the
  old Result sign net. Thus a late broadcast Result control persists.
  Exact identity as a particular standalone RTL saturation signal is
  not asserted.

### CALC: first potential next bottleneck

- q_prev/Q -> R[31]/D, slack +0.014160 ns, only 8.607 ps above global
  DONE. Arrival/required 0.757989/0.772148 ns, cell/wire increments
  0.520745/0.003114 ns and 24/25 cell/wire arcs.
- Actual decode _1751_/ZN yields _0993_ = q[0] XOR q_prev by the
  connected INV/NAND/NAND/INV logic; this is the Booth 'one' signal.
  Its connected fanout is 25, and path cell increment 0.033423 ns.
  Therefore this measured path includes Booth recoding and PP selection,
  not just the carry graph. Largest selected CALC cell arc is
  _1887_/ZN OR2_X1, 0.054358 ns.
- A verified sequence of 6 contiguous NAND2-family arcs remains:
  _2222_ -> _2282_ -> _2288_ -> _2338_ -> _2341_ -> _2346_,
  cumulative 0.108068 ns. The selected CALC worst path cell sum is
  larger than selected DONE despite shorter arrival/required relationship.
- DONE R feedback, CALC S and R feedback, Result feedback have larger
  measured margins; see the exact family ranking above. The five
  global hold paths have positive slack, and worst hold is B[15]
  input -> q[15] D, with separate 0.14 ns port anchor; no FF launch
  clock-to-Q is fabricated. Hold margin still requires actual checking
  after every approved Step.

### Recommendation for Step 3 (not implemented or approved)

Recommend a single structural **cycle repartition that creates a separate
final arithmetic stage from late saturation/Result selection**. The
assignment Q&A explicitly permits E0 first Booth group + CALC 7 cycles
for the remaining groups + last CALC cycle for finishing, while preserving
9T/10T protocol and existing eight CALC FSM cycles. A concrete candidate
schedule is:

- accepted E0: process Booth group 0 from accepted inputs and initialize
  the internal state; external Result unchanged.
- E1..E7 (first seven CALC cycles): process groups 1..7 serially, exactly
  one group per cycle.
- E8 (last CALC cycle): process the finished product's final 41-bit
  arithmetic, store the intermediate required by final saturation/selection.
- E9 DONE: perform saturation/select/commit, assert out_valid once.
- E10: next earliest accepted input, unchanged.

These coordinated register/phase assignment changes form one datapath
partition, not independent adder/encoder/reset optimizations; do not
combine them with another prefix or encoder architecture change. Keep
the common verified BK adder, exact top protocol, asynchronous reset
policy (including new datapath state) and official evaluation conditions.

This recommendation is based on the actual DONE decode/carry/late
broadcast chain and available officially permitted cycle. Merely
predecoding sub_final at E0 is less intrusive and could shorten the
DONE-control launch, but leaves its high-fanout final-stage logic and
nearly critical CALC. The proposed cycle partition more directly splits
the final addition and late selection dependency. It still may leave
the CALC Booth path limiting: target 0.65 ns, using a fixed-current
period-reduction diagnostic only, would require about 44.447 ps from
DONE and 35.840 ps from CALC. The current 0.65 ns trial has actual global
setup violations. E0 input-to-register first-group arithmetic and the
intermediate register/hold paths are new verification risks; CALC margin
cannot be inferred from a DONE change. There is no guarantee of the
required 5% gain (0.70/1.05 = 0.666667 ns, 0.65 ns on 0.05 ns grid).
If CALC becomes the measured limit, a later separately approved control
predecode or alternative arithmetic structure may be appropriate; do
not process additional Booth groups in parallel, and do not assume
permission to predecode a future group concurrently if it is ambiguous.
Validate all functional tests, reset states, exact acceptance/latency,
new register policy and the full actual setup/hold sweep before any
performance claim.

### Reproducible artifacts

- `critical_path_parse.log`, `critical_path_paths.csv`: selected full
  path extraction and actual native/STA/hash/pin identity cross-checks.
- `trace_selected_paths_step2.py`, `critical_path_trace.csv`,
  `critical_path_trace.log`: verified per-pin mapped connectivity and
  actual worst-arc increments of global setup/hold and CALC/DONE families.
- `audit_selected_control_cones_step2.py`,
  `critical_path_control_cones.log`: actual selected decode Boolean
  identities and observed fanout sinks/connectivity (not simulation).
- `synth_audit_selected.log`: selected source/netlist audit PASS.
- `derived/selected/critical_path_comparison.png`: measured comparison
  table, visually inspected; raw reports remain primary.
- `same_period_0p75_analysis.md`, `native_same_period_0p75_audit.log`:
  separate same-clock diagnostic, distinct from selected period analysis above.
