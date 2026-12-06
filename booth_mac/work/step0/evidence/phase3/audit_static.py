"""Phase 3 source-only audit; no DUT simulation or arithmetic test execution."""
from pathlib import Path
import hashlib
import re


EVIDENCE = Path(__file__).resolve().parent
WORK = EVIDENCE.parent.parent
STARTER = WORK.parent.parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def strip_comments(text):
    return re.sub(r"//[^\n]*", "", re.sub(r"/\*.*?\*/", "", text, flags=re.S))


def compact(text):
    return re.sub(r"\s+", "", text)


checks = []


def check(label, condition):
    checks.append((label, bool(condition)))


rtl = {p.name: strip_comments(p.read_text(encoding="utf-8"))
       for p in (WORK / "rtl").glob("*.v")}
check("Exactly the three baseline RTL modules", set(rtl) == {"adder.v", "booth_enc.v", "booth_mac_seq.v"})
for name in rtl:
    check(f"{name}: one module and one endmodule",
          len(re.findall(r"\bmodule\b", rtl[name])) == 1 and
          len(re.findall(r"\bendmodule\b", rtl[name])) == 1)

orig_top = strip_comments((STARTER / "rtl/booth_mac_seq.v").read_text(encoding="utf-8"))
top = rtl["booth_mac_seq.v"]
header = lambda s: compact(re.search(r"\bmodule\s+booth_mac_seq\s*\(.*?\);", s, re.S).group())
check("Top module name, ordered ports, directions, signed widths unchanged",
      header(top) == header(orig_top))

for name, code in rtl.items():
    check(f"{name}: no multiplication or synthesis-time run-only Verilog",
          "*" not in code and not re.search(r"\binitial\b|\$display\b|\$finish\b|#\s*[0-9]", code))
    # All remaining arithmetic tokens must be the exact compile-time width/index
    # expressions or the explicitly permitted FSM counter.
    normalized = compact(code)
    if name == "adder.v":
        normalized = normalized.replace("[W-1:0]", "").replace("i=i+1", "i=i").replace("carry[i+1]", "carry[i]")
    elif name == "booth_mac_seq.v":
        normalized = normalized.replace("cnt<=cnt+3'd1", "cnt<=cnt")
    check(f"{name}: no datapath addition/subtraction",
          "+" not in normalized and "-" not in normalized)

add = compact(rtl["adder.v"])
for expression in ("assigncarry[0]=cin;", "for(i=0;i<W;i=i+1)",
                   "assignp=a[i]^b[i];", "assigns[i]=p^carry[i];",
                   "assigncarry[i+1]=(a[i]&b[i])|(p&carry[i]);", "assigncout=carry[W];"):
    check("RCA direct bit carry: " + expression, expression in add)
enc = compact(rtl["booth_enc.v"])
for expression in ("assignone=bits[1]^bits[0];",
                   "assigntwo=(~bits[2]&bits[1]&bits[0])|(bits[2]&~bits[1]&~bits[0]);",
                   "assignneg=bits[2]&~(bits[1]&bits[0]);"):
    check("L p.173 encoder expression: " + expression, expression in enc)

c = compact(top)
checks_top = [
    ("32-bit S/R and 16-bit unsigned q", "regsigned[31:0]S;" in c and
     "regsigned[31:0]R;" in c and "reg[15:0]q;" in c),
    ("CALC recoding from {q[1:0], q_prev}", ".bits({q[1:0],q_prev})" in c),
    ("CALC MUX/XOR/neg carry-in", "assignX=two?(S<<1):(one?S:32'sd0);" in c and
     "assignY=X^{32{neg}};" in c and "adder#(.W(32))u_calc(.a(R),.b(Y),.cin(neg),.s(D),.cout());" in c),
    ("DONE 41-bit sign extensions", "assignproduct41={{9{R[31]}},R};" in c and
     "assignresult41={Result[39],Result};" in c),
    ("DONE 41-bit RCA with XOR/cin-based subtraction",
     "assignsub_final=(op_r==2'b10);" in c and "assignfinal_b=product41^{41{sub_final}};" in c and
     "adder#(.W(41))u_final(.a(result41),.b(final_b),.cin(sub_final),.s(final_sum),.cout());" in c),
    ("Async reset of existing and datapath regs",
     "always@(posedgeclkornegedgerst_n)beginif(!rst_n)begin" in c and
     all(s in c.split("endelsebegin", 1)[0] for s in (
         "state<=IDLE;", "cnt<=3'd0;", "op_r<=2'b00;", "a_r<=16'sd0;",
         "b_r<=16'sd0;", "S<=32'sd0;", "R<=32'sd0;", "q<=16'd0;",
         "q_prev<=1'b0;", "out_valid<=1'b0;", "Result<=40'sd0;"))),
    ("E0 input capture and zero-initialization; no early Booth group",
     "IDLE:beginif(in_valid)beginop_r<=op;a_r<=A;b_r<=B;S<={{16{A[15]}},A};q<=B;R<=32'sd0;q_prev<=1'b0;cnt<=3'd0;state<=CALC;endend" in c),
    ("E1-E8 D capture + shifts, final group stored before DONE",
     "CALC:beginR<=D;S<=S<<2;q<=q>>2;q_prev<=q[1];if(cnt==3'd7)state<=DONE;elsecnt<=cnt+3'd1;end" in c),
    ("MUL sign extension, MAC/MSUB compare-after-add saturation, CLR",
     "2'b00:Result<={{8{R[31]}},R};" in c and
     "2'b01,2'b10:begincase(final_sum[40:39])" in c and
     "2'b01:Result<={1'b0,{39{1'b1}}};" in c and
     "2'b10:Result<={1'b1,{39{1'b0}}};" in c and
     "default:Result<=final_sum[39:0];" in c and "2'b11:Result<=40'sd0;" in c),
    ("E9 one-cycle out_valid and IDLE return; subsequent new accept",
     "endelsebeginout_valid<=1'b0;case(state)" in c and
     "endcaseout_valid<=1'b1;state<=IDLE;end" in c),
]
for label, condition in checks_top:
    check(label, condition)
for name in ("README.md", "tb/tb_booth_mac.v", "orfs/seq/config.mk", "orfs/seq/constraint.sdc"):
    check(f"{name}: identical to original starter", sha(WORK / name) == sha(STARTER / name))

for label, ok in checks:
    print(f"{'PASS' if ok else 'FAIL'} | {label}")
print(f"Static checks: {sum(ok for _, ok in checks)}/{len(checks)} PASS")
print("Static structure only. Functional unit/full suite, actual latency, synthesis and timing: NOT RUN.")
if not all(ok for _, ok in checks):
    raise SystemExit(1)
