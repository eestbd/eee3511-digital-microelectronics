#!/usr/bin/env python3
"""Read-only Step3 source scope and independent algebraic schedule audit.

Actual HDL behavior requires the separate official simulation gate.
"""
from pathlib import Path
import hashlib
import re

EVIDENCE = Path(__file__).resolve().parent
STEP3 = EVIDENCE.parents[1]
PARENT = STEP3.parent / 'step2' / 'evidence' / 'phase6' / 's2_02_p0p70' / 'inputs'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def code(text):
    return re.sub(r'//[^\n]*|/\*.*?\*/|\s+', '', text, flags=re.S)


def sign(value, bits):
    value &= (1 << bits) - 1
    return value - (1 << bits) if value & (1 << (bits - 1)) else value


def audit_sources():
    manifest = (EVIDENCE / 'parent_inputs.sha256').read_text(encoding='utf-8-sig').splitlines()
    assert len(manifest) == 6
    unchanged = 0
    for line in manifest:
        digest, relative = line.split()
        old, new = PARENT / relative, STEP3 / relative
        assert sha(old) == digest, f'Parent mismatch: {relative}'
        if relative == 'rtl/booth_mac_seq.v':
            assert sha(new) != digest, 'Missing approved change'
        else:
            assert old.read_bytes() == new.read_bytes(), f'Outside scope: {relative}'
            unchanged += 1
        print(f'SCOPE {relative}: parent={sha(old)} candidate={sha(new)}')
    assert unchanged == 5
    old = code((PARENT/'rtl/booth_mac_seq.v').read_text())
    new = code((STEP3/'rtl/booth_mac_seq.v').read_text())
    assert re.search(r'modulebooth_mac_seq\(.*?\);', new).group(0) == re.search(r'modulebooth_mac_seq\(.*?\);', old).group(0)
    assert re.findall(r'localparam\[1:0\].*?;', old) == re.findall(r'localparam\[1:0\].*?;', new)
    existing_cones = [
        r'booth_encu_enc\(.*?\);',
        r'assignX=.*?;', r'assignY=.*?;',
        r'adder#\(\.W\(32\)\)u_calc\(.*?\);',
        r'assignproduct41=.*?;', r'assignresult41=.*?;',
        r'assignsub_final=.*?;', r'assignfinal_b=.*?;',
        r'adder#\(\.W\(41\)\)u_final\(.*?\);',
    ]
    for pattern in existing_cones:
        assert re.search(pattern, old).group(0) == re.search(pattern, new).group(0), pattern
    assert 'adder#(.W(17))u_e0_neg(.a(~{A[15],A}),.b(17\'b0),.cin(1\'b1),.s(e0_neg17),.cout());' in new
    assert "assigne0_pos32={{16{A[15]}},A};" in new
    assert "assigne0_neg32={{15{e0_neg17[16]}},e0_neg17};" in new
    assert "assigne0_pp=B[1]?(B[0]?e0_neg32:(e0_neg32<<1)):(B[0]?e0_pos32:32'sd0);" in new
    assert "S<=e0_pos32<<2;q<=B>>2;R<=e0_pp;q_prev<=B[1];cnt<=3'd0;state<=CALC;" in new
    assert "if(cnt==3'd7)beginfinal_sum_r<=final_sum;state<=DONE;endelsebeginR<=D;S<=S<<2;q<=q>>2;q_prev<=q[1];cnt<=cnt+3'd1;end" in new
    assert "case(final_sum_r[40:39])2'b01:Result<={1'b0,{39{1'b1}}};2'b10:Result<={1'b1,{39{1'b0}}};default:Result<=final_sum_r[39:0];endcase" in new
    assert "2'b00:Result<={{8{R[31]}},R};" in new
    assert "2'b11:Result<=40'sd0;" in new
    assert "out_valid<=1'b1;state<=IDLE;" in new
    assert re.findall(r'final_sum_r<=[^;]*;', new) == ["final_sum_r<=41'd0;", 'final_sum_r<=final_sum;']
    reset_old = re.search(r'if\(!rst_n\)begin(.*?)endelsebegin', old).group(1)
    reset_new = re.search(r'if\(!rst_n\)begin(.*?)endelsebegin', new).group(1)
    assert reset_new.replace("final_sum_r<=41'd0;", '') == reset_old
    assert 'always@(posedgeclkornegedgerst_n)' in old and 'always@(posedgeclkornegedgerst_n)' in new
    datapath_tokens = new.replace('`timescale1ns/1ps', '').replace("cnt<=cnt+3'd1;", '')
    assert '+' not in datapath_tokens and '*' not in datapath_tokens and '-' not in datapath_tokens and '/' not in datapath_tokens
    assert new.count('always@') == 1
    print('SOURCE_SCOPE_PASS interface and FSM identical, adder/encoder/CALC/final combinational cones unchanged; only top changed; 5/5 other inputs preserved.')
    print('SOURCE_SCHEDULE_PASS exact E0 group initialization, E1..E7 group update, E8 widened final latch, E9 saturation/commit mapped source; async reset unchanged plus new latch; top + only counter; no forbidden operators.')


def audit_algebra():
    first_count = 0
    for raw_a in range(1 << 16):
        a = sign(raw_a, 16)
        sx17 = a & ((1 << 17) - 1)
        neg17 = sign((~sx17 + 1), 17)
        assert neg17 == -a
        # The proposed source sign-extends neg17 before doubling.
        for code_b in range(4):
            b0, b1 = code_b & 1, (code_b >> 1) & 1
            digit = b0 - 2*b1
            actual_symbolic = ((neg17 if b0 else (neg17 << 1)) if b1 else (a if b0 else 0))
            assert sign(actual_symbolic, 32) == a*digit
            first_count += 1
    assert first_count == 262144
    for b in range(1 << 16):
        reconstruction = 0
        for group in range(8):
            high = (b >> (2*group + 1)) & 1
            mid = (b >> (2*group)) & 1
            overlap = ((b >> (2*group - 1)) & 1) if group else 0
            reconstruction += (mid + overlap - 2*high) << (2*group)
        assert reconstruction == sign(b, 16)
    pmin, pmax = -(1 << 15)*((1 << 15)-1), (1 << 30)
    mn40, mx40 = -(1 << 39), (1 << 39)-1
    mn41, mx41 = -(1 << 40), (1 << 40)-1
    for a in (mn40, mx40):
        for p in (pmin, pmax):
            assert mn41 <= a+p <= mx41 and mn41 <= a-p <= mx41
    print(f'ALGEBRA_E0 symbolic integer identity verified for {first_count} signed A/code combinations (not HDL simulation).')
    print('ALGEBRA_RADIX4 exact reconstruction verified for all 65536 B words; one group per E0..E7, E8 no group, E9 commit, E10 next acceptance.')
    print('ALGEBRA_WIDE 17-bit -A covers +/-32768, sign extension before doubling covers +65536; 41-bit sum/sub covers 40-bit previous result +/- every signed 16x16 product.')


if __name__ == '__main__':
    audit_sources()
    audit_algebra()
    print('STEP3_STATIC_AUDIT_PASS (scope/source/algebra only; functional/physical execution separate).')
