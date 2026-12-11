#!/usr/bin/env python3
"""Read-only audit of downloaded Step3 functional simulation; derive report images.

This script never invokes simulation/servers and writes only its own output
directory: step3/evidence/phase6/derived/functional.
"""
from pathlib import Path
import hashlib
import re
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
EV = OUT.parent.parent
STEP3 = EV.parent.parent
STEP2 = STEP3.parent / "step2"
STEP0 = STEP3.parent / "step0"
RAW = EV / "functional"
BASE = STEP2 / "evidence" / "phase6" / "functional"
STEP0_BASE = STEP0 / "evidence" / "phase4" / "run_01"
PARENT_RUN = STEP2 / "evidence" / "phase6" / "s2_02_p0p70"
PARENT = PARENT_RUN / "inputs"
SNAP = RAW / "inputs"
lines = []
def log(s):
    lines.append(s)
    print(s)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def want(ok, descr):
    if not ok:
        raise AssertionError(descr)
def read(p):
    return p.read_text(encoding="utf-8-sig")
def manifest(p):
    d = {}
    for line in read(p).splitlines():
        h, rel = line.split("  ", 1)
        rel = rel.removeprefix("./")
        want(bool(re.fullmatch("[0-9a-f]{64}",h)), f"SHA format: {line}")
        want(rel not in d, f"Duplicate manifest path: {rel}")
        d[rel] = h
    return d
def same(a,b):
    return a.read_bytes() == b.read_bytes()

def audit_archive(root, count, pinned, label):
    manifest_path = root/"evidence.sha256"
    want(pinned is None or sha(manifest_path)==pinned, f"{label} raw manifest hash changed")
    m = manifest(manifest_path)
    want(len(m)==count, f"{label} raw manifest count unexpected")
    paths = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.name != "evidence.sha256"}
    want(set(m)==paths, f"{label} raw manifest coverage mismatch: listed only={set(m)-paths}, actual only={paths-set(m)}")
    for rel, h in m.items():
        p = root/rel
        want(p.resolve().is_relative_to(root.resolve()), f"out-of-tree manifest path: {p}")
        want(sha(p)==h, f"{label} raw artifact mismatch: {rel}")
    log(f"{label}_EVIDENCE_SHA256 PASS {len(m)}/{len(m)}; exact coverage; actual manifest {sha(manifest_path)}")
    return m

log("STEP3 G4 FUNCTIONAL AUDIT - downloaded actual logs only; no simulation rerun")
m = audit_archive(RAW,66,None,"RAW")
audit_archive(BASE,55,"f26e69c791f792b2e3f3d29e317eac4bb4a6121cd3a17f04ed451fbd74c09bbf","PARENT_FUNCTIONAL")
audit_archive(PARENT_RUN,97,"eb1af3c0aee28218d8c0547fd4258fe6d7b0164dc66132ecbdeb80774502b4ce","PARENT_SELECTED")
active_m = manifest(EV/"expected_step3_inputs.sha256")
want(same(SNAP/"expected_step3_inputs.sha256",EV/"expected_step3_inputs.sha256"),"expected_step3_inputs snapshot mismatch")
expected_active = {"rtl/adder.v","rtl/booth_enc.v","rtl/booth_mac_seq.v","tb/tb_booth_mac.v","orfs/seq/config.mk"}
want(set(active_m)==expected_active,"active manifest unexpected files")
for rel,h in active_m.items():
    want(sha(SNAP/rel)==h and sha(STEP3/rel)==h,f"active/archive mismatch: {rel}")
log("ACTIVE_FUNCTIONAL_INPUTS PASS 5/5 (Step3 active and downloaded snapshot)")
par_m = manifest(EV/"parent_inputs.sha256")
want(set(par_m)==expected_active|{"orfs/seq/constraint.sdc"},"parent manifest unexpected files")
diff=[]
for rel,h in par_m.items():
    want(sha(PARENT/rel)==h, f"Step2 selected input changed: {rel}")
    if sha(SNAP/rel)!=h:
        diff.append(rel)
