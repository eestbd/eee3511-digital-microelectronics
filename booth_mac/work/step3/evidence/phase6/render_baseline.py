#!/usr/bin/env python3
"""Render report-ready PNG evidence from an already audited ORFS trial.

No simulation, STA, or ORFS execution. The raw evidence is read-only.
The supplied analysis JSON is cross-checked by a fresh local artifact audit.
A complete timing-FAIL trial is legal; do not confuse report evidence with
the certification of a selected passing baseline.

Usage:
 python render_baseline.py --analysis TRIAL.analysis.json --trial TRIAL_DIR \
     --out DERIVED_DIR [--summary SUMMARY.csv]

Output: <variant>_setup_timing.png, <variant>_hold_timing.png,
optional detail pages for long native paths, <variant>_area.png, and
(optional) <variant>_period_summary.png (or numbered pages).
"""
from __future__ import annotations
import argparse
import csv
import json
import os
from pathlib import Path
import re
import textwrap

from PIL import Image, ImageDraw, ImageFont
from analyze_trial import analyze, extract_sections, read, sha

BG = "#eef3fa"
CARD = "#ffffff"
INK = "#13233b"
SECONDARY = "#48617d"
BLUELINE = "#cbd7e8"
NAVY = "#1c4974"
SUCCESS = "#116d3e"
FAILURE = "#a52831"
MUTED = "#6d7f93"
MARGIN = 42
BODY_PAD = 25
WIDTH_MIN = 1420

def font(size, mono=False, bold=False):
    wd = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    if mono:
        choices = [wd / ("consolab.ttf" if bold else "consola.ttf"),
                   "/usr/share/fonts/truetype/dejavu/" + ("DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf")]
    else:
        choices = [wd / ("arialbd.ttf" if bold else "arial.ttf"),
                   "/usr/share/fonts/truetype/dejavu/" + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")]
    for path in choices:
        try:
            return ImageFont.truetype(str(path), size)
        except OSError:
            continue
    try:
        return ImageFont.truetype("DejaVuSansMono.ttf" if mono else "DejaVuSans.ttf", size)
    except OSError as exc:
        raise RuntimeError("No readable mono/sans TrueType fonts found") from exc

TITLE = font(44, bold=True)
SUBTITLE = font(24)
CARD_TITLE = font(30, bold=True)
MONO = font(24, mono=True)
MONO_BOLD = font(24, mono=True, bold=True)
FOOT = font(19)
LINE_HEIGHT = 32

def width_of(f, text):
    return int(f.getlength(text) + 1)

def wrap_pixels(text, f, limit):
    """Wrap long provenance or summary labels, never native report columns."""
    out = []
    for raw in text.splitlines() or [""]:
        while width_of(f, raw) > limit:
            cut = min(len(raw), max(1, int(limit / max(width_of(f, "M"), 1))))
            while cut < len(raw) and width_of(f, raw[:cut + 1]) <= limit:
                cut += 1
            while cut > 1 and width_of(f, raw[:cut]) > limit:
                cut -= 1
            space = raw.rfind(" ", max(0, cut - 20), cut)
            if space > 0:
                cut = space
            out.append(raw[:cut])
            raw = raw[cut:].lstrip()
        out.append(raw)
    return out

def save_evidence(outpath, title, subtitle, cards, footer):
    """Cards are (heading, [(line, optional_color), ...], native_mono)."""
    max_native = max(
        [width_of(MONO, line) for _, entries, native in cards if native for line, _ in entries] + [0])
    width = max(WIDTH_MIN, width_of(TITLE, title) + 2*MARGIN,
                max_native + 2*MARGIN + 2*BODY_PAD)
    inner = width - 2*MARGIN
    subtitle_lines = wrap_pixels(subtitle, SUBTITLE, inner)
    prepared = []
    for heading, entries, native in cards:
        pieces = []
        for line, color in entries:
            lines = [line] if native else wrap_pixels(line, MONO, inner - 2*BODY_PAD)
            pieces.extend((p, color) for p in lines)
        prepared.append((heading, pieces))
    foot_lines = wrap_pixels(footer, FOOT, inner)
    top = MARGIN + 57 + 30*len(subtitle_lines) + 22
    heights = [BODY_PAD*2 + 42 + LINE_HEIGHT*len(lines) for _, lines in prepared]
    height = top + sum(heights) + 18*len(prepared) + 27*len(foot_lines) + MARGIN
    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)
    d.text((MARGIN, MARGIN), title, fill=INK, font=TITLE)
    y = MARGIN + 57
    for line in subtitle_lines:
        d.text((MARGIN, y), line, fill=SECONDARY, font=SUBTITLE)
        y += 30
    y = top
    for (heading, lines), ch in zip(prepared, heights):
        d.rounded_rectangle((MARGIN, y, width - MARGIN, y + ch), radius=14, fill=CARD, outline=BLUELINE, width=2)
        d.text((MARGIN + BODY_PAD, y + BODY_PAD), heading, fill=NAVY, font=CARD_TITLE)
        yy = y + BODY_PAD + 42
        for line, color in lines:
            d.text((MARGIN + BODY_PAD, yy), line, fill=color or INK,
                   font=MONO_BOLD if color in (SUCCESS, FAILURE) else MONO)
            yy += LINE_HEIGHT
        y += ch + 18
    for line in foot_lines:
        d.text((MARGIN, y), line, font=FOOT, fill=SECONDARY)
        y += 26
    if outpath.exists():
        raise FileExistsError(f"Will not overwrite existing evidence image {outpath}")
    img.save(outpath, "PNG", dpi=(180,180))
    with Image.open(outpath) as check:
        check.verify()
    return f"{outpath} ({width}×{height})"

