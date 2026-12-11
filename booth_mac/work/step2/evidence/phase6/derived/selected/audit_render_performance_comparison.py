#!/usr/bin/env python3
"""Independent measured Step0/1/2 comparison; writes derived CSV/log/PNG only.
Run only after the sweep and selected trial supplemental read-only STA are archived.
Usage: python audit_render_performance_comparison.py --selected VARIANT --sta VARIANT_sta_NN
"""
from pathlib import Path
from decimal import Decimal, getcontext
import argparse, csv, json, hashlib, re
from PIL import Image, ImageDraw, ImageFont

getcontext().prec=42
D=Decimal
OUT=Path(__file__).resolve().parent
EV2=OUT.parent.parent
WORK2=EV2.parent.parent
EV0=WORK2.parent/"step0"/"evidence"/"phase5"
EV1=WORK2.parent/"step1"/"evidence"/"phase6"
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
    status="PASS" if raw["setup"]>=0 and raw["hold"]>=0 and raw["setup_count"]==0 and raw["hold_count"]==0 and raw["setup_tns"]==0 and raw["hold_tns"]==0 else "FAIL"
    for field,k in [("setup_ws_ns","setup"),("hold_ws_ns","hold"),("setup_tns_ns","setup_tns"),("hold_tns_ns","hold_tns"),("setup_violations","setup_count"),("hold_violations","hold_count")]:
        require(D(row[field])==raw[k],f"{v}: summary {field} differs from native report")
    require(D(row["period_ns"])==period and D(row["design_area_um2"])==area and row["timing"]==status and row["flow"]=="COMPLETE" and row["make_exit"]==row["tee_exit"]=="0",f"{v}: summary period/area/status inconsistent")
    result={"variant":v,"period":period,**raw,"status":status,"area":area,"manifest_count":n,
            "rtl":{name:sha(root/"inputs/rtl"/name) for name in ("adder.v","booth_enc.v","booth_mac_seq.v")},"tb":sha(root/"inputs/tb/tb_booth_mac.v"),
            "config":sha(root/"inputs/orfs/seq/config.mk"),"sdc_norm":sdc_norm, "env":sha(root/"environment.log"),"root":root}
    emit(f"{v}: raw manifest {n}/{n} exact coverage; period {period} ns; make/tee/runner 0; global setup {raw['setup']} ns / {raw['setup_count']} violations; hold {raw['hold']} / {raw['hold_count']}; area {area} um2; {status}; CSV match")
    return result