want(diff==["rtl/booth_mac_seq.v"],f"Step2->Step3 functional inputs differ in unexpected files: {diff}")
want(same(SNAP/"orfs/seq/constraint.sdc",EV/"reference/constraint_parent.sdc"),"functional archive SDC not selected Step2 copy")
log("PARENT_SELECTED_INPUTS PASS 6/6 intact; exactly rtl/booth_mac_seq.v differs in Step3 archive")
log("PARENT_ADDER_SHA256 "+par_m["rtl/adder.v"])
log("STEP3_ADDER_SHA256 "+active_m["rtl/adder.v"])
want(active_m["rtl/adder.v"]=="7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465","unexpected Step3 candidate")
want(par_m["rtl/adder.v"]==active_m["rtl/adder.v"],"unexpected Step2 parent adder mismatch")
log("PARENT_TOP_SHA256 "+par_m["rtl/booth_mac_seq.v"])
log("STEP3_TOP_SHA256 "+active_m["rtl/booth_mac_seq.v"])
log("COMMON_TB_SHA256 "+active_m["tb/tb_booth_mac.v"])
f_m = manifest(EV/"functional_inputs.sha256")
want(same(EV/"functional_inputs.sha256",SNAP/"functional_inputs.sha256"),"functional_inputs snapshot mismatch")
for rel,h in f_m.items():
    p=EV/rel
    q=SNAP/rel if rel!="reference/constraint_parent.sdc" else SNAP/"orfs/seq/constraint.sdc"
    want(sha(p)==h and sha(q)==h,f"official staged functional input mismatch: {rel}")
want(set(f_m) == {"tb_step0_units.v","tb_block_cla.v","tb_step3_schedule.v","server_run_functional_step3.sh","reference/constraint_parent.sdc","expected_step3_inputs.sha256"},"staged auxiliary inventory unexpected")
want(same(STEP0/"evidence"/"phase4"/"tb_step0_units.v",SNAP/"tb_step0_units.v"),"original Phase4 unit TB altered")
for n in ("tb_block_cla.v","tb_step0_units.v"):
    want(same(BASE/"inputs"/n,SNAP/n),f"parent frozen {n} altered")
log("FUNCTIONAL_AUX_INPUTS PASS staged exact inventory; both frozen Step2 unit TBs byte-identical, original Step0 component/unit TB unchanged")
want(read(RAW/"runner.exit.txt").strip()=="runner_exit=0","runner failed")
want(read(EV/"functional.ssh.log").rstrip().endswith("SSH_EXIT=0"),"SSH failed")
want(read(RAW/"source_check.log").splitlines()==[rel+": OK" for rel in active_m],"remote source hash check log differs")
want(read(RAW/"unit_source_check.log").splitlines()==[rel+": OK" for rel in f_m],"remote auxiliary hash check log differs")
cmds=["adder17_elaboration","adder32_elaboration","adder41_elaboration","top_elaboration","unit_compile","unit_sim","cla_compile","cla_sim","full_compile","full_sim","wave_compile","wave_sim","schedule_compile","schedule_sim"]
for n in cmds:
    want(read(RAW/(n+".exit.txt")).splitlines()==["exit=0","tee_exit=0"],f"bad exit: {n}")
    if n.endswith("_compile") or n.endswith("_elaboration"):
        want((RAW/(n+".log")).stat().st_size==0,f"unexpected compiler diagnostics: {n}")
    log(f"COMMAND PASS {n}: {read(RAW/(n+'.command.txt')).strip()} | exit=0 tee_exit=0")
log("RUNNER_AND_SSH PASS")
log("SIMULATOR "+read(RAW/"iverilog_version.log").splitlines()[0])

