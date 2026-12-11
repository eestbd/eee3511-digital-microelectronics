"""Generate source-derived figures. Not measured timing."""
from pathlib import Path
from hashlib import sha256
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE=Path(__file__).resolve().parent
WORK=HERE.parents[3]
assert sha256((WORK/'rtl/booth_mac_seq.v').read_bytes()).hexdigest()=='722b5001f52968ea2cc5e355f41858c87a03d6eb87988d83c7eda6ee4d21c91f'
assert sha256((WORK/'rtl/adder.v').read_bytes()).hexdigest()=='7bfecff3a9aecd4b2d85f11f670a4aa00cf216cfd72b8fccbec19a6ab14ef465'
INK='#182D45'; MUTED='#526477'; BLUE='#1D648D'; PALE='#EAF5FC'; TEAL='#0D776C'; MINT='#E8F6F2'
ORANGE='#BA5A1F'; CREAM='#FFF2E2'; GRAY='#D0DCE3'; WHITE='#FFFFFF'; PURPLE='#72558B'; LILAC='#F3EDF8'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':INK})

def box(ax,x,y,w,h,line,desc='',edge=GRAY,fill=WHITE,fs=10.5):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.03,rounding_size=.10',edgecolor=edge,facecolor=fill,linewidth=1.4,zorder=2))
    if desc:
        ax.text(x+w/2,y+h*.65,line,ha='center',va='center',fontsize=fs,weight='bold',zorder=3)
        ax.text(x+w/2,y+h*.25,desc,ha='center',va='center',fontsize=8.6,color=MUTED,zorder=3)
    else:
        ax.text(x+w/2,y+h*.5,line,ha='center',va='center',fontsize=fs,weight='bold',zorder=3)

def arrow(ax,p0,p1,color=MUTED):
    ax.annotate('',xy=p1,xytext=p0,arrowprops=dict(arrowstyle='-|>',linewidth=1.5,color=color,shrinkA=2,shrinkB=2),zorder=1)

def title(fig,line,sub):
    fig.text(.045,.954,line,fontsize=22,weight='bold',va='top')
    fig.text(.046,.91,sub,fontsize=11,color=MUTED,va='top')

def save(fig,name,footer):
    fig.text(.045,.025,footer,fontsize=8.5,color=MUTED,ha='left')
    fig.savefig(HERE/name,dpi=170,facecolor='white',bbox_inches=None,pad_inches=0)
    plt.close(fig)

fig=plt.figure(figsize=(16,8.8),facecolor=WHITE)
title(fig,'Cycle repartition | externally identical timing',
      'Step 3 keeps eight CALC cycles; moves group zero to acceptance and inserts the widened sum register.')
ax=fig.add_axes([.045,.12,.91,.75]); ax.set_xlim(-1.85,11.05); ax.set_ylim(0,7.5); ax.axis('off')
for e in range(11):
    ax.text(e+.43,7.10,f'E{e}',ha='center',va='center',fontsize=12,weight='bold')
for e in range(10):
    ax.plot([e+.92,e+.92],[.98,6.80],color='#E5EBEF',lw=.9,zorder=0)
ax.text(-1.70,6.38,'Pre-edge FSM',va='center',weight='bold',fontsize=10.5)
for x,w,lab,col,fc in [(0,.86,'IDLE',PURPLE,LILAC),(1,7.86,'CALC — 8 cycles',BLUE,PALE),(9,.86,'DONE',TEAL,MINT),(10,.86,'IDLE',PURPLE,LILAC)]:
    box(ax,x,6.04,w,.60,lab,edge=col,fill=fc,fs=10)
ax.text(-1.70,5.09,'Step 2',va='center',weight='bold',fontsize=13)
box(ax,0,4.73,.86,.67,'Init')
for e in range(1,9): box(ax,e,4.73,.86,.67,f'G{e-1}',edge=BLUE,fill=PALE)
box(ax,9,4.62,.86,.90,'Add','sat + sel',edge=TEAL,fill=MINT,fs=10)
box(ax,10,4.73,.86,.67,'Init')
ax.text(-1.70,3.88,'Step 3',va='center',weight='bold',fontsize=13,color=TEAL)
box(ax,0,3.52,.86,.67,'G0',edge=ORANGE,fill=CREAM)
for e in range(1,8): box(ax,e,3.52,.86,.67,f'G{e}',edge=BLUE,fill=PALE)
box(ax,8,3.42,.86,.88,'Add','latch 41',edge=ORANGE,fill=CREAM)
box(ax,9,3.42,.86,.88,'Sat','sel + write',edge=TEAL,fill=MINT,fs=10)
box(ax,10,3.52,.86,.67,'G0',edge=ORANGE,fill=CREAM)
ax.text(-1.70,2.78,'Result',va='center',weight='bold',fontsize=10.5)
box(ax,0,2.48,8.86,.6,'Previous Result held unchanged through E8',fill='#F7FAFB')
box(ax,9,2.48,1.86,.6,'New Result',edge=TEAL,fill=MINT)
ax.text(-1.70,1.92,'out_valid',va='center',weight='bold',fontsize=10.5)
for e in range(11):
    val=1 if e==9 else 0
    box(ax,e,1.65,.86,.54,str(val),edge=(TEAL if val else GRAY),fill=(MINT if val else WHITE),fs=9)