def classification(record):
    ws = record["worst_slack_ns"]
    count = record["violation_count_json"]
    return "FAIL" if ws < 0 or count > 0 else "PASS"

def fmt(value):
    return "N/A" if value is None else str(value)

def card_lines(lines, color=None):
    return [(x, color) for x in lines]

def status_color(status):
    return SUCCESS if status == "PASS" else FAILURE if status == "FAIL" else MUTED

def critical_summary(data, kind):
    rec = data[kind]
    path = rec["global_path"]["paths"][0]
    local_status = classification(rec)
    return [
        (f"Trial timing: {data['timing_status']}    {kind.upper()} timing: {local_status}", status_color(local_status)),
        (f"Exact JSON signed worst slack = {fmt(rec['worst_slack_ns'])} ns", status_color(local_status)),
        (f"JSON and report violation counts = {rec['violation_count_json']} / {rec['violation_count_report']}", status_color(local_status)),
        (f"JSON TNS = {fmt(rec['tns_ns'])} ns", None),
        (f"JSON signed WS clamped to WNS = {fmt(rec['wns_ns_derived_from_signed_ws'])} ns (derived)", None),
        (f"Startpoint: {path['startpoint']}", None),
        (f"Endpoint:   {path['endpoint']}", None),
        (f"Native path arrival = {path['data_arrival_ns_rounded']} ns  |  required = {path['data_required_ns_rounded']} ns", None),
        (f"Native path slack = {path['slack_printed']} ns ({path['slack_label']}) - report-rounded", status_color(local_status)),
    ]

def load_checked(analysis_file, trial):
    supplied = json.loads(analysis_file.read_text(encoding="utf-8-sig"))
    actual = analyze(trial)
    if actual.get("flow_status") != "COMPLETE" or actual.get("timing_status") not in ("PASS", "FAIL") or actual["issues"]:
        raise RuntimeError(f"No complete, auditable final timing evidence: {actual.get('issues')!r}")
    # Verify independently parsed content agrees with the supplied analysis;
    # paths and derived values are compared along with exact metrics.
    for key in ("trial", "period_ns", "flow_status", "timing_status", "make_exit", "tee_exit", "setup", "hold", "area", "evidence", "integrity"):
        if supplied.get(key) != actual.get(key):
            raise RuntimeError(f"Supplied analysis differs from fresh raw audit at key {key!r}")
    return actual

