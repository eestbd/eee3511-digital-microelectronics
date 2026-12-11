"""Verify actual supplemental simulation results tied to frozen top and TB."""
from pathlib import Path
from hashlib import sha256
import re
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
EV=HERE.parents[1]
RAW=EV/'functional'
TOP_SHA='722b5001f52968ea2cc5e355f41858c87a03d6eb87988d83c7eda6ee4d21c91f'
TB_SHA='e941e2b8c348a7f102afca81dbca557ed8d4a35fec99a6b66f105ef2fc9cb009'
EXPECTED='STEP3_SCHEDULE_SUMMARY E0_VECTORS=262144 FULL=1175 ABORT=2 RESETS=3 SCHEDULE_CHECKS=141192 FAIL=0 TIMEOUT=0'
def digest(path): return sha256(path.read_bytes()).hexdigest()
lines=(RAW/'evidence.sha256').read_text().splitlines()
assert len(lines)==66
seen=set()
for line in lines:
    h,p=line.split('  ',1)
    assert p.startswith('./') and p not in seen
    assert digest(RAW/p)==h
    seen.add(p)
assert digest(RAW/'inputs/rtl/booth_mac_seq.v')==TOP_SHA
assert digest(EV.parents[1]/'rtl/booth_mac_seq.v')==TOP_SHA
assert digest(RAW/'inputs/tb_step3_schedule.v')==TB_SHA
assert digest(EV/'tb_step3_schedule.v')==TB_SHA
assert {'./inputs/rtl/booth_mac_seq.v','./inputs/tb_step3_schedule.v','./schedule_sim.log','./schedule_compile.log','./schedule.vvp'} <= seen
for name in ['schedule_compile','schedule_sim','adder17_elaboration']:
    assert (RAW/f'{name}.exit.txt').read_text().splitlines()==['exit=0','tee_exit=0'],name
assert (RAW/'schedule_compile.log').stat().st_size==0
assert (RAW/'adder17_elaboration.log').stat().st_size==0
assert (RAW/'schedule.vvp').stat().st_size>0
cmd=(RAW/'schedule_compile.command.txt').read_text().split()
assert cmd==['iverilog','-g2005','-Wall','-s','tb_step3_schedule','-o','schedule.vvp','inputs/tb_step3_schedule.v','inputs/rtl/adder.v','inputs/rtl/booth_enc.v','inputs/rtl/booth_mac_seq.v']
assert (RAW/'schedule_sim.command.txt').read_text().split()==['vvp','-n','schedule.vvp']
log=(RAW/'schedule_sim.log').read_text().splitlines()
assert log.count(EXPECTED)==1 and log.count('STEP3_SCHEDULE_PASS')==1
assert not any(s.startswith(('STEP3_SCHEDULE_FAIL','STEP3_SCHEDULE_TIMEOUT')) for s in log)
state=0x3A17C0DE
for k in range(2*128):
    state^=state<<13; state&=0xffffffff
    state^=state>>17; state&=0xffffffff
    state^=state<<5; state&=0xffffffff
assert state==0xc2093fcd
assert log.count(f'STEP3_SCHEDULE_SEED INITIAL=3A17C0DE FINAL={state:08x} RANDOM=128')==1
assert 65536*4==262144 and 16+128+1030+1==1175
assert 1175*10*12+(4+9)*12+3*12==141192
assert re.match(r'inputs/tb_step3_schedule\.v:\d+: \$finish called at \d+ \(1ps\)',log[-1])
print(f'ACTUAL_ARCHIVE_HASH_PASS {len(seen)}/{len(lines)}')
print(f'ACTUAL_SOURCE_SHA TOP={TOP_SHA} TB={TB_SHA}')
print('ACTUAL_COMMANDS_PASS compile, W17 elaboration, simulation, all 0 exit/tee; 0 compiler diagnostics')
print(EXPECTED)
print(f'SEED_REPLAY_PASS initial=3A17C0DE final={state:08x} rng draws=256')
print('INDEPENDENT_COUNT_PASS 262144=65536*4; 1175=16+128+1030+1; 141192=1175*10*12+(4+9)*12+3*12')
print('STEP3_SUPPLEMENTAL_AUDIT_PASS')

W,H=1790,1050
im=Image.new('RGB',(W,H),'white')
d=ImageDraw.Draw(im)
navy='#182D45'; blue='#1D648D'; teal='#0D776C'; warm='#BA5A1F'; muted='#526477'; gray='#D0DCE3'
def font(size,bold=False,mono=False):
    for name in (['C:/Windows/Fonts/consola.ttf'] if mono else ['C:/Windows/Fonts/segoeuib.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf']):
        if Path(name).exists(): return ImageFont.truetype(name,size)
    raise RuntimeError('report font not available')
def txt(x,y,s,size=25,fill=navy,bold=False,mono=False): d.text((x,y),s,font=font(size,bold,mono),fill=fill)
txt(70,55,'Step 3 | Supplemental schedule verification',52,bold=True)
txt(72,120,'Actual official-server simulation • unchanged common TB validated separately',28,muted)
d.rounded_rectangle((70,188,1720,272),radius=16,fill='#E8F6F2',outline='#0D776C',width=2)
txt(95,206,'PASS',39,teal,True)
txt(270,220,'All 66 raw evidence hashes match; compile/execute exits and tee exits = 0.',27,teal)
items=[
 ('Exhaustive E0 PP combinations','262,144 / 262,144',blue,'All 65,536 signed A encodings × 4 first-digit codes'),
 ('Completed transactions','1,175 / 1,175',blue,'16 directed + 128 random + 1,030 saturation/clear/recovery + 1 recovery'),
 ('Per-edge register assertions','141,192 / 141,192',teal,'12 registers per observed edge including E8 and E9, busy inputs, E10'),
 ('Aborts and async resets','2 / 2    •    3 / 3',warm,'Abort after E3 and after E8 before output commit; reset new latch'),
 ('Failure / timeout','0 / 0',teal,'Observed exact success marker and no FAIL / TIMEOUT lines'),
]
y=310
for idx,(label,value,color,desc) in enumerate(items):
    d.rounded_rectangle((70,y,1720,y+116),radius=12,outline=gray,width=2,fill='#F7FAFC' if idx%2==0 else 'white')
    txt(96,y+14,label,29,bold=True)
    txt(96,y+62,desc,23,muted)
    vfont=font(33,True,True)
    d.text((1690-d.textlength(value,font=vfont),y+16),value,font=vfont,fill=color)
    y+=127
txt(74,958,'Independent deterministic xorshift32 seed: 3A17C0DE → C2093FCD',24,muted,mono=True)
txt(74,994,'Raw source: functional/schedule_sim.log and functional/evidence.sha256; derived count and hash cross-check.',23,muted)
out=HERE/'schedule_summary.png'
im.save(out)
with Image.open(out) as check_image:
    check_image.load()
    assert check_image.size==(W,H)
print(f'PNG_DECODE_PASS {out.name} {W}x{H}')
