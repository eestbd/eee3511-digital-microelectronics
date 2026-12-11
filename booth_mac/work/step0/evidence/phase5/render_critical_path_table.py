"""Render report-ready table from actual supplemental-STA-derived path CSV."""
import argparse
from pathlib import Path
import csv
from PIL import Image, ImageDraw, ImageFont

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    args = p.parse_args()
    data = list(csv.DictReader((args.base/"critical_path_paths.csv").open(encoding="utf-8")))
    chosen = [
        ("GLOBAL_MAX_SETUP", "1", "Global setup (DONE)"),
        ("GLOBAL_MAX_SETUP", "2", "Global near-critical"),
        ("GLOBAL_MIN_HOLD", "1", "Global hold"),
        ("CALC_PP_Q_TO_R", "1", "Targeted CALC Booth"),
        ("CALC_PP_S_TO_R", "1", "Targeted CALC S"),
        ("CALC_R_FEEDBACK", "1", "Targeted CALC feedback"),
        ("DONE_R_TO_RESULT", "1", "Targeted DONE R"),
        ("DONE_RESULT_FEEDBACK", "1", "Targeted DONE feedback"),
    ]
    rows = [(label, next(r for r in data if r["group"]==group and r["rank"]==rank))
            for group,rank,label in chosen]
    W,H = 2150,1030
    im = Image.new("RGB",(W,H),"white")
    draw = ImageDraw.Draw(im)
    fonts=Path("C:/Windows/Fonts")
    title=ImageFont.truetype(str(fonts/"segoeuib.ttf"),41)
    bold=ImageFont.truetype(str(fonts/"segoeuib.ttf"),27)
    regular=ImageFont.truetype(str(fonts/"segoeui.ttf"),27)
    mono=ImageFont.truetype(str(fonts/"consola.ttf"),27)
    note=ImageFont.truetype(str(fonts/"segoeui.ttf"),25)
    navy="#16344C"; blue="#235A82"; pale="#EDF3F8"; grid="#C7D2D9"
    draw.text((36,30),"Step 0 selected physical baseline — routed critical-path comparison",font=title,fill=navy)
    draw.text((36,91),"s0_03_p1p45 | Target 1.45 ns | Actual OpenROAD ODB/SDC/SPEF STA, six-decimal report_checks",font=regular,fill="#265469")
    xs=[36,390,760,971,1182,1393,1610,1815,2114]
    headers=["Reported group","Launch → capture","Arrival (ns)","Required (ns)","Slack (ns)","Cell arcs","Cell delay (ns)","Wire delay (ns)"]
    top,hh,rh=151,58,68
    draw.rectangle((xs[0],top,xs[-1],top+hh),fill=blue)
    for i,head in enumerate(headers):
        draw.text((xs[i]+12,top+13),head,fill="white",font=bold)
    for i,(label,row) in enumerate(rows):
        y=top+hh+i*rh
        color = "#D9EAFB" if i==0 else ("#F8FBFC" if i%2==0 else pale)
        draw.rectangle((xs[0],y,xs[-1],y+rh),fill=color)
        path=row["startpoint"].split("$")[0]+" → "+row["endpoint"].split("$")[0]
        vals=[label,path,row["arrival_ns"],row["required_ns"],"+"+row["slack_ns"],row["comb_arc_count"],row["comb_logic_ns"],row["wire_ns"]]
        for col,val in enumerate(vals):
            font=bold if i==0 and col<2 else (regular if col<2 else mono)
            tw=draw.textlength(val,font=font)
            x=xs[col]+12 if col<2 else (xs[col]+xs[col+1]-tw)//2
            assert x+tw<=xs[col+1]-5,(col,val,tw)
            draw.text((x,y+19),val,font=font,fill=navy if col!=4 else "#1B7451")
        draw.line((xs[0],y+rh,xs[-1],y+rh),fill=grid,width=2)
    y=top+hh+len(rows)*rh
    for x in xs:
        draw.line((x,top+hh,x,y),fill=grid,width=2)
    draw.text((36,y+27),"Exact official 6_report.json: setup +0.00155953 ns, hold +0.111559 ns; both final violation counts = 0.",font=note,fill=navy)
    draw.text((36,y+66),"Worst setup: 82 combinational cell arcs (1.257347 ns), 83 interconnect arcs (0.046474 ns); separate clock→Q = 0.112729 ns.",font=note,fill=navy)
    draw.text((36,y+105),"Delay sums use incremental pin rows after launch Q, excluding launch/capture clock latencies. Raw STA: s0_03_p1p45_sta_01/critical_paths.log",font=note,fill=navy)
    draw.text((36,y+144),"Do not interpret targeted paths as separate timing criteria. Global DONE is limiting; CALC Booth path is near-critical (+0.022632 ns).",font=note,fill=navy)
    dest=args.base/"derived"/"baseline"/"critical_path_comparison.png"
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists(): raise FileExistsError(dest)
    im.save(dest)
    print(dest, im.size)

if __name__=="__main__":
    main()
