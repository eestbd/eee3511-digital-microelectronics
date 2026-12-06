"""Derive report figures and a measured comparison from actual server artifacts."""
from pathlib import Path
from decimal import Decimal
from collections import Counter
import csv
import hashlib
import io
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "report_evidence"
TOOL = Path(os.environ["TEMP"]) / "p3-klayout-20261207"
sys.path.insert(0, str(TOOL / "extracted"))
import klayout
import klayout.db as db
import klayout.lay as lay

assert not OUT.exists(), "Do not overwrite previous report evidence"
OUT.mkdir()
FONT_DIR = Path(os.environ["WINDIR"]) / "Fonts"
TITLE = ImageFont.truetype(str(FONT_DIR / "arialbd.ttf"), 34)
SUB = ImageFont.truetype(str(FONT_DIR / "arial.ttf"), 22)
BOLD = ImageFont.truetype(str(FONT_DIR / "arialbd.ttf"), 24)
MONO = ImageFont.truetype(str(FONT_DIR / "consola.ttf"), 22)
INK, DIM, LINE = "#17324d", "#475569", "#cbd5e1"
PASS, FAIL = "#166534", "#991b1b"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signed(value):
    return f"{value:+f}"


def check_native(run):
    count = 0
    for line in (run / "evidence.sha256").read_text(encoding="utf-8").splitlines():
        digest, path = line.split(maxsplit=1)
        assert sha(run / path.lstrip("*")) == digest, path
        count += 1
    for line in (run / "native_source_hashes.log").read_text(encoding="utf-8").splitlines():
        digest, path = line.split(maxsplit=1)
        assert sha(run / Path(path).name) == digest
    assert (run / "make_exit.txt").read_text().strip() == "make exit = 0"
    assert (run / "tee_exit.txt").read_text().strip() == "tee exit = 0"
    return count


def global_section(report, mode):
    # Exact global max/min section, not the later reg-to-reg sections.
    match = re.search(
        r"(?m)^=+\nfinish report_checks -path_delay " + mode
        + r"\n-+\n.*?(?=\n=+\nfinish |\Z)", report, re.S)
    assert match is not None, f"Missing global {mode} report"
    block = match.group(0).rstrip()
    start = re.search(r"(?m)^Startpoint:\s*(.+)$", block).group(1)
    end = re.search(r"(?m)^Endpoint:\s*(.+)$", block).group(1)
    slack = re.findall(r"(?m)^\s*([+-]?\d+\.\d+)\s+slack \((MET|VIOLATED)\)", block)
    assert len(slack) == 1, "Missing or ambiguous global path slack"
    return block, start, end, Decimal(slack[0][0]), slack[0][1]


def render_timing(block, variant, period, prefix, kind, value, count):
    lines = block.splitlines()
    check = "PASS" if value >= 0 and count == 0 else "FAIL"
    width = max(1540, int(max(MONO.getlength(s) for s in lines)) + 100)
    y0, line_h = 195, 27
    im = Image.new("RGB", (width, y0 + line_h * len(lines) + 70), "white")
    d = ImageDraw.Draw(im)
    d.text((45, 28), f"Adder4 | Post-route {kind.upper()} timing", font=TITLE, fill=INK)
    d.text((45, 80), f"{variant}  |  Clock period {period:.1f} ns  |  Global final constrained path", font=SUB, fill=DIM)
    d.text((45, 118), f"Worst signed slack: {signed(value)} ns   |   Violations: {count}   |   {check}",
           font=BOLD, fill=PASS if check == "PASS" else FAIL)
    d.text((45, 154), f"Precise value: 6_report.json / finish__timing__{kind}__ws; report below is rounded.",
           font=SUB, fill=DIM)
    d.line((45, 185, width - 45, 185), fill=LINE, width=2)
    for i, line in enumerate(lines):
        color = PASS if "slack (MET)" in line else FAIL if "slack (VIOLATED)" in line else INK
        d.text((45, y0 + i * line_h), line, font=MONO, fill=color)
    d.text((45, im.height - 45), f"Actual source: {variant}/6_finish.rpt; final OpenROAD report",
           font=SUB, fill=DIM)
    im.save(OUT / f"adder4_{prefix}_{kind}.png")


def labeled_layout(raw, file, variant, period, detail, top_info, box_info):
    caption = "Cell detail" if detail else "Full GDS overview"
    im = Image.new("RGB", (raw.width + 64, raw.height + 176), "white")
    d = ImageDraw.Draw(im)
    d.text((32, 22), f"Adder4 | {caption}", font=TITLE, fill=INK)
    d.text((32, 70), f"{variant}  |  Clock period {period:.1f} ns  |  {top_info}", font=SUB, fill=DIM)
    im.paste(raw, (32, 112))
    d.text((32, raw.height + 122), box_info, font=SUB, fill=INK)
    d.text((32, raw.height + 148), f"Actual native GDS: {variant}/6_final.gds | KLayout {klayout.__version__} | Text labels hidden",
           font=SUB, fill=DIM)
    im.save(file)


