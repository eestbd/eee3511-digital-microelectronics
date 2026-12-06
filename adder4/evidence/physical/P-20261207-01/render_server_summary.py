"""Render the server's actual functional log and measured timing comparison."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import csv
import hashlib
import os

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "report_evidence"
font_dir = Path(os.environ["WINDIR"]) / "Fonts"
title = ImageFont.truetype(str(font_dir / "arialbd.ttf"), 34)
sub = ImageFont.truetype(str(font_dir / "arial.ttf"), 22)
bold = ImageFont.truetype(str(font_dir / "arialbd.ttf"), 24)
mono = ImageFont.truetype(str(font_dir / "consola.ttf"), 24)
body = ImageFont.truetype(str(font_dir / "arial.ttf"), 24)
ink, muted, green = "#17324d", "#475569", "#166534"

log = (ROOT / "server_functional" / "simulation.log").read_text(encoding="utf-8")
lines = log.splitlines()
assert all(x in lines for x in ["PASS: 3 + 5 = 8", "PASS: 15 + 15 = 30", "ALL TESTS PASSED"])
assert "FAIL" not in log
sim_png = OUT / "adder4_sim_pass.png"
assert not sim_png.exists()
im = Image.new("RGB", (1540, 400), "white")
d = ImageDraw.Draw(im)
d.text((44, 25), "Adder4 | Official server functional simulation", font=title, fill=ink)
d.text((44, 76), "Actual saved Icarus vvp output | server_functional/simulation.log | exit = 0",
       font=sub, fill=muted)
for i, s in enumerate(lines):
    color = green if s.startswith(("PASS:", "ALL TESTS")) else ink
    d.text((44, 132 + i * 40), s, font=mono, fill=color)
im.save(sim_png)

with (ROOT / "comparison_measured.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
assert [r["variant"] for r in rows] == ["clk_2p0", "clk_1p0"]
table_png = OUT / "comparison_table.png"
assert not table_png.exists()
im = Image.new("RGB", (1700, 350), "white")
d = ImageDraw.Draw(im)
d.text((40, 21), "Adder4 | Measured post-route timing comparison", font=title, fill=ink)
d.text((40, 68), "Actual final global worst slack (ns) | same RTL, platform and constraints except clock period",
       font=sub, fill=muted)
xs = [40, 245, 440, 720, 1030, 1330]
headers = ["Variant", "Period / ns", "Target / MHz", "Setup / ns", "Hold / ns", "Timing"]
d.rectangle((30, 110, 1670, 158), fill="#e2e8f0")
for x, label in zip(xs, headers):
    d.text((x, 120), label, font=bold, fill=ink)
for i, r in enumerate(rows):
    y = 173 + i * 56
    values = [r["variant"], r["clock_period_ns"], r["target_frequency_MHz"],
              "+" + r["setup_worst_signed_slack_ns"] if not r["setup_worst_signed_slack_ns"].startswith("-") else r["setup_worst_signed_slack_ns"],
              "+" + r["hold_worst_signed_slack_ns"] if not r["hold_worst_signed_slack_ns"].startswith("-") else r["hold_worst_signed_slack_ns"],
              r["timing_status"]]
    for j, (x, value) in enumerate(zip(xs, values)):
        d.text((x, y), value, font=bold if j == 5 else body,
               fill=(green if r["timing_status"] == "PASS" else "#991b1b") if j == 5 else ink)
    d.line((30, y + 39, 1670, y + 39), fill="#cbd5e1")
d.text((40, 300), "Source: each variant's 6_finish.rpt and 6_report.json. Target frequency is not measured fmax.",
       font=sub, fill=muted)
im.save(table_png)
with (OUT / "derived_sha256.csv").open("a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    for p in (sim_png, table_png):
        w.writerow([p.name, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest()])
