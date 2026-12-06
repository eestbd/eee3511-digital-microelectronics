# Phase 4 — Step 0 functional evidence and common TB freeze

- Official simulator: Icarus Verilog 13.0 (devel), `/opt/oss-cad-suite/bin/{iverilog,vvp}`; execution at `/home/DM26_060/booth_mac/evidence/phase4/run_01`.
- Frozen common TB: [../../tb/tb_booth_mac.v](../../tb/tb_booth_mac.v); SHA-256 `231c28316cc29d0b651ba488aea3497c5c12c5654e6206dfd202801255d6b77a`. Exact copy in [run_01/inputs/tb/tb_booth_mac.v](run_01/inputs/tb/tb_booth_mac.v). Prior work skeleton retained under `pre_phase4_inputs/`. Distributed originals untouched.
- Golden: signed 16×16 mathematical product in signed 32-bit; previous *expected* Result sign extended to 41 bits; signed 41-bit MUL/MAC/MSUB/CLR oracle with saturation to signed 40-bit. DUT internal functions, signals, adder and encoder not used by oracle or common port-level assertions.
- All future Step variants must use this exact common TB (verify its SHA-256) and seed/count. Keep each trial's active-source snapshot and actual results unchanged. TB fixes require approved, documented version change and comparison parent re-verification with the same version. Structural-specific unit TB (`tb_step0_units.v`) and VCD internal-signal analysis can be adapted if future structure changes; never weaken common external assertions.
- Full functional regression (from the candidate's work directory; not an ORFS flow):
  ```sh
  iverilog -g2005 -Wall -s tb_booth_mac -o <unique-evidence-dir>/full.vvp tb/tb_booth_mac.v rtl/*.v
  vvp -n <unique-evidence-dir>/full.vvp
  ```
  Require compiler/simulator exit 0, all T-01–08 group counts match, `ASSERTIONS PLANNED=34045 EXECUTED=34045`, `PASS 34045  FAIL 0  TIMEOUT 0`, `FULL SUITE PASS`, no fail/timeout marker. Do not infer PASS from simulator exit alone. Preserve actual stdout/stderr, command, exit and hashes. Separate short waveform uses `-DDUMP` and `+WAVE_ONLY` in unique working directory because `tb.vcd` is relative to the execution directory. Phase 4 measured using simulation 10 ns clock, not physical timing. Unique-run server script for baseline as preserved in `run_01/inputs/server_run_suite.sh`; this is not an ORFS script.

## Evidence index

| Item | Evidence / measured result |
|---|---|
| G4-I / frozen baseline | [Phase 3 architecture](../phase3/architecture.md), [Phase 3 static/structural proof](../phase3/phase3_manifest.csv); RTL 3/3 hashes unchanged |
| Test plan | [suite_plan.md](suite_plan.md) |
| Unit | [unit_sim.log](run_01/unit_sim.log): 8 Booth patterns + 10 W32 RCA + 10 W41 RCA = 28/28 pass |
| Full | [full_sim.log](run_01/full_sim.log): 34,045/34,045 checks, 3,085 accepted stimulus requests incl. 2 deliberately aborted; 3,083/3,083 normal completions, 8/8 groups, FAIL0, TIMEOUT0 |
| Random | 2,000 requests; initial seed 13579bdf / final c1ca7cef; MUL475 MAC520 MSUB540 CLR465; sign00=496 sign01=486 sign10=517 sign11=501; zero=0 (zero cases covered by directed T-02) |
| Saturation | T-03 511th 548682072064, 512th MAX40=549755813887, recovery 549755813886; T-04 512th exact MIN40=-549755813888, 513th clamp same, recovery -549755813887 |
| Protocol | 3,083 E9 checks: 9T (90 ns); 3,076 back-to-back intervals; 18 poisoned busy samples, including continuous valid into legal E10 and separate busy-ignore/deasserted E10 case. 3 reset states with 2 intentional aborts, 12 idle samples after each release and independent recovery requests. |
| Waveform | [wave_sim.log](run_01/wave_sim.log), [raw tb.vcd](run_01/tb.vcd): 31/31 checks, E0 25 ns→E9 115 ns (Result 81), E10 125 ns→E19 215 ns (Result 91); independent actual-VCD audit [218/218](derived/waveform_check.txt), [external protocol](derived/protocol_waveform.png), [lecture R update](derived/lecture_3x27_waveform.png), [edge CSV](derived/waveform_edges.csv), [checks CSV](derived/waveform_checks.csv) |
| Provenance | [actual raw server artifact hashes](run_01/evidence.sha256): 36/36; [expected_phase4_inputs.sha256](expected_phase4_inputs.sha256): 9/9; [preservation audit](preservation_audit.log); [server final check](server_final_check.log) |

D-02 7.1: Phase 3 architecture/FSM table and common reference TB are the source material for the final block diagram and functional-method explanation; report final formatting deferred. D-02 7.2: raw logs and independent [suite audit](derived/suite_audit.log); report-ready rendered raw-log excerpts: [full suite / saturation / random](derived/full_suite_summary.png), [unit cases](derived/unit_component_summary.png), [protocol and reset](derived/protocol_reset_summary.png). D-02 7.3: raw VCD plus verified protocol and Step 0 internal R update waveform (derived evidence). D-02 7.4–7.7 physical evidence and later variants NOT RUN; no measured Tmin/fmax/area/improvement.