# Original Phase4 units independently re-evaluate exact expected results.
unit=read(RAW/"unit_sim.log")
want("UNIT SUMMARY PLANNED=28 EXECUTED=28 PASS=28 FAIL=0 TIMEOUT=0\nUNIT SUITE PASS" in unit,"old unit summary mismatch")
want(not re.search(r"^(FAIL|TIMEOUT|UNIT FAIL|UNIT TIMEOUT|UNIT ENCODER FAIL|UNIT RCA32 FAIL|UNIT RCA41 FAIL)",unit,re.M),"old unit failure marker")
encoder=re.findall(r"^UNIT ENCODER PASS bits=([01]{3}) expected\(one,two,neg\)=([01]{3}) actual=([01]{3})$",unit,re.M)
want(len(encoder)==8 and len({v[0] for v in encoder})==8,"encoder coverage count mismatch")
for bits,expect,actual in encoder:
    d=(int(bits[2])+int(bits[1])-2*int(bits[0]))
    ref=f"{int(abs(d)==1)}{int(abs(d)==2)}{int(d<0)}"
    want(expect==actual==ref, f"encoder numeric reference mismatch: {bits}")
old_adc=re.findall(r"^UNIT RCA(32|41) PASS case=(\w+) a=([0-9a-f]+) b=([0-9a-f]+) cin=([01]) expected\(cout,s\)=([01]):([0-9a-f]+) actual=([01]):([0-9a-f]+)$",unit,re.M)
want(Counter(int(r[0]) for r in old_adc)=={32:10,41:10},"original adder coverage mismatch")
want(len({(r[0],r[1]) for r in old_adc})==20,"duplicate unit case")
for W,case,a,b,cin,ec,es,ac,as_ in old_adc:
    W=int(W)
    ref=int(a,16)+int(b,16)+int(cin)
    want((int(ec)<<W|int(es,16)) == ref == (int(ac)<<W|int(as_,16)), f"unit W={W} {case} exact arithmetic mismatch")
log("ORIGINAL_UNIT PASS 28/28 including independent numeric recheck of all 8 encoder and 20 sum/carry vectors (old log's RCA32/RCA41 labels retained by frozen TB; Step3 DUT retains Brent-Kung group prefix)")

# Frozen exhaustive and deterministic unit sweep: independently reproduce each
# width's expected plan and exact final PRNG state from five draws/vector.
cla=read(RAW/"cla_sim.log")
want("CLA UNIT PLAN WIDTHS=19 PLANNED=50724 EXHAUSTIVE_WIDTHS=1..7 RANDOM_PER_LARGE_WIDTH=512 BASE_SEED=c1a047a5" in cla,"CLA plan mismatch")
summary_expected="CLA UNIT SUMMARY PLANNED=50724 EXECUTED=50724 PASS=50724 FAIL=0 TIMEOUT=0 WIDTHS_PASS=19 WIDTHS_TOTAL=19"
want(summary_expected+"\nCLA UNIT SUITE PASS" in cla,"CLA summary mismatch")
want(not re.search(r"^(CLA UNIT FAIL|CLA UNIT TIMEOUT|CLA WIDTH COUNT FAIL|CLA UNIT SUITE FAIL)",cla,re.M),"CLA failure/timeout marker")
pattern = r"^CLA WIDTH W=(\d+) REM=(\d+) PLANNED=(\d+) EXECUTED=(\d+) PASS=(\d+) FAIL=(\d+) EXHAUST=(\d+) DIRECTED=(\d+) BOUNDARY=(\d+) RANDOM=(\d+) INITIAL_SEED=([0-9a-f]{8}) FINAL_SEED=([0-9a-f]{8})$"
cla_rows=[]
for match in re.findall(pattern,cla,re.M):
    W,rem,planned,executed,passed,failed,exh,dire,bnd,ran = map(int,match[:10])
    init_seed,final_seed=match[10:]
    cla_rows.append((W,rem,planned,executed,passed,failed,exh,dire,bnd,ran,init_seed,final_seed))
widths=[1,2,3,4,5,6,7,8,9,10,11,32,33,34,35,40,41,42,43]
want(sorted(r[0] for r in cla_rows)==widths,"missing/duplicate width log")
def xs32(x):
    x ^= (x<<13)&0xffffffff
    x ^= x>>17
    x ^= (x<<5)&0xffffffff
    return x & 0xffffffff
