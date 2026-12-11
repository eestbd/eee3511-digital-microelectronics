"""Phase5 read-only sweep audit. Rechecks each trial and exact allowed changes."""
from pathlib import Path
import hashlib, re, csv, json
from analyze_trial import analyze

ev = Path(__file__).resolve().parent
work = ev.parents[1]
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def verifylist(path, root):
    lines=path.read_text(encoding='utf-8').splitlines()
    for line in lines:
        h, rel = line.split('  ', 1)
        assert sha(root / rel) == h, rel
    return len(lines)
ref = ev / 'reference'
assert verifylist(ref / 'reference.sha256', ref) == 6
distributed = (ref / 'constraint_distributed.sdc').read_bytes()
q03=(ref / 'constraint_q03.sdc').read_bytes()
assert q03 == distributed + b'set_false_path -from [get_ports rst_n]\n'
assert (ref / 'config.mk').read_bytes() == (work / 'orfs/seq/config.mk').read_bytes()
print('Config byte-identical, Q03 exactly one appended line; reference manifest 6/6')
rows=list(csv.DictReader((ev / 'summary.csv').open(encoding='utf-8-sig')))
seen=set()
for r in rows:
    v=r['variant']
    assert v not in seen
    seen.add(v)
    trial=ev/v
    m=analyze(trial)
    assert m['integrity']['matched'] == m['integrity']['count']
    assert m['flow_status'] == r['flow'] and m['timing_status'] == r['timing']
    assert m['period_ns'] == float(r['period_ns'])
    assert verifylist(ref/'expected_frozen.sha256', trial/'inputs') == 5
    sdc=(trial/'inputs/orfs/seq/constraint.sdc').read_bytes()
    pattern=rb'(?m)^([ \t]*set[ \t]+clk_period[ \t]+)[0-9.]+'
    assert len(re.findall(pattern,sdc)) == 1
    reverse=re.sub(pattern,lambda t:t.group(1)+b'2.0',sdc)
    assert reverse==q03
    assert (trial/'inputs/orfs/seq/config.mk').read_bytes()==(ref/'config.mk').read_bytes()
    assert (trial/'inputs/tb/tb_booth_mac.v').read_bytes()==(work/'tb/tb_booth_mac.v').read_bytes()
    native=(trial/'native_source_hashes.log').read_text().splitlines()
    for item in native:
        h, remote = item.split('  ',1)
        f=trial/Path(remote).name
        assert sha(f)==h,(v,str(f))
    assert str(m['setup']['worst_slack_ns']) == str(float(r['setup_ws_ns']))
    assert str(m['hold']['worst_slack_ns']) == str(float(r['hold_ws_ns']))
    assert m['area']['design_area_um2_native_report']==float(r['design_area_um2'])
    assert m['setup']['violation_count_json']==int(r['setup_violations'])
    assert m['hold']['violation_count_json']==int(r['hold_violations'])
    print(f'{v}: actual source 5/5; period-only SDC; native {len(native)}/4; raw manifest {m["integrity"]["matched"]}/{m["integrity"]["count"]}; {m["flow_status"]}/{m["timing_status"]}')
print('SWEEP AUDIT PASS (source, raw evidence integrity, exact result reparse; not standalone boundary judgment)')
