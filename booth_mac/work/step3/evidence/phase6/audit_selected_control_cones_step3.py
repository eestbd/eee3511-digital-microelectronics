"""Read actual mapped paths and prove only supported small control cones.

The report supplies connected path arcs. Evaluate a cone for common Booth,
E0, E8 or E9 control functions only if every leaf is among known physical
control nets; never infer a flattened RTL identity from a cell name alone.
"""
import argparse
from collections import defaultdict, Counter
import csv
import itertools
from pathlib import Path
import re
from decimal import Decimal
from trace_selected_paths_step3 import parse_pin_nets
from parse_critical_paths_step3 import verify_manifest

FAMILIES = ('GLOBAL_MAX_SETUP','E0_INPUT_TO_R','CALC_ALL_TO_R','E8_ALL_TO_FINAL_SUM',
            'E8_OP_TO_FINAL_SUM','E9_ALL_TO_RESULT','E9_FINAL_SUM_TO_RESULT')
LEAVES = {
    'Booth': ('q[1]', 'q[0]', 'q_prev'),
    'E0': ('B[1]','B[0]'),
    'E8': ('op_r[1]','op_r[0]'),
    'E9 overflow': ('final_sum_r[40]','final_sum_r[39]'),
}

def candidates(values):
    out={}
    h,m,l=values
    out['one'] = m^l
    out['two'] = ((not h) and m and l) or (h and (not m) and (not l))
    out['neg'] = h and not(m and l)
    out['q0_AND_q_prev'] = m and l
    out['q1_OR_q0_AND_q_prev'] = h or (m and l)
    out['q1_AND_q0_OR_q_prev'] = h and (m or l)
    return out

def truth_functions(family, bits):
    if family=='Booth':
        return candidates(bits)
    h,l=bits
    if family=='E0':
        return {'positive_A': not h and l,
                'negative_A': h and l,'negative_2A': h and not l,
                'zero_digit': not h and not l}
    if family=='E8':
        return {'sub_final': h and not l}
    if family=='E9 overflow':
        return {'positive_overflow': not h and l, 'negative_overflow': h and not l,
                'no_overflow': h==l, 'overflow': h!=l}
    raise ValueError(family)

def gate(kind,i):
    family=kind.split('_')[0]
    if family=='MUX2': return i['B'] if i['S'] else i['A']
    if family in ('BUF','CLKBUF'): return i['A']
    if family=='INV': return not i['A']
    if family=='AOI21': return not(i['A'] or (i['B1'] and i['B2']))
    if family=='OAI21': return not(i['A'] and (i['B1'] or i['B2']))
    if family.startswith('AOI') or family.startswith('OAI'):
        suffix=family[3:]
        groups=[]
        for index,s in enumerate(suffix):
            # Nangate A1,A2 ... for groups; single pin may be named A/B.
            names=[chr(65+index)+str(j+1) for j in range(int(s))]
            if len(names)==1 and names[0] not in i:
                names=[chr(65+index)]
            if not all(n in i for n in names): raise KeyError(names)
            groups.append(all(i[n] for n in names) if family.startswith('AOI') else any(i[n] for n in names))
        return not (any(groups) if family.startswith('AOI') else all(groups))
    vs=list(i.values())
    if re.fullmatch(r'NAND[234]',family): return not all(vs)
    if re.fullmatch(r'NOR[234]',family): return not any(vs)
    if re.fullmatch(r'AND[234]',family): return all(vs)
    if re.fullmatch(r'OR[234]',family): return any(vs)
    if family=='XNOR2': return sum(vs)%2==0
    if family=='XOR2': return sum(vs)%2==1
    raise KeyError(kind)

def drivers_and_consumers(cells):
    drivers=defaultdict(list)
    consumers=defaultdict(list)
    for inst,(kind,pins) in cells.items():
        for pin,net in pins.items():
            if pin in ('Z','ZN','Q','QN'): drivers[net].append((inst,kind,pin,pins))
            else: consumers[net].append((inst,kind,pin))
    return drivers,consumers

def evaluate(net,assignment,drivers,cache,visiting):
    if net in assignment: return bool(assignment[net])
    if net in ("1'b0","1'b1"): return net.endswith('1')
    if net in cache: return cache[net]
    if net in visiting or len(drivers[net])!=1: raise KeyError(net)
    inst,kind,pin,pins=drivers[net][0]
    if pin not in ('Z','ZN'): raise KeyError((net,kind,pin))
    visiting.add(net)
    vals={k:evaluate(v,assignment,drivers,cache,visiting)
          for k,v in pins.items() if k not in ('Z','ZN','Q','QN')}
    ans=bool(gate(kind,vals))
    visiting.remove(net)
    cache[net]=ans
    return ans

def check_truth(family,net,drivers):
    leaves=LEAVES[family]
    samples=[]
    expects=defaultdict(list)
    for bits in itertools.product((0,1),repeat=len(leaves)):
        assignment=dict(zip(leaves,bits))
        try:
            v=evaluate(net,assignment,drivers,{},set())
        except (KeyError,RecursionError):
            return None
        samples.append(int(v))
        for name,ref in truth_functions(family,bits).items():
            expects[name].append(int(ref))
            expects['!'+name].append(int(not ref))
    return (' '.join(str(s) for s in samples),
            [k for k,v in expects.items() if v==samples])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trial',type=Path)
    p.add_argument('trace',type=Path)
    args=p.parse_args()
    verify_manifest(args.trial)
    cells=parse_pin_nets(args.trial/'final_native/6_final.v')
    drivers,consumers=drivers_and_consumers(cells)
    with args.trace.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    for family in FAMILIES:
        path=[r for r in rows if r['group']==family and r['role']=='CELL']
        if not path:
            print('NO_TRACED_CELL_ROWS',family)
            continue
        print('PATH_FAMILY',family,len(path),'cell arcs')
        byfan=sorted(path,key=lambda r:int(r['fanout'] or 0),reverse=True)
        for row in byfan[:3]:
            net=row['to_net']
            print('ACTUAL_FANOUT',row['to_pin'],row['kind'],net,row['fanout'],
                  'mapped sinks',len(consumers[net]),
                  dict(Counter((kind,pin) for _,kind,pin in consumers[net])),
                  'delay',row['delay_ns'])
        for row in path:
            for target in LEAVES:
                res=check_truth(target,row['to_net'],drivers)
                if res is None:
                    continue
                truth,matching=res
                if matching:
                    print('EXACT_MAPPED_CONTROL',family,row['to_pin'],row['to_net'],target,
                          'leaves',LEAVES[target], 'truth',truth,'identity',matching)
    print('CONTROL_CONE_AUDIT_COMPLETE')
    print('Only explicit supported small cone matches are identities. Others are unclassified; fanout is mapped connectivity, not a sensitization assertion.')

if __name__=='__main__': main()
