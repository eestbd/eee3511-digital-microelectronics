"""Render a paired table from Step 2 and Step 3 measured supplemental STA CSVs.

Usage:
  python render_critical_comparison_step3.py <step2-csv> <step3-csv> <new.png> \
      --parent-variant s2_02_p0p70 --parent-period 0.70 \
      --child-variant <selected_step3> --child-period <selected_period>

No simulation, timing evaluation, interpolation or raw archive alteration.
Periods/variant labels are supplied by the caller from the verified sweep.
"""
import argparse
import csv
from decimal import Decimal
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SHARED_GROUPS = (
    ("GLOBAL_MAX_SETUP",1,"Global setup"),
    ("GLOBAL_MAX_SETUP",2,"Global runner-up"),
    ("GLOBAL_MIN_HOLD",1,"Global hold"),
    ("CALC_ALL_TO_R",1,"CALC worst"),
    ("CALC_PP_Q_TO_R",1,"CALC Booth"),
    ("CALC_PP_S_TO_R",1,"CALC S"),
    ("CALC_R_FEEDBACK",1,"CALC feedback"),
)
PARENT_GROUPS = (("DONE_ALL_TO_RESULT",1,"DONE worst"),("DONE_R_TO_RESULT",1,"DONE R"),("DONE_OP_TO_RESULT",1,"DONE control"),("DONE_RESULT_FEEDBACK",1,"DONE feedback"))
CHILD_GROUPS = (
    ("E0_INPUT_TO_R",1,"E0 first PP"),("E0_INPUT_TO_CAPTURE",1,"E0 capture"),
    ("E8_ALL_TO_FINAL_SUM",1,"E8 arithmetic"),("E8_R_TO_FINAL_SUM",1,"E8 R"),("E8_OP_TO_FINAL_SUM",1,"E8 control"),("E8_RESULT_FEEDBACK",1,"E8 Result feedback"),
    ("E9_ALL_TO_RESULT",1,"E9 commit"),("E9_FINAL_SUM_TO_RESULT",1,"E9 registered sum"),("E9_R_TO_RESULT",1,"E9 R (MUL)"),("E9_OP_TO_RESULT",1,"E9 control"),("E9_RESULT_FEEDBACK",1,"E9 Result feedback"),
)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as fd:
        rows = list(csv.DictReader(fd))
    if not rows:
        raise ValueError(f"empty path CSV: {path}")
    ready = {}
    for row in rows:
        key = row["group"], int(row["rank"])
        if key in ready:
            raise ValueError(f"duplicate path key: {path} {key}")
        ready[key] = row
    for group in ("GLOBAL_MAX_SETUP", "GLOBAL_MIN_HOLD"):
        if (group, 1) not in ready:
            raise ValueError(f"missing global path {group} in {path}")
    return ready


def signed(v):
    if not v:
        return "-"
    return f"{Decimal(v):+f}"


def stem(v):
    return v.split("$", 1)[0]


def row_values(group, label, step, row):
    if row is None:
        return [label, step, "Not in CSV", "-", "-", "-", "-", "-", "-"]
    path = stem(row["startpoint"]) + " → " + stem(row["endpoint"])
    kind = row.get("path_class", "REG_TO_REG").replace("_TO_", "→")
    if kind != "REG→REG":
        path += f" [{kind}]"
    return [
        label, step, path,
        row["arrival_ns"], row["required_ns"], signed(row["slack_ns"]),
        row.get("comb_arc_count") or "-", row.get("comb_logic_ns") or "-",
        row.get("wire_ns") or "-",
    ]


