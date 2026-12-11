# Step 2: group-level sparse Brent-Kung carry graph

## Structural change

Step 1's 4-bit local CLA equations, partial final block, module interface and
Datapath connections are retained. Step 2 replaces only the inter-block
serial carry dependency with a Brent-Kung prefix tree over the actual blocks.

```text
Step 1:  cin --> [B0] --> [B1] --> [B2] --> ... --> [B(N-1)] --> cout
               (G,P)    (G,P)    (G,P)             (G,P)

Step 2:  B0     B1     B2 ... B(N-1)     local group (G,P)
          |      |      |       |
          +------ Brent-Kung ---+        up-sweep: aligned reductions
                         |                down-sweep: remaining prefixes
                  [0:0], [1:0], ..., [N-1:0]
                         |
                   prefix G | P & cin --> carry for each local CLA, cout
```

For each actual block i, p_j = a_j XOR b_j, g_j = a_j AND b_j (local indices
j=0..BW-1). Group propagate P_i = AND(p_j); group generate
G_i = OR over j of (g_j AND all p_l for l>j). Local bit carry c is the
same expanded CLA as Step 1; each sum bit is p_j XOR c_j.

Prefix pair combining uses the high/low order

```text
G_combined = G_high | (P_high & G_low)
P_combined = P_high & P_low
C[i+1]     = G[i:0] | (P[i:0] & cin)
C[0]       = cin
cout       = C[N]
```

Example N=8 (32-bit CALC adder); each listed node index i means merge
the current node i with the previous-stage node i-DIST. Other nodes copy.

| Stage | DIST | Merge node indices |
|---|---:|---|
| Up 0 | 1 | 1,3,5,7 |
| Up 1 | 2 | 3,7 |
| Up 2 | 4 | 7 |
| Down 0 | 2 | 5 |
| Down 1 | 1 | 2,4,6 |

41-bit final adder: N=11, actual block widths 4,4,4,4,4,4,4,4,4,4,1;
no dummy/padding leaves are used. N=1 needs no merge. Subtraction retains
the existing caller convention of complemented b and cin=1.

## Structural trade-off (symbolic evidence; not mapped area or STA)

| Group count | Serial group carry dependency | BK merges / max merge depth | KS merges / max merge depth |
|---|---|---|---|
| 8 (32 bits) | up to 8 group carry operations | 11 / 4 | 17 / 3 |
| 11 (41 bits) | up to 11 group carry operations | 15 / 5 | 29 / 4 |

The graph audit independently validates ordered adjacent merges, RTL
index ranges and all final inclusive prefixes [i:0] for group counts 1..64
(2,080 final prefixes per architecture). BK trades one additional
max merge level here for fewer combine nodes than full group-level KS.
Node/depth counts exclude local P/G generation, final cin application,
local sum logic, technology mapping and wire delay. Only measured
post-route STA/area establishes realized performance.

Reproduce the symbolic audit:
`python -B booth_mac/work/step2/evidence/phase6/verify_prefix_graph.py`.
Evidence: `prefix_graph_audit.log`. Verified source:
`booth_mac/work/step2/rtl/adder.v`, SHA-256
`7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465`.
All generate arithmetic is static elaboration indexing; no datapath
multiplier/arithmetic operator is introduced.