def path_images(data, trial, out, kind):
    base_path = trial / data["evidence"]["6_finish.rpt"]
    metrics_path = trial / data["evidence"]["6_report.json"]
    repo_path = data[kind]["global_path"]
    header = repo_path["report_header_line"]
    ending = repo_path["report_last_line"]
    raw_lines = read(base_path).splitlines()[header-1:ending]
    # Native report line numbers prefix exact unmodified text. Blank lines
    # are kept. Split long paths across pages without changing any numbers.
    numbered = [(f"{header+i:>4} | {line}", FAILURE if "slack (VIOLATED)" in line else SUCCESS if "slack (MET)" in line else None)
                for i, line in enumerate(raw_lines)]
    first_page_limit, next_page_limit = 43, 65
    chunks = [numbered[:first_page_limit]]
    extra = numbered[first_page_limit:]
    chunks.extend(extra[i:i+next_page_limit] for i in range(0, len(extra), next_page_limit))
    manifest = data["integrity"]
    subtitle = (f"Variant {data['trial']} | target period {data['period_ns']} ns | final post-route "
                f"6_report | global {kind} path | flow COMPLETE")
    footer = (f"Source {base_path.name}; SHA-256 {sha(base_path)}\n"
              f"Exact JSON {metrics_path.name}; SHA-256 {sha(metrics_path)}\n"
              f"Raw manifest {manifest['matched']}/{manifest['count']} matches. Native report text preserved; path columns rounded by OpenSTA.")
    files = []
    for idx, chunk in enumerate(chunks, 1):
        path_suffix = "" if idx == 1 else f"_detail_{idx:02d}"
        name = out / f"{data['trial']}_{kind}_timing{path_suffix}.png"
        cards = [("Exact whole-design timing and selected global path", critical_summary(data, kind), False)]
        # Repeat summary on first page only; continuation cards retain trial
        # header and full source provenance to avoid orphaned numbers.
        if idx > 1:
            cards = []
        cards.append((f"Native finish report | page {idx}/{len(chunks)}", chunk, True))
        files.append(save_evidence(name, f"{data['trial']} | Final {kind.capitalize()} timing", subtitle, cards, footer))
    return files

def area_image(data, trial, out):
    raw_log = trial / data["evidence"]["6_report.log"]
    metrics = trial / data["evidence"]["6_report.json"]
    area = data["area"]
    summary = [
        (f"Final native report Design area = {fmt(area['design_area_um2_native_report'])} um²", SUCCESS),
        (f"JSON stdcell area = {fmt(area['stdcell_area_um2_json'])} um²", None),
        (f"JSON tap cell area = {fmt(area['tap_cell_area_um2_json'])} um²", None),
        (f"JSON fill cell area = {fmt(area['fill_cell_area_um2_json'])} um²", None),
        (f"JSON instance area all occurrences = {fmt(area['instance_area_um2_json_all_occurrences'])} um²", None),
        (f"JSON core area = {fmt(area['core_area_um2_json'])} um² | die area = {fmt(area['die_area_um2_json'])} um²", None),
        ("Use native Design area for baseline comparison; do not substitute filler-inclusive area or die area.", None),
    ]
    lines = read(raw_log).splitlines()
    # Display the native cell class breakdown, plus the area-report section,
    # exactly as printed rather than recreating an approximate report.
    design_idx = next(i for i, s in enumerate(lines) if area["design_area_native_line"] == s.strip())
    cell_indices = [i for i,s in enumerate(lines) if "Cell type report:" in s]
    if cell_indices:
        start = cell_indices[-1]
    else:
        start = max(0, design_idx - 5)
    native = [(f"{i+1:>4} | {lines[i]}", SUCCESS if i == design_idx else None)
              for i in range(start, design_idx+1)]
    # Additional JSON exact lines (including duplicated instance area keys)
    # preserve the original order.
    expr = re.compile(r'"finish__design__(?:instance__area(?:"|__stdcell"|__class:(?:tap_cell|fill_cell)")|core__area"|die__area")')
    jlines = [(f"{i+1:>4} | {line}", None) for i,line in enumerate(read(metrics).splitlines()) if expr.search(line)]
    cards = [("Area definitions / actual measured values", summary, False),
             ("Verbatim 6_report.log cell types and design area", native, True),
             ("Relevant native JSON metrics (duplicate keys retained)", jlines, True)]
    return save_evidence(out / f"{data['trial']}_area.png", f"{data['trial']} | Final design area",
                         f"Target period {data['period_ns']} ns | complete flow | timing {data['timing_status']}",
                         cards, f"Source: {raw_log.name}; SHA-256 {sha(raw_log)}\nMetrics: {metrics.name}; SHA-256 {sha(metrics)}")