cla_rows.sort()
for W,rem,planned,executed,passed,failed,exh,dire,bnd,ran,init_seed,final_seed in cla_rows:
    n_exh=(1 << (2*W+1)) if W<=7 else 0
    n_dir=0 if W<=7 else 18
    n_bnd=0 if W<=7 else 2*W
    n_ran=0 if W<=7 else 512
    n=n_exh+n_dir+n_bnd+n_ran
    want((rem,planned,executed,passed,failed,exh,dire,bnd,ran)==(W%4,n,n,n,0,n_exh,n_dir,n_bnd,n_ran),f"CLA width={W} count mismatch")
    start=0xc1a047a5 ^ W
    end=start
    for i in range(5*n_ran):
        end=xs32(end)
    want(int(init_seed,16)==start and int(final_seed,16)==end,f"CLA width={W} exact seed mismatch")
    log(f"CLA_WIDTH PASS W={W:2d} REM={rem} planned/executed/pass={n} fail=0 E/D/B/R={exh}/{dire}/{bnd}/{ran}, seed {init_seed}->{final_seed}")
want(sum(r[3] for r in cla_rows)==50724,"CLA aggregate mismatch")
exhaustive_total=sum(r[6] for r in cla_rows)
directed_total=sum(r[7] for r in cla_rows)
boundary_total=sum(r[8] for r in cla_rows)
random_total=sum(r[9] for r in cla_rows)
log(f"CLA_TOTAL PASS 50724/50724; WIDTHS 19/19; FAIL=0 TIMEOUT=0; exhaustive={exhaustive_total} directed={directed_total} boundary={boundary_total} random={random_total}; 19 initial/final seeds independently reproduced")

# All four actual simulation logs match the immediate parent; common three
# also match the original Step0 functional evidence.
for n in ("full_sim.log","wave_sim.log","unit_sim.log","cla_sim.log"):
    want(same(BASE/n,RAW/n),f"Step2 vs Step3 actual {n} differs")
    log(f"PARENT_REGRESSION_BYTE_EQUIVALENCE PASS {n} SHA256={sha(RAW/n)}")
    if n != "cla_sim.log":
        want(same(STEP0_BASE/n,RAW/n),f"Step0 vs Step3 actual {n} differs")
log("BASELINE_COMMON_BYTE_EQUIVALENCE PASS all 3 common simulation logs vs Step0")

full=read(RAW/"full_sim.log")
wave=read(RAW/"wave_sim.log")
want("ASSERTIONS PLANNED=34045 EXECUTED=34045\nPASS 34045  FAIL 0  TIMEOUT 0\nFULL SUITE PASS" in full,"full summary mismatch")
want("ASSERTIONS PLANNED=31 EXECUTED=31\nPASS 31  FAIL 0  TIMEOUT 0\nWAVE SUITE PASS" in wave,"wave summary mismatch")
want(not re.search(r"^(FAIL|TIMEOUT)",full+"\n"+wave,re.M),"common TB failure or timeout")
groups=re.findall(r"^GROUP (T-\d+) PASS$",full,re.M)
want(sorted(groups)==[f"T-{i:02d}" for i in range(1,9)],"full groups mismatch")
cov_rows=[]
for row in re.findall(r"^COVERAGE (T-\d+) (.+)$",full,re.M):
    tid,metrics=row
    pairs=re.findall(r"(\w+)=(\d+)/(\d+)",metrics)
    want(len(pairs)==9 and all(a==b for _,a,b in pairs),f"coverage mismatch: {tid}")
    d={k:int(a) for k,a,_ in pairs}
    cov_rows.append((tid,d))
want(len(cov_rows)==8 and len({x[0] for x in cov_rows})==8,"coverage rows mismatch")
for key,total in (("REQUESTS",3085),("COMPLETED",3083),("OBSERVED",3083),("OP_PASS",3083),("ABORTS",2),("LITERALS",39),("LATENCY",3083)):
    want(sum(d[key] for _,d in cov_rows)==total, f"coverage aggregate mismatch {key}")
