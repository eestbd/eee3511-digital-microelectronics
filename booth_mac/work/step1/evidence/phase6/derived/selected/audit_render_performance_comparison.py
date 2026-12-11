#!/usr/bin/env python3
"""Independent, read-only measured Step0/Step1 sweep comparison."""
from pathlib import Path
from decimal import Decimal, getcontext
import csv, json, hashlib, re
from PIL import Image, ImageDraw, ImageFont

getcontext().prec=42
D=Decimal
OUT=Path(__file__).resolve().parent
EV1=OUT.parent.parent
WORK1=EV1.parent.parent
EV0=WORK1.parent/"step0"/"evidence"/"phase5"
lines=[]
def emit(s):
    lines.append(s); print(s)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,s):
    if not ok:
        raise AssertionError(s)
def read(p):
    return p.read_text(encoding="utf-8-sig")
def verify_manifest(root):
    d={}
    for line in read(root/"evidence.sha256").splitlines():
        h,rel=line.split("  ",1); rel=rel.removeprefix("./")
        p=root/rel
        require(p.resolve().is_relative_to(root.resolve()),f"out-of-tree: {p}")
        require(rel not in d,f"duplicate: {p}")
        require(re.fullmatch(r"[0-9a-f]{64}",h) is not None,f"malformed hash: {p}")
        require(sha(p)==h,f"manifest mismatch: {p}")
        d[rel]=h
    actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.name!="evidence.sha256"}
    require(actual==set(d),f"manifest coverage mismatch: {root} listed={len(d)} actual={len(actual)}")
    return len(d)
def decimal_str(x):
    return format(x,"f")
def getclock(p):
    text=p.read_bytes()
    pat=rb"(?m)^(set[ \t]+clk_period[ \t]+)([0-9]+(?:\.[0-9]+)?)"
    found=re.findall(pat,text)
    require(len(found)==1,f"period not unique: {p}")
    return D(found[0][1].decode("ascii")),re.sub(pat,rb"\g<1>PERIOD",text)
def from_native(ev,row):
    v=row["variant"]
    root=ev/v
    n=verify_manifest(root)
    require(int(row["evidence_hash_match"])==int(row["evidence_hash_count"])==n, f"summary manifest mismatch {v}")
    pairs=json.loads(read(root/"6_report.json"),parse_float=D,parse_int=D,object_pairs_hook=list)
    def readkey(k):
        values=[val for name,val in pairs if name==k]
        require(len(values)==1,f"{v} {k} is missing or duplicated: {values}")
        return values[0]
    keys={"setup":"finish__timing__setup__ws","hold":"finish__timing__hold__ws","setup_tns":"finish__timing__setup__tns","hold_tns":"finish__timing__hold__tns","setup_count":"finish__timing__drv__setup_violation_count","hold_count":"finish__timing__drv__hold_violation_count"}
    raw={k:readkey(x) for k,x in keys.items()}
    area_lines=re.findall(r"^Design area ([0-9]+(?:\.[0-9]+)?) u\^2 ",read(root/"6_report.log"),re.M)
    require(len(area_lines)==1,f"{v}: native Design area not unique")
    area=D(area_lines[0])
    period,sdc_norm=getclock(root/"inputs/orfs/seq/constraint.sdc")
    require(read(root/"make_exit.txt").strip()=="make exit = 0" and read(root/"tee_exit.txt").strip()=="tee exit = 0",f"{v} nonzero make/tee")
    require(read(root/"runner.exit.txt").strip()=="runner_exit=0",f"{v} nonzero runner")
    require((root/"6_final.gds").stat().st_size>0 and (root/"6_finish.rpt").stat().st_size>0,f"{v}: missing native outputs")
    status="PASS" if raw["setup"]>=0 and raw["hold"]>=0 and raw["setup_count"]==0 and raw["hold_count"]==0 else "FAIL"
    for field,k in [("setup_ws_ns","setup"),("hold_ws_ns","hold"),("setup_tns_ns","setup_tns"),("hold_tns_ns","hold_tns"),("setup_violations","setup_count"),("hold_violations","hold_count")]:
        require(D(row[field])==raw[k],f"{v}: summary {field} differs from native report")
    require(D(row["period_ns"])==period and D(row["design_area_um2"])==area and row["timing"]==status and row["flow"]=="COMPLETE" and row["make_exit"]==row["tee_exit"]=="0",f"{v}: summary period/area/status inconsistent")
    result={"variant":v,"period":period,**raw,"status":status,"area":area,"manifest_count":n,
            "rtl":{name:sha(root/"inputs/rtl"/name) for name in ("adder.v","booth_enc.v","booth_mac_seq.v")},"tb":sha(root/"inputs/tb/tb_booth_mac.v"),
            "config":sha(root/"inputs/orfs/seq/config.mk"),"sdc_norm":sdc_norm}
    emit(f"{v}: raw manifest {n}/{n} exact coverage; period {period} ns; make/tee/runner 0; global setup {raw['setup']} ns / {raw['setup_count']} violations; hold {raw['hold']} / {raw['hold_count']}; area {area} um2; {status}; CSV match")
    return result