def sweep(ev,step,n_expected=None,selected_name=None):
    with (ev/"summary.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    require(rows and len({r["variant"] for r in rows})==len(rows),f"{step}: empty or duplicate trial rows")
    require(n_expected is None or len(rows)==n_expected,f"{step}: changed parent trial count")
    actual={p.name for p in ev.iterdir() if p.is_dir() and re.fullmatch(r"s[012]_[0-9]+_p[0-9]+p[0-9]{2}(?:_retry[0-9]+)?",p.name)}
    require(actual=={r["variant"] for r in rows},f"{step}: raw trial inventory differs from summary")
    data=[]
    excluded=[]
    for row in rows:
        if row["flow"]=="COMPLETE" and row["timing"] in ("PASS","FAIL"):
            data.append(from_native(ev,row))
        else:
            n=verify_manifest(ev/row["variant"])
            excluded.append(row)
            emit(f"{row['variant']}: ARCHIVED ATTEMPT {row['flow']}/{row['timing']}; {n}/{n} SHA coverage; excluded from timing boundary, not a timing FAIL")
    require(data,f"{step}: no admitted native timing evidence")
    key=lambda r:(r["tb"],r["config"],r["env"],r["sdc_norm"],r["rtl"])
    require(all(key(r)==key(data[0]) for r in data),f"{step}: not identical RTL/TB/config/environment and period-only SDC")
    require(all(r["period"] % D("0.05")==0 for r in data),f"{step}: off-grid period")
    passes=[r for r in data if r["status"]=="PASS"]
    require(passes,f"{step}: no admitted Timing PASS")
    m=min(r["period"] for r in passes)
    smallest=[r for r in passes if r["period"]==m]
    require(selected_name is not None or len(smallest)==1,f"{step}: choose which equal minimum variant was selected")
    selected=next((r for r in smallest if r["variant"]==selected_name),None) if selected_name else smallest[0]
    require(selected is not None,f"{step}: selected variant is not a minimum observed Timing PASS")
    adj=[r for r in data if r["period"]==m-D("0.05")]
    require(adj and all(r["status"]=="FAIL" for r in adj),f"{step}: no actual adjacent lower timing failure")
    require(all(r["setup"]<0 or r["hold"]<0 or r["setup_count"]>0 or r["hold_count"]>0 for r in adj),
            f"{step}: adjacent failure lacks signed slack/count violation")
    emit(f"{step}: minimum tested PASS={selected['variant']}; actual adjacent lower FAIL(s)={','.join(a['variant'] for a in adj)}; complete PASS/FAIL={len(data)}, excluded={len(excluded)}")
    return selected,adj[0],data,excluded

def audit_sta(selected,sta_name):
    require(re.fullmatch(re.escape(selected["variant"])+r"_sta_[0-9]+",sta_name) is not None,"Wrong supplemental selected trial tag")
    sta=EV2/sta_name
    n=verify_manifest(sta)
    require(n==9,f"Unexpected supplemental archive count: {n}")
    require(read(sta/"sta_exit.txt").splitlines()==["openroad exit = 0","tee exit = 0"],"Supplemental OpenROAD/tee failed")
    require(read(sta/"runner.exit.txt").strip()=="runner_exit=0","Supplemental runner failed")
    log=read(sta/"critical_paths.log")
    require(log.splitlines().count("SUPPLEMENTAL FINAL POST-ROUTE STA VARIANT="+selected["variant"])==1 and log.splitlines().count("SUPPLEMENTAL_STA_COMPLETE")==1,
            "Supplemental STA did not capture selected variant to completion")
    expected={"6_final.odb":selected["root"]/"final_native/6_final.odb","6_final.sdc":selected["root"]/"final_native/6_final.sdc",
              "6_final.spef":selected["root"]/"final_native/6_final.spef","critical_paths.tcl":sta/"critical_paths.tcl"}
    seen=set()
    for row in read(sta/"inputs_sha256.log").splitlines():
        h,remote=row.split("  ",1)
        name=remote.rsplit("/",1)[-1]
        require(name in expected and name not in seen,f"Unexpected supplemental input: {name}")
        require(sha(expected[name])==h,f"Supplemental input hash mismatch: {name}")
        if name!="critical_paths.tcl":
            require(remote.endswith("/"+selected["variant"]+"/final_native/"+name),f"Supplemental source variant mismatch: {remote}")
        seen.add(name)
    require(seen==set(expected),"Supplemental input hash inventory incomplete")
    # The supplemental report displays 6 decimal places, whereas JSON is more precise.
    # Compare GLOBAL_MAX_SETUP/GLOBAL_MIN_HOLD first printed path slack with tolerance 0.000001 ns.
    for heading,key in (("GLOBAL_MAX_SETUP","setup"),("GLOBAL_MIN_HOLD","hold")):
        section=re.search(r"(?ms)^===== "+heading+r"[^\n]* =====\n(.*?)(?=^===== |\Z)",log)
        require(section is not None,f"Supplemental section not found: {heading}")
        m=re.search(r"([+-]?\d+(?:\.\d+)?)\s+slack \((?:MET|VIOLATED)\)",section.group(1))
        require(m is not None,f"Supplemental {heading} slack not found")
        actual=D(m.group(1))
        require(abs(actual-selected[key])<=D("0.000001"),f"Supplemental {heading} slack differs from native JSON: {actual}/{selected[key]}")
        emit(f"Supplemental {heading} slack={actual}, native JSON={selected[key]}, agreement within 0.000001 ns")
    emit(f"Supplemental selected archive {n}/{n}; ODB/SDC/SPEF + Tcl hashes 4/4, exit 0; read-only STA")

FIELDS={"setup_ws":"__timing__setup__ws","setup_tns":"__timing__setup__tns","setup_count":"__timing__drv__setup_violation_count",
        "hold_ws":"__timing__hold__ws","hold_tns":"__timing__hold__tns","hold_count":"__timing__drv__hold_violation_count"}
def stage_audit(step,row):
    """Keep duplicate key values and mark missing/conflict; never convert missing to zero."""
    out=[]
    stage_logs=row["root"]/"stage_logs"
    for p in sorted(stage_logs.glob("*.json")):
        pairs=json.loads(read(p),parse_float=D,parse_int=D,object_pairs_hook=list)
        values={}
        for field,suffix in FIELDS.items():
            matches=[v for k,v in pairs if k.endswith(suffix)]
            if not matches:
                values[field]="NOT_REPORTED"
            elif any(not isinstance(v,D) for v in matches):
                values[field]="INVALID"
            elif len(set(matches))>1:
                values[field]="CONFLICT:"+",".join(str(v) for v in matches)
            else:
                values[field]=matches[0]
            if len(matches)>1:
                emit(f"STAGE_DUPLICATES {row['variant']} {p.name} {field}: {matches}")
        out.append({"step":step,"variant":row["variant"],"stage":p.name,**values})
    require(out,f"No stage JSON evidence {row['variant']}")
    finals=[r for r in out if r["stage"]=="6_report.json"]
    require(len(finals)==1 and sha(stage_logs/"6_report.json")==sha(row["root"]/"6_report.json"),f"Final stage JSON not exact native archive copy {row['variant']}")
    for f in FIELDS:
        actual_key=f.replace("_ws","") if f.endswith("_ws") else f
        require(finals[0][f]==row[actual_key],f"Final stage/native mismatch {row['variant']} {f}")
    for kind in ("setup","hold"):
        neg=[r["stage"] for r in out if isinstance(r[kind+"_ws"],D) and r[kind+"_ws"]<0]
        pos=[r["stage"] for r in out if isinstance(r[kind+"_count"],D) and r[kind+"_count"]>0]
        missing=[r["stage"] for r in out if any(not isinstance(r[kind+suffix],D) for suffix in ("_ws","_tns","_count"))]
        emit(f"STAGE {row['variant']} {kind.upper()} negative slack at {neg or 'NONE OBSERVED'}; positive violation count at {pos or 'NONE OBSERVED'}; missing/conflicting field stages={missing or 'NONE OBSERVED'}")
    return out

F=Path("C:/Windows/Fonts")
def font(sz,bold=False,mono=False):
    name="consolab.ttf" if mono and bold else "consola.ttf" if mono else "segoeuib.ttf" if bold else "segoeui.ttf"
    if not (F/name).exists(): name="arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(str(F/name),sz)
BG="#f3f6f9"; INK="#172c40"; MUTED="#4e6273"; GREEN="#127049"; RED="#ad3529"; LIGHT="#e7f2ef"; BLUE="#234f72"; BORDER="#dae3ea"
def canvas(w,h,title,subtitle):
    im=Image.new("RGB",(w,h),BG)
    d=ImageDraw.Draw(im)
    d.text((44,30),title,font=font(36,True),fill=INK)
    d.text((44,83),subtitle,font=font(21),fill=MUTED)
    return im,d
def table(d,x,y,heads,rows,cols,row_h=42,labelsize=20,cellsize=22,colors=None):
    width=sum(cols)
    d.rounded_rectangle((x,y,x+width,y+row_h),radius=7,fill=BLUE)
    xx=x
    for j,val in enumerate(heads):
        d.text((xx+12,y+9),val,font=font(labelsize,True),fill="white")
        xx+=cols[j]
    for i,row in enumerate(rows):
        yy=y+(i+1)*row_h; xx=x
        d.rectangle((x,yy,x+width,yy+row_h),fill="white" if i%2==0 else "#edf3f7")
        for j,val in enumerate(row):
            fill=colors.get((i,j),INK) if colors else INK
            d.text((xx+12,yy+7),str(val),font=font(cellsize,j==0 or (colors is not None and (i,j) in colors)),fill=fill)
            xx+=cols[j]
        d.line((x,yy+row_h,x+width,yy+row_h),fill=BORDER,width=1)
    return y+(len(rows)+1)*row_h
def save(im,name):
    p=OUT/name
    im.save(p)
    with Image.open(p) as verify:
        verify.verify()
    emit(f"PNG DECODE PASS {name}")
def signed(x):
    return f"{x:+f}"
def stage_display(x):
    if isinstance(x,D):
        return str(x)
    return {"NOT_REPORTED":"N/R","INVALID":"INVALID"}.get(x,"CONFLICT")

def render_perf(selected,adjacent,all_data,excluded,gain,area_pct,period_pct):
    s0,s1,s2=selected
    im,d=canvas(1690,1160,"Step 0 / 1 / 2 | Measured physical performance",
        "Official Nangate45 flow | 0.05 ns minimum tested PASS & adjacent actual FAIL | native post-route measurements")
    cards=[(44,555,"Fmax change vs Step 1",f"{gain:+.2f}%","5% threshold "+("passed" if gain>=5 else "not met"),GREEN if gain>=5 else RED),
           (570,1090,"Tmin change vs Step 1",f"{period_pct:+.2f}%",f"{s1['period']:.2f} ns -> {s2['period']:.2f} ns",GREEN if period_pct<0 else RED),
           (1105,1646,"Design area change vs Step 1",f"{area_pct:+.2f}%",f"{s1['area']:,.0f} -> {s2['area']:,.0f} um2",INK)]
    for x,x1,label,val,sub,color in cards:
        d.rounded_rectangle((x,127,x1,232),radius=10,fill=LIGHT)
        d.text((x+18,137),label,font=font(20,True),fill=INK)
        d.text((x+18,162),val,font=font(37,True),fill=color)
        d.text((x+18,204),sub,font=font(17),fill=MUTED)
    d.text((44,256),"Minimum passing variants and exact native timing",font=font(25,True),fill=INK)
    rows=[
        ["Variant",*[a["variant"] for a in selected],"Measured candidate"],
        ["Minimum PASS (ns)",*[f'{a["period"]:.2f}' for a in selected],f"{period_pct:+.2f}%"],
        ["Fmax (MHz)",*[f'{a["fmax"]:.3f}' for a in selected],f"{gain:+.2f}%"],
        ["Design area (um2)",*[f'{a["area"]:,.0f}' for a in selected],f"{s2['area']-s1['area']:+.0f} ({area_pct:+.2f}%)"],
        ["9T latency (ns)",*[f'{a["latency"]:.2f}' for a in selected],f"{period_pct:+.2f}%"],
        ["10T acceptance interval (ns)",*[f'{a["acceptance_interval"]:.2f}' for a in selected],f"{period_pct:+.2f}%"],
        ["Setup worst slack (ns)",*[signed(a["setup"]) for a in selected],"All PASS"],
        ["Hold worst slack (ns)",*[signed(a["hold"]) for a in selected],"All PASS"],
        ["Setup / hold violations",*[f'{a["setup_count"]} / {a["hold_count"]}' for a in selected],"All PASS"],
    ]
    y=table(d,44,296,["Metric","Step 0 | RCA","Step 1 | Block CLA","Step 2 | BK prefix","Delta vs Step 1"],rows,[430,265,295,305,307],42,18,20,{(i,4):GREEN for i in (6,7,8)})
    d.text((44,y+21),"Adjacent smaller periods: actual failed timing boundary",font=font(25,True),fill=INK)
    failures=[]
    colors={}
    for i,e in enumerate(adjacent):
        failures.append([f"Step {i}",e["variant"],f'{e["period"]:.2f}',signed(e["setup"]),str(e["setup_count"]),signed(e["hold"]),str(e["hold_count"]),"FAIL"])
        for j,k in ((3,"setup"),(5,"hold")):
            colors[i,j]=RED if e[k]<0 else GREEN
        for j,k in ((4,"setup_count"),(6,"hold_count")):
            colors[i,j]=RED if e[k]>0 else GREEN
        colors[i,7]=RED
    y=table(d,44,y+58,["Step","Variant","Period (ns)","Setup WS (ns)","Setup viol.","Hold WS (ns)","Hold viol.","Timing"],failures,[115,260,150,240,190,245,190,212],44,18,19,colors)
    n=len(all_data[2]); passed=sum(r["status"]=="PASS" for r in all_data[2])
    d.text((44,y+20),f"Step 2: {n} admitted complete native timing trials ({passed} PASS / {n-passed} FAIL); {len(excluded[2])} excluded attempts.",font=font(21,True),fill=INK)
    d.text((44,y+50),"Fmax = 1000 / measured minimum PASS(ns); 9T latency and 10T acceptance interval use that measured period.",font=font(18),fill=MUTED)
    d.text((44,y+76),"Area is native Design area from 6_report.log. Slacks/counts/TNS use native 6_report.json; no inference from GDS existence.",font=font(18),fill=MUTED)
    d.text((44,y+102),f"Sources: {sum(len(x) for x in all_data)} admitted native summaries and exact raw manifests; Step 2 supplementary STA bound to selected ODB/SDC/SPEF.",font=font(17),fill=MUTED)
    decision="Recognition: Step 2 candidate NOT ADOPTED (<5% gain); last accepted performance remains Step 1." if gain<5 else "Recognition: Step 2 meets numerical 5% threshold; adoption also requires G4 / G6 and preservation PASS."
    d.text((44,y+132),decision,font=font(19,True),fill=RED if gain<5 else GREEN)
    save(im,"performance_comparison.png")

def render_stage(s,stage_rows):
    p=s["variant"]
    rows=[r for r in stage_rows if r["variant"]==p]
    im,d=canvas(1550,250+len(rows)*37+100,
                f"Step 2 | {p} timing by stage",
                f"Native stage JSON signed slack, TNS and violation counts | final post-route verdict {s['status']}")
    colors={}
    data=[]
    names=["setup_ws","setup_tns","setup_count","hold_ws","hold_tns","hold_count"]
    for i,r in enumerate(rows):
        data.append([r["stage"],*(stage_display(r[k]) for k in names)])
        for j,k in enumerate(names,1):
            val=r[k]
            if not isinstance(val,D):
                colors[i,j]=MUTED
                continue
            bad=val>0 if k.endswith("_count") else val<0
            if bad:
                colors[i,j]=RED
            elif r["stage"]=="6_report.json":
                colors[i,j]=GREEN
    y=table(d,44,140,["Native JSON","Setup WS (ns)","Setup TNS (ns)","Setup viol.","Hold WS (ns)","Hold TNS (ns)","Hold viol."],data,[380,190,190,155,190,190,167],37,17,18,colors)
    d.text((44,y+24),"N/R = not reported, not zero. Missing/conflicting/invalid values do not establish stage timing.",font=font(20,True),fill=INK)
    d.text((44,y+58),"Stage estimates need not agree with final extracted timing; only 6_report.json determines final status.",font=font(18),fill=MUTED)
    d.text((44,y+85),"Final-stage 6_report.json exact hash matches the top-level native report archive.",font=font(17),fill=MUTED)
    save(im,p+"_stage_timing.png")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selected",required=True)
    parser.add_argument("--sta",required=True)
    args=parser.parse_args()
    emit("STEP0/STEP1/STEP2 measured physical comparison; all values reparsed from native sealed archives.")
    s0,e0,a0,x0=sweep(EV0,"Step0",4,"s0_03_p1p45")
    s1,e1,a1,x1=sweep(EV1,"Step1",8,"s1_07_p0p75")
    s2,e2,a2,x2=sweep(EV2,"Step2",selected_name=args.selected)
    require(e0["variant"]=="s0_04_p1p40" and e1["variant"]=="s1_08_p0p70","Historical boundary variant changed")
    require(sha(s1["root"]/"evidence.sha256")=="d03cf0e80762d03743bc52c653e6c4e2947ec4155b4690d3ae3c2d11e5f7b64c","Selected Step1 archive seal mismatch")
    selected=[s0,s1,s2]; adjacent=[e0,e1,e2]
    for prev,curr in ((s0,s1),(s1,s2)):
        require(all(prev[k]==curr[k] for k in ("tb","config","sdc_norm","env")),"Cross-step TB/config/SDC/environment mismatch")
        require([name for name in prev["rtl"] if prev["rtl"][name]!=curr["rtl"][name]]==["adder.v"],"Cross-step change not exactly common adder.v")
    emit("CROSS_STEP PASS same TB/config/environment, period-only SDC, only adder.v changes per Step")
    audit_sta(s2,args.sta)
    for r in selected:
        r["fmax"]=D(1000)/r["period"]
        r["latency"]=9*r["period"]
        r["acceptance_interval"]=10*r["period"]
    pct=lambda a,b:(b/a-1)*100
    gain=pct(s1["fmax"],s2["fmax"])
    area_pct=pct(s1["area"],s2["area"])
    period_pct=pct(s1["period"],s2["period"])
    emit(f"Step2 measured fmax gain vs Step1 {decimal_str(gain)}% (5% threshold {'PASS' if gain>=5 else 'NOT MET'}); area delta {s2['area']-s1['area']} um2 ({decimal_str(area_pct)}%); period delta {decimal_str(period_pct)}%")
    emit("RECOGNITION: CANDIDATE_NOT_ADOPTED_5PCT; accepted parent remains Step1." if gain<5 else "RECOGNITION: NUMERICAL_THRESHOLD_MET; adoption additionally requires G4/G6 and preservation PASS.")
    emit(f"Step2 vs Step0 measured fmax gain {decimal_str(pct(s0['fmax'],s2['fmax']))}%; area delta {decimal_str(pct(s0['area'],s2['area']))}%")
    stage_rows=[]
    for step,rs in zip(("Step0","Step1","Step2"),(a0,a1,a2)):
        for r in rs:
            stage_rows.extend(stage_audit(step,r))
    cols=["step","selected_variant","tmin_ns","fmax_mhz_from_min_PASS","latency_9T_ns","acceptance_interval_10T_ns","design_area_um2_from_native_log",
          "setup_ws_ns","setup_count","setup_tns_ns","hold_ws_ns","hold_count","hold_tns_ns","adjacent_fail_variant","adjacent_fail_period_ns",
          "adjacent_fail_setup_ws_ns","adjacent_fail_setup_count","adjacent_fail_setup_tns_ns","adjacent_fail_hold_ws_ns","adjacent_fail_hold_count","adjacent_fail_hold_tns_ns",
          "fmax_change_pct_vs_prev","area_change_pct_vs_prev","period_change_pct_vs_prev","fmax_change_pct_vs_step0","area_change_pct_vs_step0","period_change_pct_vs_step0","recognition_status"]
    with (OUT/"performance_comparison.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f)
        w.writerow(cols)
        for i,(r,e) in enumerate(zip(selected,adjacent)):
            prev=selected[max(0,i-1)]
            raw=lambda q:[q["setup"],q["setup_count"],q["setup_tns"],q["hold"],q["hold_count"],q["hold_tns"]]
            deltas=lambda ref:[pct(ref[k],r[k]) for k in ("fmax","area","period")]
            w.writerow([f"Step{i}",r["variant"],r["period"],decimal_str(r["fmax"]),r["latency"],r["acceptance_interval"],r["area"],*raw(r),e["variant"],e["period"],*raw(e),*deltas(prev),*deltas(s0), ("HISTORICALLY_ACCEPTED" if i<2 else "CANDIDATE_NOT_ADOPTED_5PCT" if gain<5 else "NUMERICAL_THRESHOLD_MET")])
    with (OUT/"timing_stage_audit.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["step","variant","stage",*FIELDS])
        w.writeheader()
        w.writerows(stage_rows)
    render_perf(selected,adjacent,[a0,a1,a2],[x0,x1,x2],gain,area_pct,period_pct)
    for r in (s2,e2):
        render_stage(r,stage_rows)
    emit("AUDIT PASS: admitted measured native reports, stage exact copies and supplemental archive verified. Not new timing runs or a claim of improvement when the 5% threshold is not met.")
    (OUT/"performance_comparison_audit.log").write_text("\n".join(lines)+"\n",encoding="utf-8",newline="\n")

if __name__=="__main__":
    main()