def csv_summary(data, path, out):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)
    if not rows or len(rows) < 2:
        raise ValueError("Summary CSV has no data")
    header, values = rows[0], rows[1:]
    if any(len(row) != len(header) for row in values):
        raise ValueError("Ragged summary CSV")
    # Wrap wide tables horizontally instead of scaling text below legibility.
    # Repeat trial identifier column in each continuation table.
    max_chars = 200
    ident = 0
    for i,h in enumerate(header):
        if h.strip().lower() in ("variant","trial","run","attempt","trial_id","attempt_id"):
            ident = i
            break
    widths = [max(len(h), max(len(v[i]) for v in values)) for i,h in enumerate(header)]
    groups, current = [], [ident]
    for i in range(len(header)):
        if i == ident:
            continue
        if len(current) > 1 and sum(widths[j] + 3 for j in current + [i]) > max_chars:
            groups.append(current)
            current = [ident]
        current.append(i)
    groups.append(current)
    files = []
    max_rows = 40
    row_chunks = [values[i:i+max_rows] for i in range(0,len(values),max_rows)]
    total = len(groups)*len(row_chunks)
    counter = 0
    for cols in groups:
        for chunk in row_chunks:
            counter += 1
            def format_row(row):
                return " | ".join(row[i].ljust(widths[i]) for i in cols)
            table = [format_row(header),
                     "-+-".join("-"*widths[i] for i in cols)]
            table.extend(format_row(row) for row in chunk)
            cards = [("Raw summary CSV values, column-aligned", card_lines(table), True)]
            suffix = "" if total == 1 else f"_{counter:02d}"
            footer = (f"Source {path.name}; SHA-256 {sha(path)}\n"
                      "CSV values copied verbatim (spacing aligned), no inferred or recomputed result. CHECK/flow errors are not timing-boundary FAIL evidence.")
            files.append(save_evidence(out / f"{data['trial']}_period_summary{suffix}.png",
                                       f"{data['trial']} | Period trial summary",
                                       f"All recorded rows | page {counter}/{total} | source {path.name}",
                                       cards, footer))
    return files

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--analysis", type=Path, required=True)
    p.add_argument("--trial", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--summary", type=Path)
    args = p.parse_args()
    trial, out = args.trial.resolve(), args.out.resolve()
    if out == trial or out.is_relative_to(trial):
        raise ValueError("Derived evidence must not be generated inside raw trial archive")
    before = analyze(trial)["integrity"]
    data = load_checked(args.analysis, trial)
    out.mkdir(parents=True, exist_ok=True)
    files = path_images(data, trial, out, "setup")
    files += path_images(data, trial, out, "hold")
    files += [area_image(data, trial, out)]
    if args.summary is not None:
        files += csv_summary(data, args.summary, out)
    after = analyze(trial)["integrity"]
    if before != after or after["failures"]:
        raise RuntimeError("Raw evidence changed during rendering")
    print("\n".join(files))

if __name__ == "__main__":
    main()
