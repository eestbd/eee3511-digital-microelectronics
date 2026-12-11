#!/usr/bin/env python3
"""Render a report-ready full native GDS view using the cached KLayout runtime.

Read-only visualization of a complete GDS archive. No installation and no
server, synthesis, rerouting, or GDS modification. Geometry is exported by
KLayout LayoutView from actual GDS, not reconstructed from a drawn schematic.

Usage:
 python -B render_gds.py --trial RAW_TRIAL_DIR --out DERIVED_DIR
 Optional --expected-top TOP (default booth_mac_seq), --tool-cache CACHE_DIR
"""
from __future__ import annotations
import argparse
from collections import Counter
import io
import json
import os
from pathlib import Path
import sys
from PIL import Image, ImageDraw
from analyze_trial import analyze, sha
from render_baseline import font, wrap_pixels

def setup_klayout(tool_cache):
    extracted = tool_cache / "extracted"
    wheels = list(tool_cache.glob("klayout-0.30.4*.whl"))
    if not extracted.is_dir() or len(wheels) != 1:
        raise RuntimeError(f"Expected existing extracted KLayout 0.30.4 cache plus unique wheel at {tool_cache}; no installation performed")
    sys.path.insert(0, str(extracted))
    import klayout
    import klayout.db as db
    import klayout.lay as lay
    if not klayout.__version__.startswith("0.30.4"):
        raise RuntimeError(f"Unexpected KLayout version {klayout.__version__}")
    if not Path(klayout.__file__).resolve().is_relative_to(extracted.resolve()):
        raise RuntimeError(f"KLayout import not from expected cache: {klayout.__file__}")
    return klayout, db, lay, wheels[0]

def box_dict(box):
    return {
        "left": box.left, "bottom": box.bottom,
        "right": box.right, "top": box.top,
        "width": box.right-box.left,
        "height": box.top-box.bottom,
    }

