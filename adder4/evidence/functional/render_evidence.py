"""Read the actual VCD and simulation.log; verify checkpoints and render evidence."""
from pathlib import Path
import csv
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon


EVIDENCE = Path(__file__).resolve().parent
DESIGN = EVIDENCE.parent.parent
VCD = DESIGN / "sim" / "adder4.vcd"
LOG = EVIDENCE / "simulation.log"


def read_vcd(path):
    text = path.read_text(encoding="ascii")
    unit = re.search(r"\$timescale\s+(\d+)\s*(ps|ns)\s+\$end", text)
    if unit is None:
        raise ValueError("Missing or unsupported VCD timescale")
    scale_ns = int(unit.group(1)) * (0.001 if unit.group(2) == "ps" else 1.0)
    scope, symbols, changes = [], {}, {}
    current_time = 0
    in_data = False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("$scope "):
            scope.append(line.split()[2])
        elif line.startswith("$upscope "):
            scope.pop()
        elif line.startswith("$var "):
            fields = line.split()
            code, name = fields[3], fields[4]
            symbols[".".join(scope + [name])] = code
            changes.setdefault(code, [])
        elif line.startswith("$enddefinitions"):
            in_data = True
        elif not in_data or not line or line.startswith("$"):
            continue
        elif line.startswith("#"):
            current_time = int(line[1:])
        elif line[0] in "bB":
            value, code = line[1:].split()
            changes[code].append((current_time * scale_ns, value.lower()))
        elif line[0] in "01xXzZ":
            changes[line[1:]].append((current_time * scale_ns, line[0].lower()))
    return symbols, changes, current_time * scale_ns


def decimal(value):
    return value.upper() if "x" in value or "z" in value else str(int(value, 2))


signals = [
    ("clk", "tb_adder4.clk", True),
    ("rst_n", "tb_adder4.rst_n", True),
    ("a", "tb_adder4.a", False),
    ("b", "tb_adder4.b", False),
    ("a_reg", "tb_adder4.dut.a_reg", False),
    ("b_reg", "tb_adder4.dut.b_reg", False),
    ("y", "tb_adder4.y", False),
]
symbols, changes, end_ns = read_vcd(VCD)
traces = {label: changes[symbols[hierarchy]] for label, hierarchy, _ in signals}


def value_at(label, time):
    values = [v for t, v in traces[label] if t <= time + 1e-9]
    return decimal(values[-1]) if values else "X"


# P.59 requires reset, the two input captures, and the two result captures.
# Also check the old result is held at the second input-capture edge.
checkpoints = [
    (1, {"clk": "0", "rst_n": "0", "a_reg": "0", "b_reg": "0", "y": "0"}),
    (3, {"rst_n": "1", "a_reg": "0", "b_reg": "0", "y": "0"}),
    (10, {"clk": "0", "a": "3", "b": "5", "a_reg": "0", "b_reg": "0", "y": "0"}),
    (15, {"clk": "1", "a_reg": "3", "b_reg": "5", "y": "0"}),
    (25, {"clk": "1", "a_reg": "3", "b_reg": "5", "y": "8"}),
    (30, {"clk": "0", "a": "15", "b": "15", "a_reg": "3", "b_reg": "5", "y": "8"}),
    (35, {"clk": "1", "a_reg": "15", "b_reg": "15", "y": "8"}),
    (45, {"clk": "1", "a_reg": "15", "b_reg": "15", "y": "30"}),
    (46, {"y": "30", "a_reg": "15", "b_reg": "15"}),
]
rows = []
for t, expected in checkpoints:
    for signal, want in expected.items():
        actual = value_at(signal, t)
        rows.append((t, signal, want, actual, "PASS" if want == actual else "FAIL"))
rows.append((46, "VCD end time (ns)", "46", f"{end_ns:g}",
             "PASS" if end_ns == 46 else "FAIL"))