ax.annotate('',xy=(9.43,.98),xytext=(.43,.98),arrowprops=dict(arrowstyle='<->',color=TEAL,lw=1.6))
ax.text(4.93,1.17,'9T latency',color=TEAL,weight='bold',ha='center')
ax.annotate('',xy=(10.43,.36),xytext=(.43,.36),arrowprops=dict(arrowstyle='<->',color=PURPLE,lw=1.6))
ax.text(5.43,.60,'10T minimum acceptance interval',color=PURPLE,weight='bold',ha='center')
save(fig,'step3_cycle_repartition.png','Source-derived schedule (not measured waveform). Gk = accumulate Booth digit k. E8 and E9 do not process Booth groups. All state, including the new 41-bit register, has asynchronous active-low reset.')

fig=plt.figure(figsize=(16,9.7),facecolor=WHITE)
title(fig,'Step 3 | datapath and arithmetic register boundary',
      'First partial product at E0; final arithmetic separated from saturation/selection by an E8 register.')
ax=fig.add_axes([.045,.10,.91,.78]); ax.set_xlim(0,16); ax.set_ylim(0,11.1); ax.axis('off')
for y,h,label,col,fc in [(7.52,3.35,'E0  |  First group initialization',ORANGE,'#FCF9F4'),(4.51,2.72,'E1–E7  |  Existing Booth digit & accumulator',BLUE,'#F8FBFD'),(.20,4.02,'E8 and E9  |  Register boundary splits arithmetic from output logic',TEAL,'#F8FCFB')]:
    ax.add_patch(FancyBboxPatch((.08,y),15.84,h,boxstyle='round,pad=.02,rounding_size=.12',facecolor=fc,edgecolor=GRAY,linewidth=1,zorder=0))
    ax.text(.29,y+h-.32,label,fontsize=12.5,color=col,weight='bold',va='center')
box(ax,.52,9.05,1.66,.76,'A [15:0]','signed')
box(ax,3.08,8.62,3.07,1.46,'u_e0_neg | W17','~signext(A) + 0 + cin=1',edge=ORANGE,fill=CREAM)
box(ax,6.94,8.71,3.11,1.28,'PP0 select','0, A, −2A, −A',edge=ORANGE,fill=CREAM)
box(ax,10.89,8.91,2.17,.87,'R [31:0]','E0 captures PP0',edge=ORANGE,fill=CREAM)
box(ax,13.53,8.66,1.88,1.30,'S, q, q_prev','advance one group',fs=10)
arrow(ax,(2.18,9.44),(3.08,9.44)); arrow(ax,(6.15,9.34),(6.94,9.34)); arrow(ax,(10.05,9.34),(10.89,9.34))
ax.text(.55,8.14,'B[1:0] = 00 / 01 / 10 / 11',fontsize=9.5,color=ORANGE)
ax.text(6.94,8.10,'Sign-extend neg17 before doubling; +65536 corner valid.',fontsize=9.1,color=MUTED)
ax.text(13.28,8.10,'S=A<<2; q=B>>2',fontsize=8.3,color=MUTED)
box(ax,.52,5.14,2.36,1.30,'q[1:0], q_prev','existing booth_enc')
box(ax,3.55,5.14,3.02,1.30,'PP select & complement','X from S; Y = X xor neg')
box(ax,7.26,5.14,3.09,1.30,'u_calc | W32','R + Y + neg',edge=BLUE,fill=PALE)
box(ax,11.04,5.14,2.04,1.30,'R','captures D',edge=BLUE,fill=PALE)
box(ax,13.58,5.14,1.85,1.30,'S, q','shift; update prev',fs=10)
arrow(ax,(2.88,5.79),(3.55,5.79));arrow(ax,(6.57,5.79),(7.26,5.79));arrow(ax,(10.35,5.79),(11.04,5.79))
ax.text(.54,4.80,'Exactly one group per edge; existing local CLA + group prefix retained.',fontsize=9.2,color=MUTED)
box(ax,.58,2.34,3.12,.82,'R/product41, Result41','sub_final from op_r')
box(ax,4.32,2.34,3.01,.82,'u_final | W41','unchanged add/subtract',edge=TEAL,fill=MINT)
box(ax,8.00,2.17,2.37,1.18,'final_sum_r [40:0]','E8 latch; reset zero',edge=ORANGE,fill=CREAM,fs=10)
box(ax,11.02,2.34,2.02,.82,'Saturation','compare bits40:39',edge=TEAL,fill=MINT,fs=10)
box(ax,13.73,2.34,1.68,.82,'Result','E9 commit',edge=TEAL,fill=MINT,fs=10)
arrow(ax,(3.70,2.75),(4.32,2.75));arrow(ax,(7.33,2.75),(8.00,2.75));arrow(ax,(10.37,2.75),(11.02,2.75));arrow(ax,(13.04,2.75),(13.73,2.75))
ax.plot([9.18,9.18],[.70,3.55],color=ORANGE,lw=1.2,ls='--',zorder=1)
ax.text(.58,1.46,'E8: hold R,S,q,q_prev; store unsaturated exact widened sum.',fontsize=9.8,color=MUTED)
ax.text(10.58,1.45,'E9: MUL uses held R; CLR selects zero.',fontsize=9.3,color=MUTED)
ax.text(10.58,1.02,'Result does not update before E9.',fontsize=9.3,color=TEAL,weight='bold')
ax.text(9.18,.45,'EXTENDED SUM REGISTER BOUNDARY',ha='center',va='center',fontsize=8.2,color=ORANGE,weight='bold')
save(fig,'step3_datapath.png','Source-only illustration; arrows abstract control/mux wiring, not a mapped netlist or measured delay. E0, E1–E7, E8 and E9 path families require separate actual STA.')
