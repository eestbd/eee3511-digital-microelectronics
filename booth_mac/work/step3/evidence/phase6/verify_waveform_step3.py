"""Audit and render the *actual* representative VCD (Phase 6 Step3, cycle repartition).

Usage: python verify_waveform_step3.py RAW_VCD OUTPUT_DIRECTORY
No simulation, RTL changes, or estimated waveform data. Sampling uses the
pre-edge value and the final value recorded at the rising-edge timestamp.
"""

import argparse
from bisect import bisect_left, bisect_right
import csv
from decimal import Decimal
import hashlib
from pathlib import Path
import re


class VCD:
    def __init__(self, path):
        self.path = path
        content = path.read_text(encoding="ascii")
        declarations, body = re.split(r"\$enddefinitions\s+\$end", content, maxsplit=1)
        scale = re.search(r"\$timescale\s+(\d+)\s*(fs|ps|ns|us|ms|s)\s+\$end", declarations)
        if scale is None:
            raise ValueError("missing or unsupported VCD timescale")
        self.scale = Decimal(scale[1]) * {
            "fs": Decimal("0.000001"), "ps": Decimal("0.001"), "ns": Decimal(1),
            "us": Decimal("1000"), "ms": Decimal("1000000"), "s": Decimal("1000000000"),
        }[scale[2]]
        self.timescale = scale[1] + scale[2]
        self.vars, self.events, self.widths = {}, {}, {}
        scope = []
        for directive, statement in re.findall(r"\$(scope|upscope|var)\s*(.*?)\s*\$end", declarations, re.S):
            words = statement.split()
            if directive == "scope":
                scope.append(words[1])
            elif directive == "upscope":
                scope.pop()
            else:
                _, width, code, ref = words[:4]
                self.vars[".".join(scope + [ref])] = code
                if code in self.widths and int(width) != self.widths[code]:
                    raise ValueError(f"inconsistent alias width for {code}")
                self.widths[code] = int(width)
                self.events.setdefault(code, [])
        t = 0
        # Binary values can appear as scalar or vector records; identifier codes
        # can contain punctuation and multiple characters. Ignore real values.
        changes = iter(re.sub(r"\$comment\s+.*?\$end", "", body, flags=re.S).split())
        for token in changes:
            if token.startswith("#"):
                t = int(token[1:])
                continue
            if token.startswith("$"):
                continue
            if token[0] in "bBrRsS":
                value, code = token[1:].lower(), next(changes)
                if token[0] not in "bB":
                    continue
            elif token[0] in "01xXzZ":
                value, code = token[0].lower(), token[1:]
            else:
                raise ValueError(f"unrecognized VCD token: {token!r}")
            trace = self.events[code]
            if trace and trace[-1][0] == t:
                trace[-1] = (t, value)
            elif not trace or trace[-1][1] != value:
                trace.append((t, value))
        # Collapse redundant values that may remain from same-time settling.
        for code, trace in self.events.items():
            self.events[code] = [x for i, x in enumerate(trace) if i == 0 or trace[i-1][1] != x[1]]
        self.times = {code: [t for t, _ in trace] for code, trace in self.events.items()}
        self.last = t

    def ns(self, t):
        return t * self.scale

    def get(self, name, t, before=False, signed=False):
        code = self.vars[name]
        points = self.events[code]
        locate = bisect_left if before else bisect_right
        i = locate(self.times[code], t) - 1
        if i < 0:
            return "X"
        bits = points[i][1]
        if re.search(r"[xz]", bits):
            return bits.upper()
        value = int(bits, 2)
        width = self.widths[code]
        return value - (1 << width) if signed and value >= (1 << (width - 1)) else value

    def transitions(self, name):
        return self.times[self.vars[name]]


def label(signal, value):
    if signal == "state":
        return {0: "IDLE", 1: "CALC", 2: "DONE"}.get(value, str(value))
    if signal == "op":
        return {0: "MUL", 1: "MAC", 2: "MSUB", 3: "CLR"}.get(value, str(value))
    return str(value)


