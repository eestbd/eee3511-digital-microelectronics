"""Render source-derived Step2 architecture figures (not timing or simulation)."""
from pathlib import Path
from hashlib import sha256
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[3]
ADDER_SHA = "7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465"
TOP_SHA = "ed3fe28a2e7e782b15a200d1b5f62520ef7b3b54eed590b3c6b424da3d04d83e"
assert sha256((WORK / "rtl/adder.v").read_bytes()).hexdigest() == ADDER_SHA
assert sha256((WORK / "rtl/booth_mac_seq.v").read_bytes()).hexdigest() == TOP_SHA

INK = "#182D45"
MUTED = "#516174"
BLUE = "#1D648D"
PALE = "#EAF5FC"
TEAL = "#0D776C"
MINT = "#E8F6F2"
GOLD = "#BA5A1F"
CREAM = "#FFF2E2"
GRAY = "#D0DCE3"
WHITE = "#FFFFFF"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK})

def panel(ax,x,y,w,h,label,sub="",edge=GRAY,face=WHITE):
    ax.add_patch(patches.FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.018,rounding_size=0.12",linewidth=1.3,edgecolor=edge,facecolor=face,zorder=3))
    ax.text(x+w/2,y+h*(.60 if sub else .50),label, ha="center",va="center",fontsize=11.2,fontweight="bold",zorder=4)
    if sub: ax.text(x+w/2,y+h*.23,sub,ha="center",va="center",fontsize=8.6,color=MUTED,zorder=4)

def link(ax,pts,color=MUTED,lw=1.6,label=None,lo=(0,0),arrow=True):
    # Orthogonal or straight paths; final segment carries a single arrow.
    if len(pts)>2:
        ax.plot([p[0] for p in pts[:-1]],[p[1] for p in pts[:-1]],color=color,lw=lw,zorder=2,solid_joinstyle='round')
    if arrow:
        ax.annotate("",xy=pts[-1],xytext=pts[-2],arrowprops=dict(arrowstyle="-|>",color=color,lw=lw,shrinkA=0,shrinkB=1,mutation_scale=12),zorder=2)
    else:
        ax.plot([pts[-2][0],pts[-1][0]],[pts[-2][1],pts[-1][1]],color=color,lw=lw,zorder=2)
    if label:
        x,y=lo
        ax.text(x,y,label,ha="center",va="center",fontsize=8.2,color=color,zorder=5,bbox=dict(boxstyle="round,pad=.1",facecolor=WHITE,edgecolor="none",alpha=.96))

def title(fig,heading,sub):
    fig.text(.047,.958,heading,fontsize=22,weight='bold',ha='left',va='top')
    fig.text(.048,.920,sub,fontsize=11.0,color=MUTED,ha='left',va='top')

def footer(fig,msg):
    fig.text(.048,.02,msg,fontsize=8.5,color=MUTED,ha='left',va='bottom')

def save(fig,name):
    fig.savefig(HERE/name,dpi=175,facecolor='white',bbox_inches=None,pad_inches=0)
    plt.close(fig)

# Figure 1. Exact functional datapath; abstracts mux wiring, not a netlist.
fig=plt.figure(figsize=(16,10.5),facecolor=WHITE)
title(fig,"Step 2 | Unchanged Booth MAC datapath and protocol",
      "Only u_calc and u_final common-adder internals change: local 4-bit CLA + sparse group prefix.")
ax=fig.add_axes([.045,.19,.91,.695]); ax.set_xlim(0,16); ax.set_ylim(0,11); ax.axis('off')
# main areas
ax.add_patch(patches.FancyBboxPatch((.1,3.5),7.54,7.26,boxstyle='round,pad=.02,rounding_size=.16',edgecolor=GRAY,facecolor='#F8FBFD',zorder=0))
ax.add_patch(patches.FancyBboxPatch((7.92,3.5),7.95,7.26,boxstyle='round,pad=.02,rounding_size=.16',edgecolor=GRAY,facecolor='#F8FBFD',zorder=0))
ax.text(.32,10.44,"CALC | E1 to E8",weight='bold',fontsize=14,color=BLUE)
ax.text(8.14,10.44,"DONE | E9",weight='bold',fontsize=14,color=TEAL)
ax.text(15.58,10.44,"sub_final = (op_r == 10)",ha='right',fontsize=9.6,color=MUTED)
# CALC datapath
panel(ax,.38,8.79,2.2,.70,"A, B, op", "E0 when IDLE & valid",edge=GRAY)
panel(ax,.4,7.03,2.15,.96,"S [31:0]","A sign-extend; <<2")
panel(ax,3.02,7.03,2.12,.96,"q [15:0], q_prev","B; >>2, q[1]")
panel(ax,5.56,7.03,1.78,.96,"R [31:0]","E0: zero")
link(ax,[(1.08,8.79),(1.08,7.99)],label='A',lo=(.86,8.39))
link(ax,[(1.92,8.79),(1.92,8.39),(4.08,8.39),(4.08,7.99)],label='B',lo=(3.25,8.53))
panel(ax,2.64,5.44,2.86,.95,"Booth encoder","{q[1:0], q_prev}")
link(ax,[(4.08,7.03),(4.08,6.39)])
panel(ax,.38,5.29,1.96,1.2,"PP select X","2S, S, or 0")
link(ax,[(1.48,7.03),(1.48,6.49)])
link(ax,[(2.64,5.89),(2.34,5.89)],label='one/two',lo=(2.50,6.16))
panel(ax,.38,3.89,1.96,.91,"Y = X XOR neg","32-bit complement")
link(ax,[(1.36,5.29),(1.36,4.80)])
link(ax,[(3.15,5.44),(3.15,4.87),(2.34,4.34)],label='neg',lo=(3.20,4.68))
panel(ax,4.45,4.07,2.89,1.32,"u_calc | 32-bit adder","R + Y + neg",edge=BLUE,face=PALE)
link(ax,[(6.45,7.03),(6.45,5.39)],label='R',lo=(6.62,6.14))
link(ax,[(2.34,4.34),(4.45,4.34)],label='Y',lo=(3.90,4.50))
link(ax,[(5.50,5.94),(5.84,5.94),(5.84,5.39)],label='cin=neg',lo=(5.80,6.12))
link(ax,[(7.34,4.72),(7.51,4.72),(7.51,6.73),(7.15,6.73),(7.15,7.03)],label='D -> R',lo=(7.33,6.34),color=BLUE,lw=1.8)
# DONE datapath: R is shared final data, abstract external control to mux.
panel(ax,8.23,8.79,3.02,.91,"R -> product41","sign-extend signed R")
panel(ax,12.28,8.79,3.02,.91,"Result [39:0]","hold outside DONE")
panel(ax,8.23,7.06,3.02,.91,"final_b","product41 XOR sub_final")
panel(ax,12.28,7.06,3.02,.91,"result41","sign-extend Result")
link(ax,[(9.74,8.79),(9.74,7.97)])
link(ax,[(13.79,8.79),(13.79,7.97)])
panel(ax,10.1,5.44,3.32,1.18,"u_final | 41-bit adder","result41 + final_b + cin",edge=TEAL,face=MINT)
link(ax,[(9.74,7.06),(9.74,6.80),(10.94,6.80),(10.94,6.62)],label='final_b',lo=(9.30,6.56))
link(ax,[(13.79,7.06),(13.79,6.80),(12.45,6.80),(12.45,6.62)],label='result41',lo=(14.35,6.56))
panel(ax,8.16,5.02,1.50,.98,"op_r","E0 capture",edge=GRAY)
link(ax,[(9.66,5.64),(10.10,5.95)],label='cin',lo=(9.88,5.38))
link(ax,[(8.48,6.00),(8.07,6.52),(8.07,7.51),(8.23,7.51)],label='sub_final',lo=(8.82,6.26))
panel(ax,10.1,3.83,3.32,1.07,"Saturate / op mux","MUL / MAC / MSUB / CLR")
link(ax,[(11.76,5.44),(11.76,4.90)],label='final_sum',lo=(12.42,5.18))
link(ax,[(13.42,4.36),(15.65,4.36),(15.65,9.25),(15.30,9.25)],label='E9 update',lo=(14.55,4.56),color=TEAL,lw=1.8)
link(ax,[(8.95,5.02),(8.95,4.36),(10.1,4.36)],label='op',lo=(9.51,4.60))
# clarify the shared R and direct path in text, not duplicate circuitry on CALC side
ax.text(14.42,8.39,"Result feedback",fontsize=8.4,color=MUTED,ha='center')
ax.text(8.19,3.67,"MUL: sign-extend R (bypass)  |  MAC/MSUB: clip final_sum  |  CLR: zero",fontsize=8.45,color=MUTED)
ax.text(.37,3.67,"R, S, q, q_prev update once each CALC cycle; last R is the full product.",fontsize=8.45,color=MUTED)
# shared adder summary
ax.add_patch(patches.FancyBboxPatch((.12,2.17),15.75,.91,boxstyle='round,pad=.02,rounding_size=.12',edgecolor=BLUE,facecolor=PALE,zorder=0))
ax.text(.41,2.78,"Changed common adder (combinational)",fontsize=12.5,fontweight='bold',color=BLUE)
ax.text(.41,2.43,"Per-group P/G and expanded local bit carries unchanged  |  group carry now from sparse Brent-Kung prefix  |  no new register or pipeline stage",fontsize=10)
# FSM
ax.text(.20,1.70,"FSM and acceptance",fontsize=12.4,fontweight='bold')
for x,w,name,sub,col in [(1.8,2.4,"IDLE","capture at E0",GRAY),(5.25,3.8,"CALC","exactly 8 groups",BLUE),(10.2,2.4,"DONE","E9 update",TEAL)]:
    panel(ax,x,.45,w,.91,name,sub,edge=col,face=WHITE if name=='IDLE' else PALE if name=='CALC' else MINT)
ax.text(3.0,1.54,'!in_valid: stay',ha='center',fontsize=8.8,color=MUTED)
ax.text(7.15,1.54,'cnt<7: stay',ha='center',fontsize=8.8,color=MUTED)
ax.text(11.4,1.54,'out_valid: one cycle',ha='center',fontsize=8.8,color=MUTED)
link(ax,[(4.20,.91),(5.25,.91)],label='in_valid',lo=(4.71,1.15))
link(ax,[(9.05,.91),(10.20,.91)],label='cnt=7',lo=(9.62,1.15))
link(ax,[(12.60,.91),(13.12,.91),(13.12,.21),(1.37,.21),(1.37,.91),(1.80,.91)],label='return to IDLE; next acceptance E10',lo=(7.26,.20))
ax.text(14.70,1.10,"Busy inputs ignored\nResult retained\nAsync reset -> IDLE",ha='center',va='center',fontsize=9.3,color=MUTED)
# timing timeline lower figure
ax2=fig.add_axes([.055,.062,.88,.103]); ax2.set_xlim(-.6,10.8); ax2.set_ylim(-.7,1.48); ax2.axis('off')
ax2.add_patch(patches.Rectangle((.5,-.25),8,.65,facecolor=PALE,edgecolor='none'))
for i in range(11):
    ax2.plot([i,i],[-.25,.2],color=INK,lw=1.1)
    ax2.text(i,-.35,f'E{i}',ha='center',va='top',fontsize=9)
ax2.plot([0,10],[.18,.18],color=INK,lw=1.15)
ax2.text(0,.42,'accept',ha='center',color=BLUE,weight='bold',fontsize=10)
ax2.text(4.5,.42,'process one Booth group per CALC cycle',ha='center',color=BLUE,fontsize=10)
ax2.text(9,.42,'valid',ha='center',color=TEAL,weight='bold',fontsize=10)
ax2.text(10,.42,'accept',ha='center',color=BLUE,weight='bold',fontsize=10)
for a,b,y,label in [(0,9,.85,'9T latency'),(0,10,1.28,'10T acceptance interval')]:
    ax2.annotate('',xy=(b,y),xytext=(a,y),arrowprops=dict(arrowstyle='<->',lw=1.3,color=MUTED))
    ax2.text((a+b)/2,y+.02,label,fontsize=9.6,weight='normal',ha='center',va='center',bbox=dict(facecolor='white',edgecolor='none',pad=2))
footer(fig,"Source-bound diagram (not a measured waveform): booth_mac_seq.v SHA-256 ed3fe28...d83e; adder.v SHA-256 7bfecff3...f465. Actual waveform evidence is separate.")
save(fig,'step2_datapath_protocol.png')

# Figure 2. Exact group-level tree graph as elaborated by adder.v.
def stage_graph(n):
    levels=(n-1).bit_length(); down=max(0,levels-1)
    stage_specs=[('Up',u,1<<u) for u in range(levels)] + [('Down',d,1<<(down-d-1)) for d in range(down)]
    previous=[(i,i,0) for i in range(n)]
    rows=[]
    for kind,k,dist in stage_specs:
        active=[]; current=previous[:]
        for i in range(n):
            match=(i>=dist and (i+1)%(2*dist)==0) if kind=='Up' else (i>=3*dist-1 and (i+1)%(2*dist)==dist)
            if match:
                hi,hlo,hd=previous[i]; lhi,llo,ld=previous[i-dist]
                assert hlo==lhi+1
                current[i]=(hi,llo,max(hd,ld)+1); active.append(i)
        rows.append((kind,k,dist,active)); previous=current
    assert all(i==hi and lo==0 for i,(hi,lo,d) in enumerate(previous))
    return rows,sum(len(x[3]) for x in rows),max(x[2] for x in previous)

def plot_graph(ax,w):
    n=(w+3)//4; stages,nmerge,depth=stage_graph(n); m=len(stages)
    assert (nmerge,depth)=={8:(11,4),11:(15,5)}[n]
    ax.set_xlim(-2.85,10.48); ax.set_ylim(-m-.89,1.25); ax.axis('off')
    ax.text(-2.75,.98,f'{w}-bit / N = {n}',fontweight='bold',fontsize=15,color=INK,ha='left')
    ax.text(10.35,.98,f'{nmerge} active merges  |  max active depth {depth}',fontsize=10.8,ha='right',color=TEAL,fontweight='normal')
    for i in range(n):
        low=4*i; high=min(w-1,low+3); tail=high==low
        ax.add_patch(patches.FancyBboxPatch((i-.32,.32),.64,.36,boxstyle='round,pad=.02,rounding_size=.06',facecolor=CREAM if tail else PALE,edgecolor=GOLD if tail else BLUE,lw=1.2))
        ax.text(i,.49,f'B{i}',ha='center',va='center',fontsize=10,weight='normal',color=GOLD if tail else BLUE)
        ax.text(i,.15,f'[{high}:{low}]' if high>low else f'[{high}] tail',ha='center',va='center',fontsize=8.2,color=GOLD if tail else MUTED)
        ax.plot([i,i],[.02,0],color=GRAY,lw=.8)
    for s,(kind,k,dist,active) in enumerate(stages):
        y=-s-1
        if s%2==0: ax.add_patch(patches.Rectangle((-.43,y-.44),n-.14,.88,facecolor='#F4F8FA',edgecolor='none',zorder=0))
        ax.text(-2.75,y,f'{kind} {k}  |  DIST={dist}',ha='left',va='center',fontsize=9.8,color=TEAL if kind=='Down' else BLUE,fontweight='normal')
        if not active: ax.text(-.48,y,'copy only',ha='right',va='center',fontsize=8,color=MUTED)
        for i in range(n):
            ax.plot([i,i],[y+1,y],color='#B9CDD8',lw=1.35,zorder=1)
            if i in active:
                ax.plot([i-dist,i],[y+1,y],color=TEAL if kind=='Down' else BLUE,lw=2.0,zorder=2,solid_capstyle='round')
                ax.scatter(i,y,s=47,color=TEAL if kind=='Down' else BLUE,edgecolor=WHITE,lw=.8,zorder=4)
            else:
                ax.scatter(i,y,s=15,color=WHITE,edgecolor='#9DAEBB',lw=.75,zorder=3)
    for i in range(n):
        ax.text(i,-m-.55,f'[{i}:0]',ha='center',va='top',fontsize=9.2,color=INK,weight='normal')
    ax.text(-2.75,-m-.60,'Final inclusive prefix',ha='left',va='top',fontsize=10,weight='normal')

fig=plt.figure(figsize=(15.6,12.0),facecolor=WHITE)
title(fig,'Step 2 | Exact sparse group-level Brent-Kung graph',
      'A real 4-bit group exports P/G in parallel; the final carry for each group is derived from its inclusive prefix and cin.')
# local CLA and equations strip
ax=fig.add_axes([.048,.805,.904,.10]); ax.set_xlim(0,15.0); ax.set_ylim(0,2.1); ax.axis('off')
panel(ax,.03,.30,3.55,1.42,'Local CLA (BW = 1..4)','p = a XOR b; g = a AND b',edge=BLUE,face=PALE)
panel(ax,4.05,.30,3.40,1.42,'Group P/G','unchanged expanded equations',edge=BLUE,face=PALE)
panel(ax,8.00,.30,3.20,1.42,'Sparse prefix tree','G = Gh | (Ph & Gl); P = Ph & Pl',edge=TEAL,face=MINT)
panel(ax,11.72,.30,3.20,1.42,'Carry and local sum','C[i+1] = G[i:0] | (P[i:0] & cin)',edge=TEAL,face=MINT)
for a,b in [(3.58,4.05),(7.45,8.00),(11.20,11.72)]: link(ax,[(a,1.01),(b,1.01)],lw=1.9)
ax.text(.03,.04,'C[0]=cin  |  The same local lookahead equations compute s = p XOR c from C[i].  |  cout = C[N].  |  No padding leaves.',fontsize=10.15,color=MUTED)
plot_graph(fig.add_axes([.048,.515,.904,.276]),32)
plot_graph(fig.add_axes([.048,.083,.904,.410]),41)
handles=[Line2D([0],[0],color=BLUE,marker='o',lw=2,label='Up-sweep merge'),Line2D([0],[0],color=TEAL,marker='o',lw=2,label='Down-sweep merge'),Line2D([0],[0],color='#B9CDD8',marker='o',markerfacecolor=WHITE,markeredgecolor='#9DAEBB',lw=1.4,label='Copy / bypass (not a merge)')]
fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.045,.039),ncol=3,frameon=False,fontsize=10)
footer(fig,'Symbolic topology only, source SHA-256 7bfecff3...f465. Merges/depth exclude local P/G, cin application and local sum. Mapped cells, area and STA are separate evidence.')
save(fig,'step2_sparse_bk_graph.png')
print('Rendered exact source-bound architecture diagrams; no RTL, simulation, physical trial, or performance record was changed.')