def labeled(raw, outpath, data, meta):
    title_font = font(42, bold=True)
    sub_font = font(25)
    body_font = font(24)
    foot_font = font(19)
    margin = 34
    width = raw.width + 2*margin
    box = meta["top_hierarchy_bbox_um"]
    title = f"{data['trial']} | Native GDS full layout"
    subtitle = (f"Top {meta['top_cell']} | target period {data['period_ns']} ns | "
                f"complete flow | timing {data['timing_status']}")
    subtitles = wrap_pixels(subtitle, sub_font, width-2*margin)
    base = [
        f"Top hierarchy bbox: ({box['left']:.6g}, {box['bottom']:.6g}) to ({box['right']:.6g}, {box['top']:.6g}) um",
        f"Top bbox dimensions: {box['width']:.9g} x {box['height']:.9g} um; DBU {meta['database_unit_um']:.9g} um",
        f"Unique layer/datatype entries: {meta['layer_count']}; direct top instance refs: {meta['direct_top_instance_refs']}",
    ]
    body_lines = [line for v in base for line in wrap_pixels(v, body_font, width-2*margin)]
    foot = (
        f"Actual GDS: {data['trial']}/6_final.gds | SHA-256 {meta['gds_sha256']}\n"
        f"KLayout Python {meta['klayout_version']} | all hierarchy levels shown, text and grid hidden, geometry unmodified.\n"
        "Hierarchy bounding box is a measured geometry extent, not necessarily an independently measured die outline."
    )
    foot_lines = wrap_pixels(foot, foot_font, width-2*margin)
    image_y = margin+60+len(subtitles)*32+14
    height = image_y+raw.height+22+32*len(body_lines)+12+25*len(foot_lines)+margin
    img = Image.new("RGB", (width, height), "#ffffff")
    d = ImageDraw.Draw(img)
    d.text((margin, margin), title, fill="#17324d", font=title_font)
    y = margin+60
    for txt in subtitles:
        d.text((margin, y), txt, fill="#475569", font=sub_font)
        y += 32
    img.paste(raw, (margin, image_y))
    y = image_y+raw.height+22
    for txt in body_lines:
        d.text((margin, y), txt, fill="#17324d", font=body_font)
        y += 32
    y += 12
    for txt in foot_lines:
        d.text((margin, y), txt, fill="#475569", font=foot_font)
        y += 25
    img.save(outpath,"PNG",dpi=(180,180))
    with Image.open(outpath) as check:
        check.verify()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--expected-top",default="booth_mac_seq")
    parser.add_argument("--tool-cache",type=Path,
                        default=Path(os.environ.get("TEMP","."))/"p3-klayout-20261207")
    args = parser.parse_args()
    trial, out, cache = args.trial.resolve(), args.out.resolve(), args.tool_cache.resolve()
    if out == trial or out.is_relative_to(trial):
        raise ValueError("Render output cannot be inside immutable raw trial archive")
    data = analyze(trial)
    if data["flow_status"] != "COMPLETE" or data["timing_status"] not in ("PASS","FAIL") or data["issues"]:
        raise RuntimeError(f"Raw archive is not complete / auditable: {data.get('issues')}")
    gds = trial / data["evidence"]["6_final.gds"]
    before = sha(gds)
    klayout, db, lay, wheel = setup_klayout(cache)
    layout = db.Layout()
    layout.read(str(gds))
    tops = list(layout.top_cells())
    if len(tops) != 1 or tops[0].name != args.expected_top:
        raise RuntimeError(f"Expected unique top {args.expected_top!r}; observed {[t.name for t in tops]}")
    top = tops[0]
    box = top.dbbox()
    dims = box_dict(box)
    if dims["width"] <= 0 or dims["height"] <= 0:
        raise RuntimeError(f"Empty GDS top geometry bbox: {box}")
    instances = list(top.each_inst())
    cell_types = Counter(inst.cell.name for inst in instances)
    layer_infos = [
        {"layer":li.layer,"datatype":li.datatype,"name":li.name}
        for li in layout.layer_infos()
    ]
    pad = max(dims["width"],dims["height"])*0.02
    viewbox = db.DBox(box.left-pad, box.bottom-pad, box.right+pad, box.top+pad)
    view = lay.LayoutView()
    view.load_layout(str(gds),True)
    view.resize(1600,1400)
    view.max_hier()
    view.set_config("background-color","#101828")
    view.set_config("text-visible","false")
    view.set_config("grid-visible","false")
    view.commit_config()
    view.zoom_fit()
    view.update_content()
    png_bytes = view.get_pixels_with_options(1600,1400,0,2,0,viewbox).to_png_data()
    raw = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    if raw.size != (1600,1400) or len(raw.getcolors(maxcolors=2) or []) == 1:
        raise RuntimeError("Unexpected blank or wrong-size layout image")
    meta = {
        "variant":data["trial"],
        "period_ns":data["period_ns"],
        "timing_status":data["timing_status"],
        "source_gds":str(gds),
        "source_gds_bytes":gds.stat().st_size,
        "gds_sha256":before,
        "top_cell":top.name,
        "top_hierarchy_bbox_um":dims,
        "database_unit_um":layout.dbu,
        "layer_count":len(layer_infos),
        "layer_infos":layer_infos,
        "direct_top_instance_refs":len(instances),
        "direct_top_instance_ref_type_counts":dict(sorted(cell_types.items())),
        "view_bbox_um":box_dict(viewbox),
        "view_pixels":[1600,1400],
        "klayout_version":klayout.__version__,
        "klayout_cached_wheel":wheel.name,
        "klayout_cached_wheel_sha256":sha(wheel),
        "native_evidence_manifest_sha256":data["integrity"]["manifest_sha256"],
        "native_manifest_hash_matches":data["integrity"]["matched"],
        "native_manifest_hash_entries":data["integrity"]["count"],
        "notes":[
            "Top instance ref counts are direct top references (not flattened array multiplicity).",
            "Top hierarchy bbox is a measured geometry extent; do not confuse it with design area or independently measured die dimensions.",
            "KLayout max hierarchy; grid/text suppressed; no GDS geometry was edited.",
        ],
    }
    out.mkdir(parents=True,exist_ok=True)
    raw_path = out / f"{data['trial']}_gds_layout_raw.png"
    labeled_path = out / f"{data['trial']}_gds_layout.png"
    json_path = out / f"{data['trial']}_gds_layout.json"
    if any(p.exists() for p in (raw_path,labeled_path,json_path)):
        raise FileExistsError("Previous GDS evidence exists; will not overwrite it")
    raw_path.write_bytes(png_bytes)
    labeled(raw,labeled_path,data,meta)
    with Image.open(raw_path) as im:
        im.verify()
    if sha(gds) != before or analyze(trial)["integrity"] != data["integrity"]:
        raise RuntimeError("Raw GDS or manifest changed during visualization")
    meta["post_render_gds_sha256"] = sha(gds)
    meta["raw_image_sha256"] = sha(raw_path)
    meta["labeled_image_sha256"] = sha(labeled_path)
    json_path.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(meta,ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