want("TOTAL REQUESTS=3085 COMPLETED=3083 OBSERVED=3083 OP_PASS=3083 ABORTED=2" in full,"common totals mismatch")
want("CHECK COUNTS EDGES=30907 ASYNC=4 LITERALS=39 LATENCY=3083 EXTRA=3 GROUPS=8" in full,"common check counts mismatch")
want("PROTOCOL COUNTS B2B=3076 BUSY_POISON=18" in full,"common protocol mismatch")
want("TOTAL REQUESTS=2 COMPLETED=2 OBSERVED=2 OP_PASS=2 ABORTED=0" in wave,"wave totals mismatch")
want("CHECK COUNTS EDGES=24 ASYNC=1 LITERALS=2 LATENCY=2 EXTRA=1 GROUPS=0" in wave,"wave check counts mismatch")
want("PROTOCOL COUNTS B2B=1 BUSY_POISON=0" in wave,"wave protocol mismatch")
for kind,txt,expected_n,expected_p,expected_b in (("full",full,39,5,4),("wave",wave,2,2,1)):
    literal=re.findall(r"^LITERAL (T-\d+) .*? actual=(-?\d+) expected=(-?\d+) PASS$",txt,re.M)
    want(len(literal)==expected_n and all(a==b for _,a,b in literal),f"{kind} literal values mismatch")
    protocols=re.findall(r"^PROTOCOL T-06 op=[01]{2} A=-?\d+ B=-?\d+ E0_ns=(\d+) E9_ns=(\d+) latency_ns=(\d+) Result=-?\d+ out_valid=1$",txt,re.M)
    want(len(protocols)==expected_p and all(int(e9)-int(e0)==int(lat)==90 for e0,e9,lat in protocols),f"{kind} explicit 9T mismatch")
    b2b=re.findall(r"^PROTOCOL B2B T-06 previous_E0_ns=(\d+) next_E0_ns=(\d+) interval_ns=(\d+)$",txt,re.M)
    want(len(b2b)==expected_b and all(int(e1)-int(e0)==int(delta)==100 for e0,e1,delta in b2b),f"{kind} explicit 10T mismatch")
rand=re.search(r"^RANDOM END initial_seed=([0-9a-f]+) final_seed=([0-9a-f]+) count=(\d+) MUL=(\d+) MAC=(\d+) MSUB=(\d+) CLR=(\d+) sign00=(\d+) sign01=(\d+) sign10=(\d+) sign11=(\d+) zero=(\d+)$",full,re.M)
want(rand is not None,"random summary missing")
want(rand.groups()==("13579bdf","c1ca7cef","2000","475","520","540","465","496","486","517","501","0"),"random coverage distribution mismatch")
want("EXTRA T-06 four exact 10T intervals including sustained valid E0..E10 PASS" in full,"missing sustained valid protocol check")
want("EXTRA T-07 poisoned E1..E9 and no phantom request PASS" in full,"missing busy poison check")
for state in ("IDLE","CALC","DONE"):
    want(bool(re.search(r"^RESET T-08 "+state+r" prior_golden=\d+ assert_ns=\d+ async_sample_ns=\d+ Result=0 out_valid=0$",full,re.M)),f"missing reset observation {state}")
    want(f"RESET T-08 {state} 12 idle samples after release completed" in full,f"missing reset idle hold {state}")
for edge in ("E3","E8"):
    want(bool(re.search(r"^ABORT T-08 after_"+edge+r" ",full,re.M)),f"missing abort {edge}")
