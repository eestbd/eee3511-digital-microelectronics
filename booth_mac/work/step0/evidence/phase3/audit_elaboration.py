"""Read compiler evidence and generated VVP hierarchy; never execute the VVP."""
from pathlib import Path
import hashlib
import re


EVIDENCE = Path(__file__).resolve().parent
WORK = EVIDENCE.parent.parent
SERVER = EVIDENCE / "server_compile"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


count = 0
for line in (SERVER / "evidence.sha256").read_text(encoding="utf-8").splitlines():
    digest, path = line.split(maxsplit=1)
    assert sha(SERVER / path.lstrip("*")) == digest, path
    count += 1
print(f"Remote-to-PC evidence SHA-256: {count}/{count} PASS")
for line in (EVIDENCE / "expected_work_inputs.sha256").read_text().splitlines():
    digest, path = line.split(maxsplit=1)
    assert sha(WORK / path) == digest, path
print("Active work source manifest: PASS")
for name in ("adder.v", "booth_enc.v", "booth_mac_seq.v"):
    assert sha(WORK / "rtl" / name) == sha(SERVER / "rtl_snapshot" / name), name
print("Active work RTL = server compiler snapshot: 3/3 PASS")

for name in ("encoder_elaboration", "adder32_elaboration", "adder41_elaboration", "top_compile"):
    status = dict(l.split("=", 1) for l in (SERVER / f"{name}.exit.txt").read_text().splitlines())
    log = (SERVER / f"{name}.log").read_text(encoding="utf-8")
    assert status == {"exit": "0", "tee_exit": "0"}
    assert not log.strip(), f"Compiler diagnostics in {name}: {log}"
    print(f"{name}: exit=0, tee_exit=0, no diagnostics")

vvp = (SERVER / "rtl_check.vvp").read_text(encoding="utf-8")
scope_start = list(re.finditer(r'(?m)^(\S+) \.scope (module|generate), "([^"]+)" "([^"]+)"[^\n]*;', vvp))
modules, generated = {}, {}
for i, m in enumerate(scope_start):
    sid, kind, name, module_type = m.group(1, 2, 3, 4)
    section = vvp[m.end(): scope_start[i + 1].start() if i + 1 < len(scope_start) else len(vvp)]
    if kind == "module":
        ports = {n: (d, int(w)) for d, w, n in
                 re.findall(r'\.port_info \d+ /(INPUT|OUTPUT|INOUT) (\d+) "([^"]+)";', section)}
        w = re.search(r'\.param/l "W" [^\n]*C4<([01]+)>;', section)
        modules[name] = (sid, module_type, ports, int(w.group(1), 2) if w else None)
    else:
        parent = re.search(r", (S_\S+);$", m.group(0)).group(1)
        bit = re.fullmatch(r"g_bit\[(\d+)\]", name)
        assert bit, name
        generated.setdefault(parent, []).append(int(bit.group(1)))

assert set(modules) == {"booth_mac_seq", "u_calc", "u_enc", "u_final"}
expected_top = {"clk": ("INPUT", 1), "rst_n": ("INPUT", 1), "in_valid": ("INPUT", 1),
                "op": ("INPUT", 2), "A": ("INPUT", 16), "B": ("INPUT", 16),
                "out_valid": ("OUTPUT", 1), "Result": ("OUTPUT", 40)}
assert modules["booth_mac_seq"][1:3] == ("booth_mac_seq", expected_top)
assert modules["u_enc"][1:3] == ("booth_enc", {"bits": ("INPUT", 3), "one": ("OUTPUT", 1),
                                            "two": ("OUTPUT", 1), "neg": ("OUTPUT", 1)})
print("Actual elaborated top port map and Booth encoder connections: PASS")
for name, width in (("u_calc", 32), ("u_final", 41)):
    sid, module_type, ports, parameter_w = modules[name]
    assert module_type == "adder" and parameter_w == width
    assert ports == {"a": ("INPUT", width), "b": ("INPUT", width),
                     "cin": ("INPUT", 1), "s": ("OUTPUT", width), "cout": ("OUTPUT", 1)}
    assert sorted(generated[sid]) == list(range(width))
    print(f"{name}: W={parameter_w}, connected ports {ports}, g_bit[0..{width-1}] ({width} stages) PASS")
assert sum(len(v) for v in generated.values()) == 73
print("Elaboration artifact only; no vvp execution, no unit/full functional simulation, no synthesis.")