def plot(vcd, names, edges, signals, first, last, title, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon

    step = edges[1] - edges[0]
    lo = max(0, edges[first] - step * 0.65)
    hi = min(vcd.last, edges[last] + step * 0.65)
    secs = lambda tick: float(vcd.ns(Decimal(str(tick))))
    fig, axes = plt.subplots(len(signals), sharex=True, figsize=(16 if last - first > 12 else 12, 6.3))
    for ax, signal in zip(axes, signals):
        name = names[signal]
        color = "#2C5282" if signal in {"Result", "R", "out_valid"} else "#253A4B"
        ts = [lo] + [t for t in vcd.transitions(name) if lo < t < hi] + [hi]
        vals = [vcd.get(name, t, signed=signal in {"A", "B", "R", "S", "Result", "final_sum_r"}) for t in ts]
        xs = list(map(secs, ts))
        if vcd.widths[vcd.vars[name]] == 1:
            y = [0.2 + 0.6 * value if isinstance(value, int) else 0.5 for value in vals]
            ax.step(xs, y, where="post", color=color, linewidth=1.7)
        else:
            for l, r, value in zip(xs, xs[1:], vals):
                d = min(0.55, (r - l) * 0.22)
                ax.add_patch(Polygon([(l, 0.5), (l+d, 0.19), (r-d, 0.19), (r, 0.5),
                                      (r-d, 0.81), (l+d, 0.81)], facecolor="#EFF6FC",
                                     edgecolor=color, linewidth=1.0))
                if r-l >= 3.6:
                    ax.text((r+l)/2, 0.5, label(signal, value), ha="center", va="center", fontsize=9)
        for i in range(first, last+1):
            ax.axvline(secs(edges[i]), color="#A9B9C6", lw=0.65, ls=":", zorder=0)
        ax.set_ylim(0, 1)
        ax.set_yticks([])
        ax.set_ylabel(signal, rotation=0, ha="right", va="center", labelpad=12, fontsize=10)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(axis="x", length=0)
    axes[-1].set_xlim(secs(lo), secs(hi))
    axes[-1].set_xticks([secs(t) for t in edges[first:last+1]])
    axes[-1].set_xticklabels([f"{secs(t):g}" for t in edges[first:last+1]], fontsize=8)
    axes[-1].set_xlabel("Simulation time (ns) — sampled at actual rising edges")
    for i in range(first, last+1):
        axes[0].text(secs(edges[i]), 1.03, f"E{i}", ha="center", va="bottom", fontsize=8)
    fig.suptitle(title, fontsize=13, weight="bold", y=0.98)
    fig.subplots_adjust(left=0.10, right=0.985, top=0.91, bottom=0.10, hspace=0.06)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def audit(path, output):
    vcd = VCD(path)
    roots = [k.removesuffix(".dut.state") for k in vcd.vars if k.endswith(".dut.state")]
    if len(roots) != 1:
        raise ValueError(f"expected uniquely identifiable representative DUT, got {roots}")
    root = roots[0]
    names = {k: f"{root}.{k}" for k in ("clk", "rst_n", "in_valid", "op", "A", "B", "Result", "out_valid")}
    names.update({k: f"{root}.dut.{k}" for k in ("state", "cnt", "R", "S", "q", "q_prev", "final_sum_r")})
    signed = {"R", "S", "final_sum_r", "Result", "A", "B"}
    def val(k, t, before=False):
        return vcd.get(names[k], t, before=before, signed=k in signed)
    rises = [t for t in vcd.transitions(names["clk"]) if val("clk", t, True) == 0 and val("clk", t) == 1]
    accepted = [t for t in rises if (val("rst_n", t, True), val("state", t, True), val("in_valid", t, True)) == (1, 0, 1)]
    first = [t for t in accepted if tuple(val(k, t, True) for k in ("op", "A", "B")) == (0, 3, 27)]
    if len(first) != 1:
        raise ValueError(f"expected unique accepted MUL 3x27, got {first}")
    i0 = rises.index(first[0])
    edges = rises[i0:i0+21]
    if len(edges) < 21:
        raise ValueError("VCD ends before E20")
    checks = []
    def check(point, field, expected, actual):
        checks.append((point, field, expected, actual, "PASS" if expected == actual else "FAIL"))
    check("E0", "time_ns", Decimal(25), vcd.ns(edges[0]))
    for i, t in enumerate(edges[1:], 1):
        check(f"E{i}", "clock_period_ns", Decimal(10), vcd.ns(t - edges[i-1]))
    check("all", "accepted_relative_edges", [0, 10], [edges.index(t) if t in edges else f"outside@{vcd.ns(t)}ns" for t in accepted])
    rows = []
    for i, t in enumerate(edges):
        e = f"E{i}"
        k = i % 10
        pre = {s: val(s, t, True) for s in names}
        post = {s: val(s, t) for s in names}
        pre_state = 0 if k == 0 else 2 if k == 9 else 1
        post_state = 0 if i == 20 or k == 9 else 2 if k == 8 else 1
        post_cnt = 7 if i == 20 else min(k, 7)
        # Use independent radix-4 digit arithmetic on the actual fixed waveform operands.
        # Inclusive E0..E7 group accumulation; E8/E9 hold the completed product.
        aa, bb = (3, 27) if i < 10 else (2, 5)
        groups = 8 if i == 20 else min(k+1, 8)
        expected_r = 0
        for g in range(groups):
            window = ((bb << 1) >> (2*g)) & 7
            coeff = (window & 1) + ((window >> 1) & 1) - 2*((window >> 2) & 1)
            expected_r += aa * coeff * (4**g)
        expected_s = aa << (2*groups)
        expected_q = (bb & 0xffff) >> (2*groups)
        expected_q_prev = (bb >> (2*groups-1)) & 1
        expected_sum = 0 if i < 8 else 81 if i < 18 else 91
        expected_result = 0 if i < 9 else 81 if i < 19 else 91
        for sig, expected in [("rst_n", 1), ("state", pre_state), ("in_valid", int(i in {0,10}))]:
            check(e, f"pre_{sig}", expected, pre[sig])
        if 1 <= k <= 8:
            check(e, "pre_cnt", k-1, pre["cnt"])
        if i in {0,10}:
            for sig, expected in zip(("op", "A", "B"), (0,3,27) if i == 0 else (1,2,5)):
                check(e, f"pre_{sig}", expected, pre[sig])
        for sig, expected in [("state", post_state), ("cnt", post_cnt), ("R", expected_r),
                              ("S", expected_s), ("q", expected_q), ("q_prev", expected_q_prev),
                              ("final_sum_r", expected_sum), ("out_valid", int(i in {9,19})), ("Result", expected_result)]:
            check(e, f"post_{sig}", expected, post[sig])
        rows.append([e, str(vcd.ns(t)), *[pre[s] for s in names], *[post[s] for s in names]])
    # Also audit every recorded output transition in the representative window,
    # not just the values sampled on the rising edges (no extra pulses/updates).
    end = vcd.last
    for sig, expected in [("out_valid", [(edges[9],1), (edges[10],0), (edges[19],1), (edges[20],0)]),
                          ("Result", [(edges[9],81), (edges[19],91)]),
                          ("final_sum_r", [(edges[8],81), (edges[18],91)])]:
        actual = [(t, val(sig,t)) for t in vcd.transitions(names[sig]) if edges[0] <= t <= end]
        check("E0..end", f"{sig}_all_transitions_ns", [(str(vcd.ns(t)), x) for t,x in expected], [(str(vcd.ns(t)),x) for t,x in actual])
    check("E0", "pre_Result", 0, val("Result", edges[0], True))
    check("E0", "pre_out_valid", 0, val("out_valid", edges[0], True))
    observed_valid = [t for t in vcd.transitions(names["out_valid"]) if edges[0] <= t <= end and val("out_valid",t) == 1]
    check("E0..E20", "latencies_ns", [Decimal(90)]*2, [vcd.ns(v-a) for a,v in zip(accepted, observed_valid)])
    check("E0..E20", "accept_interval_ns", [Decimal(100)], [vcd.ns(b-a) for a,b in zip(accepted,accepted[1:])])
    files = ["waveform_edges.csv", "waveform_checks.csv", "waveform_check.txt", "protocol_waveform.png", "lecture_3x27_waveform.png"]
    output.mkdir(parents=True, exist_ok=True)
    if any((output/f).exists() for f in files):
        raise FileExistsError("refusing to overwrite earlier waveform evidence")
    with (output / files[0]).open("x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["edge", "time_ns", *["pre_"+k for k in names], *["post_"+k for k in names]])
        writer.writerows(rows)
    with (output / files[1]).open("x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["point", "field", "expected", "actual", "verdict"])
        writer.writerows(checks)
    failed = [c for c in checks if c[-1] == "FAIL"]
    summary = [f"Raw actual VCD: {path}", f"SHA256: {hashlib.sha256(path.read_bytes()).hexdigest()}",
               f"Timescale: {vcd.timescale}; last timestamp: {vcd.ns(end):g} ns",
               f"Signals: {names}", "Pre samples: strictly before rising timestamp; post samples: final value at timestamp. Multiple delta updates within one timestamp are settled, not separately observable.",
               f"Accepted rising edges (ns): {[str(vcd.ns(t)) for t in accepted]}",
               f"out_valid rising transitions (ns): {[str(vcd.ns(t)) for t in observed_valid]}",
               f"Observed Result after E9/E19: {val('Result',edges[9])}, {val('Result',edges[19])}",
               f"Observed R after E0..E10: {[val('R',t) for t in edges[:11]]}",
               f"Observed final_sum_r after E8/E18: {val('final_sum_r',edges[8])}, {val('final_sum_r',edges[18])}",
               "Step3-specific E0..E7 radix-4 partial sums and shift/window registers, E8 final_sum_r capture/hold; same external checks.",
               f"PASS {len(checks)-len(failed)} FAIL {len(failed)} TOTAL {len(checks)}",
               *[f"FAIL {c[0]} {c[1]} expected={c[2]} actual={c[3]}" for c in failed]]
    log = "\n".join(summary)+"\n"
    with (output / files[2]).open("x", encoding="utf-8") as f:
        f.write(log)
    print(log, end="")
    plot(vcd, names, edges, ("clk","rst_n","in_valid","op","A","B","Result","out_valid"), 0,20,
         "Representative external protocol (actual VCD): MUL 3x27, then MAC 2x5", output/files[3])
    plot(vcd, names, edges, ("clk","in_valid","op","state","cnt","R","final_sum_r","Result","out_valid"), 0,10,
         "Step3 actual VCD: 3x27, E0..E7 groups, E8 final capture, E9 result", output/files[4])
    return int(bool(failed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_vcd", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    raise SystemExit(audit(args.raw_vcd, args.output_directory))
