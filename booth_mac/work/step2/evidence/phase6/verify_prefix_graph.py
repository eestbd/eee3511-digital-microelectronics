"""Independent symbolic topology audit of the Step 2 RTL prefix graph.
No DUT simulation or physical implementation; report only structural node/depth counts.
"""
from pathlib import Path
import hashlib
import re

rtl = Path(__file__).resolve().parents[2] / "rtl" / "adder.v"
src = rtl.read_bytes()
sha = hashlib.sha256(src).hexdigest()
assert sha == "7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465", sha
# Bind the symbolic graph to the exact RTL revision and its indexing/formula clauses.
compact = re.sub(r"\s+", "", re.sub(r"//[^\n]*", "", src.decode("ascii")))
clauses = [
    "localparamBLOCKS=(W+3)/4;",
    "localparamUP_LEVELS=ceil_log2(BLOCKS);",
    "localparamDOWN_LEVELS=(UP_LEVELS>0)?UP_LEVELS-1:0;",
    "assignup_p[k]=group_p;", "assignup_g[k]=group_g;",
    "localparamDIST=1<<u;",
    "if((ui>=DIST)&&((ui+1)%(2*DIST)==0))",
    "assignup_g[(u+1)*BLOCKS+ui]=up_g[u*BLOCKS+ui]|(up_p[u*BLOCKS+ui]&up_g[u*BLOCKS+ui-DIST]);",
    "assignup_p[(u+1)*BLOCKS+ui]=up_p[u*BLOCKS+ui]&up_p[u*BLOCKS+ui-DIST];",
    "assignup_g[(u+1)*BLOCKS+ui]=up_g[u*BLOCKS+ui];",
    "assignup_p[(u+1)*BLOCKS+ui]=up_p[u*BLOCKS+ui];",
    "assigndown_p[0+:BLOCKS]=up_p[UP_LEVELS*BLOCKS+:BLOCKS];",
    "assigndown_g[0+:BLOCKS]=up_g[UP_LEVELS*BLOCKS+:BLOCKS];",
    "localparamDIST=1<<(DOWN_LEVELS-d-1);",
    "if((di>=3*DIST-1)&&((di+1)%(2*DIST)==DIST))",
    "assigndown_g[(d+1)*BLOCKS+di]=down_g[d*BLOCKS+di]|(down_p[d*BLOCKS+di]&down_g[d*BLOCKS+di-DIST]);",
    "assigndown_p[(d+1)*BLOCKS+di]=down_p[d*BLOCKS+di]&down_p[d*BLOCKS+di-DIST];",
    "assigndown_g[(d+1)*BLOCKS+di]=down_g[d*BLOCKS+di];",
    "assigndown_p[(d+1)*BLOCKS+di]=down_p[d*BLOCKS+di];",
    "assignblock_carry[0]=cin;",
    "assignblock_carry[i+1]=down_g[DOWN_LEVELS*BLOCKS+i]|(down_p[DOWN_LEVELS*BLOCKS+i]&cin);",
    "assigncout=block_carry[BLOCKS];",
]
for clause in clauses:
    assert clause in compact, clause

def merge(high, low):
    # Each symbolic node denotes [high index : low index], plus merge depth.
    hhi, hlo, hd = high
    lhi, llo, ld = low
    assert hlo == lhi + 1, (high, low)  # ordered, nonoverlapping, gap-free
    return (hhi, llo, 1 + max(hd, ld))

def graph(n, architecture):
    # n real groups (no padded leaves). Each tuple is a symbolic interval.
    levels = (n-1).bit_length()
    rows = [(i, i, 0) for i in range(n)]
    if architecture == "BK":
        down = max(0, levels-1)
        stages = [(1 << u, "up") for u in range(levels)]
        stages += [(1 << (down-d-1), "down") for d in range(down)]
    else:
        stages = [(1 << u, "KS") for u in range(levels)]
    merges = 0
    for dist, kind in stages:
        previous = rows
        rows = previous[:]
        for i in range(n):
            if kind == "up":
                active = i >= dist and (i+1) % (2*dist) == 0
            elif kind == "down":
                active = i >= 3*dist-1 and (i+1) % (2*dist) == dist
            else:
                active = i >= dist
            if not active:
                continue
            assert 0 <= i-dist < i < n
            rows[i] = merge(previous[i], previous[i-dist])
            merges += 1
    # Each final node is the exact inclusive prefix, never a local-only range.
    for i, (hi, lo, depth) in enumerate(rows):
        assert hi == i and lo == 0, (architecture, n, i, rows[i])
    return merges, max(depth for _, _, depth in rows)

print("Step 2 group-prefix symbolic graph audit (not simulation or STA)")
print("Step 2 adder.v SHA-256:", sha)
print("RTL indexing/formula clauses checked:", len(clauses))
print("N  BK_merges  BK_depth  KS_merges  KS_depth  prefixes_checked_each")
total = 0
for n in range(1, 65):
    bkm, bkd = graph(n, "BK")
    ksm, ksd = graph(n, "KS")
    assert bkm <= ksm
    print(f"{n:2d} {bkm:10d} {bkd:9d} {ksm:10d} {ksd:9d} {n:22d}")
    total += n
print("32-bit / N=8   BK vs KS:", graph(8,"BK"), graph(8,"KS"))
print("41-bit / N=11  BK vs KS:", graph(11,"BK"), graph(11,"KS"))
print("PASS: N=1..64, all ordered merges valid,",
      total, "final prefixes checked per graph; all final intervals are [i:0].")
print("These are topology counts, not technology-mapped cell counts or measured timing.")