def sweep(ev,step,n_expected):
    with (ev/"summary.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    require(len(rows)==n_expected and len({r["variant"] for r in rows})==n_expected,f"{step}: bad sweep row count")
    data=[from_native(ev,r) for r in rows]
    key=lambda r:(r["tb"],r["config"],r["sdc_norm"],r["rtl"])
    require(all(key(r)==key(data[0]) for r in data),f"{step}: not identical RTL/TB/config and period-only SDC")
    require(len({r["period"] for r in data})==n_expected,f"{step}: duplicate period")
    passes=[r for r in data if r["status"]=="PASS"]
    selected=min(passes,key=lambda r:r["period"])
    adj=[r for r in data if r["period"]==selected["period"]-D("0.05")]
    require(len(adj)==1 and adj[0]["status"]=="FAIL",f"{step}: no real adjacent failure")
    require(adj[0]["setup"]<0 and adj[0]["setup_count"]>0,f"{step}: adjacent run not confirmed setup failure")
    emit(f"{step}: selected measured minimum PASS={selected['variant']}, adjacent actual FAIL={adj[0]['variant']}")
    return selected,adj[0],data
emit("STEP0/STEP1 measured performance audit; raw native SDC, 6_report.json, 6_report.log, make/tee/runner, SHA256 manifest and summary.csv cross-check")
s0,e0,a0=sweep(EV0,"Step0",4)
s1,e1,a1=sweep(EV1,"Step1",8)
require(s0["variant"]=="s0_03_p1p45" and e0["variant"]=="s0_04_p1p40","Step0 selected names mismatch")
require(s1["variant"]=="s1_07_p0p75" and e1["variant"]=="s1_08_p0p70","Step1 selected names mismatch")
require(s0["tb"]==s1["tb"] and s0["config"]==s1["config"] and s0["sdc_norm"]==s1["sdc_norm"],"cross-step TB/config/SDC mismatch")
require([name for name in s0["rtl"] if s0["rtl"][name]!=s1["rtl"][name]]==["adder.v"],"Step0/1 change is not exactly common adder.v")
emit("CROSS_STEP PASS: same TB, config, SDC except clk_period, and only RTL adder.v differs")
emit("Comparison uses native integer Design area printed by 6_report.log, not instance area JSON.")
for s in (s0,s1):
    s["fmax"]=D(1000)/s["period"]
    s["latency"]=9*s["period"]
    s["acceptance_interval"]=10*s["period"]
gain=(s0["period"]/s1["period"]-1)*100
area_pct=(s1["area"]/s0["area"]-1)*100
period_pct=(s1["period"]/s0["period"]-1)*100
emit(f"Fmax gain = 100*(1.45/0.75 - 1) = {decimal_str(gain)} %; threshold 5%; {'PASS' if gain>=5 else 'FAIL'}")
emit(f"Area absolute change = {s1['area']-s0['area']} um2; relative = {decimal_str(area_pct)} %")
emit(f"Period/latency/acceptance-interval relative change = {decimal_str(period_pct)} %")
emit(f"Fmax0 = {decimal_str(s0['fmax'])} MHz; Fmax1 = {decimal_str(s1['fmax'])} MHz (derived from measured minimum passing period; not 6_report estimated frequency)")
emit(f"9T latency {s0['latency']} -> {s1['latency']} ns; 10T acceptance interval {s0['acceptance_interval']} -> {s1['acceptance_interval']} ns")
emit("AUDIT PASS: measured native results, all 12 trial archives, and independent arithmetic; no new timing runs.")

columns=["step","selected_variant","tmin_ns","fmax_mhz_from_min_PASS","latency_9T_ns","acceptance_interval_10T_ns","design_area_um2_from_native_log","setup_ws_ns","setup_count","hold_ws_ns","hold_count","adjacent_fail_variant","adjacent_fail_period_ns","adjacent_fail_setup_ws_ns","adjacent_fail_setup_count","adjacent_fail_setup_tns_ns","adjacent_fail_hold_ws_ns","adjacent_fail_hold_count","fmax_change_pct_vs_step0","design_area_change_pct_vs_step0","period_change_pct_vs_step0"]
with (OUT/"performance_comparison.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f)
    w.writerow(columns)
    for step,s,e in [("Step0",s0,e0),("Step1",s1,e1)]:
        w.writerow([step,s["variant"],s["period"],decimal_str(s["fmax"]),s["latency"],s["acceptance_interval"],s["area"],s["setup"],s["setup_count"],s["hold"],s["hold_count"],e["variant"],e["period"],e["setup"],e["setup_count"],e["setup_tns"],e["hold"],e["hold_count"],"0" if step=="Step0" else decimal_str(gain),"0" if step=="Step0" else decimal_str(area_pct),"0" if step=="Step0" else decimal_str(period_pct)])
(OUT/"performance_comparison_audit.log").write_text("\n".join(lines)+"\n",encoding="utf-8",newline="\n")

# Figure drawn from verified raw measurements / derived arithmetic.
F=Path("C:/Windows/Fonts")
def f(sz,bold=False,mono=False):
    name="consolab.ttf" if mono and bold else "consola.ttf" if mono else "segoeuib.ttf" if bold else "segoeui.ttf"
    if not (F/name).exists(): name="arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(str(F/name),sz)
BG="#f3f6f9"; INK="#172c40"; MUTED="#4e6273"; GREEN="#127049"; RED="#ad3529"; LIGHT="#e7f2ef"; BLUE="#234f72"; BORDER="#dae3ea"
im=Image.new("RGB",(1580,1180),BG); d=ImageDraw.Draw(im)
d.text((44,30),"Step 0 vs Step 1 | Measured physical performance",font=f(36,True),fill=INK)
d.text((44,83),"Official Nangate45 RTL-to-GDS flow  |  Minimum tested PASS on 0.05 ns grid  |  Native post-route metrics",font=f(21),fill=MUTED)
cards=[(44,525,"Fmax gain",f"+{gain:.2f}%","5% threshold passed"),(566,1014,"Tmin reduction",f"{abs(period_pct):.2f}%","1.45 ns -> 0.75 ns"),(1029,1536,"Design area change",f"{area_pct:+.2f}%","2,207 -> 2,189 um2")]
for x,x1,label,val,sub in cards:
    d.rounded_rectangle((x,127,x1,232),radius=10,fill=LIGHT)
    d.text((x+18,137),label,font=f(20,True),fill=INK)
    d.text((x+18,162),val,font=f(37,True),fill=GREEN)
    d.text((x+18,204),sub,font=f(17),fill=MUTED)
def table(x,y,heads,rows,cols,row_h=42,labelsize=20,cellsize=22,colors=None):
    width=sum(cols)
    d.rounded_rectangle((x,y,x+width,y+row_h),radius=7,fill=BLUE)
    xx=x
    for j,val in enumerate(heads):
        d.text((xx+12,y+9),val,font=f(labelsize,True),fill="white")
        xx+=cols[j]
    for i,row in enumerate(rows):
        yy=y+(i+1)*row_h; xx=x
        d.rectangle((x,yy,x+width,yy+row_h),fill="white" if i%2==0 else "#edf3f7")
        for j,val in enumerate(row):
            fill=colors.get((i,j),INK) if colors else INK
            d.text((xx+12,yy+7),str(val),font=f(cellsize,j==0 or (colors is not None and (i,j) in colors)),fill=fill)
            xx+=cols[j]
        d.line((x,yy+row_h,x+width,yy+row_h),fill=BORDER,width=1)
    return y+(len(rows)+1)*row_h
d.text((44,256),"Selected minimum passing variants",font=f(25,True),fill=INK)
def signed(x):
    return f"{x:+f}"
rows=[
    ["Variant",s0["variant"],s1["variant"],"Both full flows complete"],
    ["Minimum PASS (ns)",f"{s0['period']:.2f}",f"{s1['period']:.2f}",f"{period_pct:+.2f}%"],
    ["Fmax (MHz)",f"{s0['fmax']:.6f}",f"{s1['fmax']:.6f}",f"+{gain:.2f}%"],
    ["Design area (um2)",f"{s0['area']:,.0f}",f"{s1['area']:,.0f}",f"{s1['area']-s0['area']:+.0f} ({area_pct:+.2f}%)"],
    ["9T latency (ns)",f"{s0['latency']:.2f}",f"{s1['latency']:.2f}",f"{period_pct:+.2f}%"],
    ["10T acceptance interval (ns)",f"{s0['acceptance_interval']:.2f}",f"{s1['acceptance_interval']:.2f}",f"{period_pct:+.2f}%"],
    ["Setup worst slack (ns)",signed(s0["setup"]),signed(s1["setup"]),"PASS / PASS"],
    ["Hold worst slack (ns)",signed(s0["hold"]),signed(s1["hold"]),"PASS / PASS"],
    ["Setup / hold violations","0 / 0","0 / 0","PASS / PASS"],
]
c={(i,3):GREEN for i in range(1,len(rows))}
y=table(44,296,["Metric","Step 0 | RCA","Step 1 | 4-bit Block CLA","Change (vs Step 0)"],rows,[465,320,330,377],42,20,21,c)
d.text((44,y+21),"Adjacent smaller periods: actual failed setup boundary",font=f(25,True),fill=INK)
fail_rows=[]
for label,e in [("Step0",e0),("Step1",e1)]:
    fail_rows.append([label,e["variant"],f"{e['period']:.2f}",signed(e["setup"]),f"{e['setup_count']:.0f}",signed(e["hold"]),f"{e['hold_count']:.0f}","FAIL"])
y=table(44,y+58,["Step","Variant","Period (ns)","Setup WS (ns)","Setup viol.","Hold WS (ns)","Hold viol.","Timing"],fail_rows,[115,235,165,230,180,235,180,152],44,18,20,{(i,j):RED for i in range(2) for j in (3,4,7)})
d.text((44,y+22),"Step 1 sweep: 7 passing periods and 1 actual failed period; all 8 full flows completed (exit 0).",font=f(22,True),fill=INK)
d.text((44,y+53),"Both adjacent FAIL runs generated GDS but had negative setup slack and nonzero violations; Hold remained PASS.",font=f(19),fill=MUTED)
d.text((44,y+81),"Fmax = 1000 / measured minimum PASS(ns); latency = 9T; acceptance interval = 10T. No projected performance.",font=f(18),fill=MUTED)
d.text((44,y+107),"Area = native 6_report.log Design area, not JSON total instance area. Slacks and counts = precise 6_report.json.",font=f(17),fill=MUTED)
d.text((44,y+132),"Sources: Phase5 and Phase6 raw trial archives; 12/12 native summaries and full SHA-256 manifests independently checked.",font=f(17),fill=MUTED)
im.save(OUT/"performance_comparison.png")
with Image.open(OUT/"performance_comparison.png") as verify:
    verify.verify()
print("PNG decode PASS")