def font(name, fallback, size):
    p = Path("C:/Windows/Fonts") / name
    return ImageFont.truetype(str(p) if p.is_file() else fallback, size)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step2_csv", type=Path)
    p.add_argument("step3_csv", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--parent-variant", required=True)
    p.add_argument("--parent-period", required=True)
    p.add_argument("--child-variant", required=True)
    p.add_argument("--child-period", required=True)
    args = p.parse_args()
    parent = read_csv(args.step2_csv)
    child = read_csv(args.step3_csv)
    if args.output.exists():
        raise FileExistsError(args.output)

    title = font("segoeuib.ttf", "DejaVuSans-Bold.ttf", 38)
    header = font("segoeuib.ttf", "DejaVuSans-Bold.ttf", 23)
    regular = font("segoeui.ttf", "DejaVuSans.ttf", 23)
    mono = font("consola.ttf", "DejaVuSansMono.ttf", 23)
    note = font("segoeui.ttf", "DejaVuSans.ttf", 23)
    navy, blue = "#16344C", "#235A82"
    head_color = "#FFFFFF"
    grid = "#C7D2D9"

    title_text = "Step 2 vs Step 3 — selected measured routed timing paths"
    caption = (f"Step 2 {args.parent_variant} @ {args.parent_period} ns  |  "
               f"Step 3 {args.child_variant} @ {args.child_period} ns")
    rows = []
    for group, rank, label in SHARED_GROUPS:
        rows.append(row_values(group, label, "Step 2", parent.get((group, rank))))
        rows.append(row_values(group, "", "Step 3", child.get((group, rank))))
    for group,rank,label in PARENT_GROUPS:
        rows.append(row_values(group,label,"Step 2",parent.get((group,rank))))
    for group,rank,label in CHILD_GROUPS:
        rows.append(row_values(group,label,"Step 3",child.get((group,rank))))
    headers = [
        "Report group", "Step", "Launch → capture",
        "Arrival (ns)", "Required (ns)", "Slack (ns)",
        "Cell arcs", "Logic (ns)", "Wire (ns)",
    ]
    # Dynamic widths avoid clipping if the improved design has different
    # (including I/O) endpoint names or readout precision.
    probe = ImageDraw.Draw(Image.new("RGB", (2, 2), "white"))
    widths = []
    for i, h in enumerate(headers):
        f = regular if i < 3 else mono
        widths.append(int(max(probe.textlength(h, font=header),
                              max(probe.textlength(r[i], font=f) for r in rows))) + 36)
    left, top, hh, rh = 36, 145, 48, 43
    xs = [left]
    for w in widths:
        xs.append(xs[-1] + w)
    global0 = parent[("GLOBAL_MAX_SETUP", 1)]
    global1 = child[("GLOBAL_MAX_SETUP", 1)]
    notes = [
        f"Global setup: measured cell arcs {global0.get('comb_arc_count') or '-'} → "
        f"{global1.get('comb_arc_count') or '-'}, slack {signed(global0['slack_ns'])} → "
        f"{signed(global1['slack_ns'])} ns.",
        "Incremental 6-decimal STA values; exact global Timing judgment uses each native 6_report.json.",
        "These paths are measured at their own selected variant periods; this is not a fixed-layout or fixed-period causal timing estimate.",
        "Targeted path slack does not replace global setup/hold. '-' means no supported split/readout, not zero; 'Not in CSV' is not a timing claim.",
        "Source CSVs: " + args.step2_csv.name + " (Step 2), " + args.step3_csv.name + " (Step 3).",
    ]
    bottom = top + hh + rh * len(rows)
    width = max(xs[-1] + 36, int(probe.textlength(title_text, font=title)) + 72,
                int(probe.textlength(caption, font=regular)) + 72,
                int(max(probe.textlength(v, font=note) for v in notes)) + 72)
    height = bottom + 40 + 36 * len(notes)
    im = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(im)
    draw.text((left, 28), title_text, font=title, fill=navy)
    draw.text((left, 87), caption, font=regular, fill="#265469")
    draw.rectangle((xs[0], top, xs[-1], top + hh), fill=blue)
    for i, h in enumerate(headers):
        draw.text((xs[i] + 12, top + 10), h, font=header, fill=head_color)
    for idx, row in enumerate(rows):
        y = top + hh + idx * rh
        fill = "#D9EAFB" if idx < 2 else ("#F3F7FA" if idx % 4 < 2 else "#FFFFFF")
        draw.rectangle((xs[0], y, xs[-1], y + rh), fill=fill)
        for col, value in enumerate(row):
            f = regular if col < 3 else mono
            x = xs[col] + 12 if col < 3 else (xs[col] + xs[col + 1] - draw.textlength(value, font=f)) / 2
            color = navy
            if col == 5 and value != "-":
                color = "#9A2B29" if Decimal(value) < 0 else "#1B7451"
            draw.text((x, y + 8), value, font=f, fill=color)
        draw.line((xs[0], y + rh, xs[-1], y + rh), fill=grid, width=2 if idx % 2 else 1)
    for x in xs:
        draw.line((x, top + hh, x, bottom), fill=grid, width=1)
    for i, message in enumerate(notes):
        draw.text((left, bottom + 18 + i * 36), message, font=note, fill=navy)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    im.save(args.output)
    print(args.output, im.size)


if __name__ == "__main__":
    main()