with (EVIDENCE / "waveform_check.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["time_ns", "signal", "expected", "actual", "status"])
    writer.writerows(rows)

log_text = LOG.read_text(encoding="utf-8-sig")
required = ("PASS: 3 + 5 = 8", "PASS: 15 + 15 = 30", "ALL TESTS PASSED")
log_ok = all(s in log_text.splitlines() for s in required) and "FAIL" not in log_text
exits = {}
for name in ("rtl_syntax", "compile", "simulation"):
    exits[name] = (EVIDENCE / f"{name}.exit.txt").read_text().strip()
exit_ok = all(value == "exit=0" for value in exits.values())
passed = sum(row[-1] == "PASS" for row in rows)
summary = (
    f"Source: {VCD.relative_to(DESIGN)} (actual Icarus VCD)\n"
    f"VCD end: {end_ns:g} ns; display range: 0-50 ns\n"
    f"Waveform comparisons: PASS {passed} / {len(rows)}\n"
    f"Syntax/compile/simulation exit codes: {exits}\n"
    f"Exact required PASS lines, no FAIL: {'PASS' if log_ok else 'FAIL'}\n"
)
(EVIDENCE / "waveform_check.txt").write_text(summary, encoding="utf-8")
print(summary, end="")
if passed != len(rows) or not log_ok or not exit_ok:
    raise SystemExit("Evidence check FAILED")


# Plot actual transitions, including unknown values before reset. Do not extend
# the simulated signals beyond the last timestamp (46 ns).
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, ax = plt.subplots(figsize=(13.8, 6.9))
fig.patch.set_facecolor("#ffffff")
ax.set_facecolor("#ffffff")
colors = {"bit": "#134e6f", "bus": "#0e7490", "text": "#102a43"}
y_pos = {label: len(signals) - i for i, (label, _, _) in enumerate(signals)}
ax.axvspan(end_ns, 50, color="#e2e8f0", alpha=0.8, zorder=0)
for label, _, bit in signals:
    center = y_pos[label]
    ax.axhline(center - 0.45, color="#e2e8f0", lw=0.7)
    trace = traces[label]
    if bit:
        xs = [t for t, _ in trace] + [end_ns]
        ys = [center + (0.24 if value == "1" else -0.24) for _, value in trace]
        ys.append(ys[-1])
        ax.step(xs, ys, where="post", color=colors["bit"], linewidth=2)
    else:
        for idx, (t0, value) in enumerate(trace):
            t1 = trace[idx + 1][0] if idx + 1 < len(trace) else end_ns
            if t1 <= t0:
                continue
            edge = min(0.28, (t1 - t0) / 4)
            polygon = Polygon([
                (t0, center), (t0 + edge, center + 0.25),
                (t1 - edge, center + 0.25), (t1, center),
                (t1 - edge, center - 0.25), (t0 + edge, center - 0.25)
            ], closed=True, facecolor="#e9f5f6" if "x" not in value else "#fef3c7",
                edgecolor=colors["bus"], linewidth=1.5)
            ax.add_patch(polygon)
            ax.text((t0+t1)/2, center, decimal(value), ha="center", va="center",
                    fontsize=9 if t1-t0 < 2 else 11, color=colors["text"], fontweight="medium")

for t in (1, 15, 25, 35, 45):
    ax.axvline(t, color="#64748b", linestyle="--", linewidth=0.8, alpha=0.8)
    ax.text(t, 7.83, f"{t}", ha="center", va="bottom", fontsize=9, color="#475569")
ax.axvline(end_ns, color="#475569", linewidth=1.2)
ax.text(48, 4, "No data\nafter finish", ha="center", va="center", fontsize=9,
        color="#475569", rotation=90)
ax.set_xlim(0, 50)
ax.set_ylim(0.45, 8.12)
ax.set_yticks([y_pos[label] for label, _, _ in signals])
ax.set_yticklabels([label + (" [decimal]" if not bit else "") for label, _, bit in signals])
ax.set_xticks(range(0, 51, 5))
ax.set_xlabel("Time (ns)")
ax.grid(axis="x", alpha=0.25, color="#94a3b8", linewidth=0.7)
ax.tick_params(axis="y", length=0)
for edge in ["left", "right", "top"]:
    ax.spines[edge].set_visible(False)
fig.suptitle("Adder4 functional waveform", x=0.115, ha="left",
             fontsize=20, fontweight="bold", color=colors["text"])
fig.text(0.115, 0.92, "Actual Icarus Verilog VCD  |  10 ns TB clock  |  1 ps VCD resolution",
         fontsize=11, color="#475569")
fig.text(0.115, 0.04,
         "tb_adder4 / dut  ·  reset at 1 ns; input captured at 15/35 ns; output at 25/45 ns; simulation finishes at 46 ns",
         fontsize=10, color="#475569")
fig.subplots_adjust(left=0.115, right=0.97, top=0.86, bottom=0.13)
fig.savefig(EVIDENCE / "waveform.png", dpi=160)
plt.close(fig)

# Faithful image of the actual saved vvp terminal output, rather than a
# fabricated terminal screenshot. The original simulation.log is retained.
fig = plt.figure(figsize=(10.5, 3.15), facecolor="white")
fig.text(0.05, 0.89, "Adder4 functional simulation", fontsize=18,
         fontweight="bold", color="#102a43")
fig.text(0.05, 0.79, "Actual saved Icarus vvp output  |  simulation.log", fontsize=10, color="#475569")
for i, line in enumerate(log_text.splitlines()):
    fig.text(0.065, 0.65 - i * 0.13, line, family="DejaVu Sans Mono", fontsize=13,
             color="#166534" if line.startswith(("PASS:", "ALL TESTS")) else "#334155")
fig.savefig(EVIDENCE / "adder4_sim_pass.png", dpi=160)
plt.close(fig)