log("FULL_REGRESSION PASS 34045/34045 FAIL=0 TIMEOUT=0 GROUPS=8/8; 3085 requests/3083 success/2 intentional reset aborts")
log("COMMON_WAVE_SUITE PASS 31/31 FAIL=0 TIMEOUT=0; explicit 9T/10T checks compared from raw log (separate actual VCD decode by root)")
log("RANDOM_COVERAGE PASS seed 13579bdf -> c1ca7cef; 2000 requests, MUL=475 MAC=520 MSUB=540 CLR=465")
log("PROTOCOL PASS 9T / 10T, reset IDLE/CALC/DONE, sustained valid, busy poison/no phantom, result hold and abort checks")
sched=read(RAW/"schedule_sim.log")
want(not re.search(r"(?im)^(?:FAIL|TIMEOUT|STEP3_SCHEDULE_FAIL|STEP3_SCHEDULE_TIMEOUT)\b",sched),"Step3 supplementary scheduling failure/timeout")
want(sched.splitlines().count("STEP3_SCHEDULE_SUMMARY E0_VECTORS=262144 FULL=1175 ABORT=2 RESETS=3 SCHEDULE_CHECKS=141192 FAIL=0 TIMEOUT=0")==1 and sched.splitlines().count("STEP3_SCHEDULE_PASS")==1,"supplementary schedule counts or PASS marker mismatch")
sched_final=0x3a17c0de
for draw in range(128*2):
    sched_final=xs32(sched_final)
want(sched.splitlines().count(f"STEP3_SCHEDULE_SEED INITIAL=3A17C0DE FINAL={sched_final:08x} RANDOM=128")==1,"supplementary schedule seed evolution mismatch")
want(12*(1175*10 + (4+9) + 3)==141192,"supplementary schedule independent edge-count arithmetic mismatch")
log("STEP3_SCHEDULE independent plan recheck 262144=65536*4 initial partial products; 141192=12*(1175*10 + 4+9 abort edges +3 async resets); 128*2 PRNG draws exact final seed")
log("STEP3_SCHEDULE additional actual results: "+" | ".join(sched.splitlines()[-4:]))
log("AUDIT PASS: all logged observations and source/manifest integrity checked; this is not an additional simulation or timing/physical PASS")


# Report-readable figures, all values extracted from raw actual logs.
fontroot=Path("C:/Windows/Fonts")
def font(sz,bold=False,mono=False):
    name="consolab.ttf" if mono and bold else "consola.ttf" if mono else "segoeuib.ttf" if bold else "segoeui.ttf"
    if not (fontroot/name).exists():
        name="arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(str(fontroot/name),sz)
BG="#f4f7fb"; INK="#172c40"; MUTED="#526577"; GREEN="#127049"; LIGHT="#e7f2ef"; BLUE="#234f72"; WHITE="#ffffff"; BORDER="#d8e2ea"
def new_canvas(w,h,title,subtitle):
    im=Image.new("RGB",(w,h),BG)
    d=ImageDraw.Draw(im)
    d.text((42,28),title,font=font(37,True),fill=INK)
    d.text((42,79),subtitle,font=font(21),fill=MUTED)
    return im,d