def render_layout(run, variant, period, prefix):
    src = run / "6_final.gds"
    layout = db.Layout()
    layout.read(str(src))
    tops = list(layout.top_cells())
    assert len(tops) == 1 and tops[0].name == "adder4"
    top = tops[0]
    box = top.dbbox()
    assert (box.left, box.bottom, box.right, box.top) == (0.0, 0.0, 100.0, 100.0)
    instances = list(top.each_inst())
    cells = Counter(i.cell.name for i in instances)
    logic_cell = next(i for i in instances if i.cell.name.startswith("DFFR"))
    bb = logic_cell.dbbox()
    margin = 2.5
    detail_box = db.DBox(bb.left - margin, bb.bottom - margin,
                         bb.right + margin, bb.top + margin)
    full_box = db.DBox(box.left - 2, box.bottom - 2, box.right + 2, box.top + 2)
    lv = lay.LayoutView()
    lv.load_layout(str(src), True)
    lv.resize(1400, 1000)
    lv.max_hier()
    lv.set_config("background-color", "#101828")
    lv.set_config("text-visible", "false")
    lv.set_config("grid-visible", "false")
    lv.commit_config()
    lv.zoom_fit()
    lv.update_content()
    for kind, view_box in (("layout", full_box), ("cell_detail", detail_box)):
        raw_png = lv.get_pixels_with_options(1400, 1000, 0, 2, 0, view_box).to_png_data()
        (OUT / f"adder4_{prefix}_{kind}_raw.png").write_bytes(raw_png)
        raw = Image.open(io.BytesIO(raw_png)).convert("RGB")
        if kind == "layout":
            txt = "Die bounding box: (0, 0) to (100, 100) um; same viewport for both clock periods"
        else:
            txt = (f"Actual {logic_cell.cell.name} instance; detail window "
                   f"({view_box.left:.3f}, {view_box.bottom:.3f}) to ({view_box.right:.3f}, {view_box.top:.3f}) um")
        labeled_layout(raw, OUT / f"adder4_{prefix}_{kind}.png", variant, period,
                       kind == "cell_detail", f"top {top.name}, 100 x 100 um die", txt)
    return {
        "variant": variant, "gds_sha256": sha(src), "top_cell": top.name,
        "dbu_um": layout.dbu, "layers": layout.layers(), "top_bbox_um": str(box),
        "top_instance_count": len(instances), "dffr_count": sum(v for k, v in cells.items() if k.startswith("DFFR")),
        "detail_cell": logic_cell.cell.name, "detail_cell_bbox_um": str(bb),
        "detail_view_bbox_um": str(detail_box),
    }


rows, layout_rows = [], []
for variant, period, prefix in (("clk_2p0", Decimal("2.0"), "2p0ns"),
                                ("clk_1p0", Decimal("1.0"), "1p0ns")):
    run = ROOT / variant
    remote_count = check_native(run)
    metrics = json.loads((run / "6_report.json").read_text(encoding="utf-8"), parse_float=Decimal)
    report = (run / "6_finish.rpt").read_text(encoding="utf-8")
    setup = Decimal(metrics["finish__timing__setup__ws"])
    hold = Decimal(metrics["finish__timing__hold__ws"])
    sc = int(metrics["finish__timing__drv__setup_violation_count"])
    hc = int(metrics["finish__timing__drv__hold_violation_count"])
    status = "PASS" if setup >= 0 and hold >= 0 and sc == 0 and hc == 0 else "FAIL"
    setup_block, s0, s1, rs, sts = global_section(report, "max")
    hold_block, h0, h1, rh, sth = global_section(report, "min")
    # Report prints only two decimal places; JSON supplies exact signed margin.
    assert abs(rs - setup) <= Decimal("0.0051") and abs(rh - hold) <= Decimal("0.0051")
    render_timing(setup_block, variant, period, prefix, "setup", setup, sc)
    render_timing(hold_block, variant, period, prefix, "hold", hold, hc)
    layout_rows.append(render_layout(run, variant, period, prefix))
    rows.append({
        "variant": variant, "clock_period_ns": str(period), "target_frequency_MHz": str(int(1000 / period)),
        "make_exit": 0, "setup_worst_signed_slack_ns": str(setup), "hold_worst_signed_slack_ns": str(hold),
        "setup_violations": sc, "hold_violations": hc, "timing_status": status,
        "global_setup_start": s0, "global_setup_end": s1,
        "global_hold_start": h0, "global_hold_end": h1,
        "report_path": f"{variant}/6_finish.rpt", "metrics_path": f"{variant}/6_report.json",
        "gds_path": f"{variant}/6_final.gds", "remote_evidence_hash_matches": remote_count,
    })
    print(variant, "setup", signed(setup), "hold", signed(hold), status)

# Check the actual used inputs, not just the pre-run planning copies.
a, b = (ROOT / v / "inputs" for v in ("clk_2p0", "clk_1p0"))
for file in ("adder4.v", "tb_adder4.v", "config.mk"):
    assert sha(a / file) == sha(b / file)
assert (a / "constraint.sdc").read_bytes().replace(
    b"set clk_period 2.0", b"set clk_period 1.0", 1
) == (b / "constraint.sdc").read_bytes()
for path, data in ((ROOT / "comparison_measured.csv", rows),
                   (OUT / "gds_layout_check.csv", layout_rows)):
    assert not path.exists()
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
        w.writeheader()
        w.writerows(data)
wheel = next(TOOL.glob("*.whl"))
(OUT / "render_environment.txt").write_text(
    f"KLayout Python {klayout.__version__}\nWheel: {wheel.name}\nSHA256: {sha(wheel)}\n"
    "Isolated TEMP extraction, no system install; visualization only. Native GDS and original reports unchanged.\n"
    "Timing figures are faithful text renders of actual global report sections plus exact JSON values.\n"
    "GDS images are KLayout headless pixel exports from actual native GDS, with title/source outside the rendered geometry.\n",
    encoding="utf-8")
with (OUT / "derived_sha256.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["file", "bytes", "sha256"])
    for p in sorted(OUT.iterdir()):
        if p.name != "derived_sha256.csv":
            w.writerow([p.name, p.stat().st_size, sha(p)])
print("Actual input difference verified; report evidence created:", OUT)