def table(d,x,y,width,headers,rows,colws,row_h=39,fs=19,monoc=(),passc=()):
    d.rounded_rectangle((x,y,x+width,y+row_h),radius=7,fill=BLUE)
    for j,h in enumerate(headers):
        d.text((x+sum(colws[:j])+9,y+(row_h-24)//2),str(h),font=font(17,True),fill=WHITE)
    for i,row in enumerate(rows):
        yy=y+(i+1)*row_h
        d.rectangle((x,yy,x+width,yy+row_h),fill=WHITE if i%2==0 else "#eef3f7")
        for j,s in enumerate(row):
            d.text((x+sum(colws[:j])+9,yy+(row_h-25)//2),str(s),font=font(fs,j in passc,j in monoc),fill=GREEN if j in passc else INK)
        d.line((x,yy+row_h,x+width,yy+row_h),fill=BORDER,width=1)
    return y+(len(rows)+1)*row_h
def footer(d,x,y,s):
    d.text((x,y),s,font=font(16),fill=MUTED)
def save_verified(im,p):
    im.save(p)
    with Image.open(p) as check:
        check.verify()
# 19 actual CLA rows
im,d=new_canvas(1590,1110,"Step 3 | Brent-Kung prefix unit verification","Official Icarus Verilog 13.0 run | frozen Block CLA testbench and numeric sum/carry oracle | 19 widths")
d.rounded_rectangle((42,122,1548,212),radius=12,fill=LIGHT)
d.text((62,136),"50,724 / 50,724 PASS",font=font(35,True),fill=GREEN)
d.text((465,139),"FAIL 0   /   TIMEOUT 0   /   WIDTHS 19/19",font=font(27,True),fill=GREEN)
d.text((63,183),"W1-7 exhaustive: 43,688  |  Directed: 216  |  Carry-boundary: 676  |  Seeded random: 6,144",font=font(19),fill=INK)
labels=["W","W mod 4","Planned","Executed","Pass","Fail","Exhaust","Directed","Boundary","Random","Initial seed","Final seed"]
widths_px=[58,124,114,114,102,74,119,119,119,112,220,231]
y=table(d,42,237,1506,labels,[list(r) for r in cla_rows],widths_px,37,19,monoc=tuple(range(12)),passc=(4,))
footer(d,42,y+17,"Remainder 0 = complete last 4-bit block; 1 / 2 / 3 = incomplete last block. All counts and per-width PRNG terminal states independently checked.")
footer(d,42,y+44,"Source: functional/cla_sim.log  |  SHA-256 "+sha(RAW/"cla_sim.log"))
save_verified(im,OUT/"block_cla_unit_summary.png")

# Common suite group data.
im,d=new_canvas(1450,1060,"Step 3 | Frozen common regression (G4)","Official simulation | all 4 frozen raw sim logs match Step 2; 3 common logs also match Step 0 byte-for-byte")
d.rounded_rectangle((42,122,1408,202),radius=12,fill=LIGHT)
d.text((61,137),"Assertions: 34,045 / 34,045 PASS",font=font(35,True),fill=GREEN)
d.text((758,147),"FAIL 0   /   TIMEOUT 0",font=font(25,True),fill=GREEN)
common_rows=[["Original component units","28","28","28","0","0"],["Full regression","34,045","34,045","34,045","0","0"],["Waveform subset","31","31","31","0","0"]]
y=table(d,42,226,1366,["Suite","Planned","Executed","Pass","Fail","Timeout"],common_rows,[490,175,175,175,170,181],44,23,monoc=(1,2,3,4,5),passc=(3,))
d.text((42,y+20),"Full test groups and operations",font=font(25,True),fill=INK)
group_labels={"T-01":"Lecture and signed operations","T-02":"Signed boundaries","T-03":"Positive saturation","T-04":"Negative saturation","T-05":"Seeded 2,000 random ops","T-06":"Exact external timing","T-07":"Busy poison/no phantom","T-08":"Async reset and abort"}
group_rows=[]
for tid,dct in sorted(cov_rows):
    group_rows.append([tid,group_labels[tid],dct["REQUESTS"],dct["COMPLETED"],dct["ABORTS"],dct["LATENCY"],"PASS"])
y=table(d,42,y+65,1366,["Group","Coverage","Requests","Completed","Aborts","Latency","Status"],group_rows,[100,500,165,165,140,140,156],38,21,monoc=(0,2,3,4,5,6),passc=(6,))
d.text((42,y+20),"3085 requests / 3083 completed / 2 intentional reset aborts",font=font(25,True),fill=INK)
d.text((42,y+59),"Random 2,000: MUL 475 / MAC 520 / MSUB 540 / CLR 465 | seed 13579bdf -> c1ca7cef",font=font(21),fill=INK)
d.text((42,y+89),"9T latency and 10T acceptance at 10 ns testbench clock; IDLE / CALC / DONE reset and busy poison PASS",font=font(20),fill=INK)
footer(d,42,y+124,"Source: functional/full_sim.log | SHA-256 "+sha(RAW/"full_sim.log"))
footer(d,42,y+151,"28 original unit + 31 wave assertions are separate suites; simulation PASS does not establish physical timing.")
save_verified(im,OUT/"common_regression_summary.png")
log("REPORT_PNG PASS (Brent-Kung prefix unit with frozen Block CLA TB; frozen common regression; verified PNG decode)")

(OUT/"functional_audit.log").write_text("\n".join(lines)+"\n",encoding="utf-8",newline="\n")
