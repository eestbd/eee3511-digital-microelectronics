# Read-only parent/original/Step2 archive audit. Print to stdout.
param([switch]$ParentsOnly)
$ErrorActionPreference='Stop'
$ev=$PSScriptRoot
$s2=(Resolve-Path (Join-Path $ev '../..')).Path
$root=(Resolve-Path (Join-Path $ev '../../../../..')).Path
$s0=Join-Path $root 'booth_mac/work/step0'
$s1=Join-Path $root 'booth_mac/work/step1'
$phys=Join-Path $root 'adder4/evidence/physical/P-20261207-01'
function vh($p,$h,$sz=$null){$f=Get-Item -LiteralPath $p; if((Get-FileHash -LiteralPath $p).Hash-ne$h){throw "Hash mismatch $p"}; if($null-ne$sz -and $f.Length-ne[long]$sz){throw "Size mismatch $p"}}
function vlist($manifest,$base){$n=0; foreach($l in Get-Content -Encoding UTF8 -LiteralPath $manifest){if($l-notmatch'^([0-9a-fA-F]{64})  (.+)$'){throw "Invalid SHA line $l"}; vh (Join-Path $base $Matches[2]) $Matches[1]; $n++}; $n}
function vc($manifest,$base,$pathfield,$sizefield){$n=0; foreach($r in Import-Csv $manifest){vh (Join-Path $base $r.$pathfield) $r.sha256 $r.$sizefield;$n++}; $n}
$n=0; foreach($l in Get-Content -Encoding UTF8 (Join-Path $root 'docs/PROGRESS.md')){if($l-match'^\| (.+?) \| ([0-9a-fA-F]{64}) \|$'){vh (Join-Path $root $Matches[1]) $Matches[2];$n++}};if($n-ne13){throw "Original count $n"};"Original distribution/PDF $n/13 PASS"
$n=vc (Join-Path $root 'adder4/evidence/functional/sha256_manifest.csv') $root 'path_from_project_root' 'size_bytes';if($n-ne24){throw "Phase1 count $n"};"Phase1 $n/24 PASS"
$n=0;foreach($dir in 'server_functional','clk_2p0','clk_1p0'){$b=Join-Path $phys $dir;$n+=vlist (Join-Path $b 'evidence.sha256') $b};if($n-ne126){throw "Phase2 raw count $n"};"Phase2 raw $n/126 PASS"
$n=vc (Join-Path $phys 'report_evidence/derived_sha256.csv') (Join-Path $phys 'report_evidence') 'file' 'bytes';if($n-ne16){throw "Phase2 derived count $n"};"Phase2 derived $n/16 PASS"
$n=0; foreach($r in Import-Csv (Join-Path $s0 'evidence/phase3/phase3_manifest.csv')){if($r.path_from_work_root-eq'tb/tb_booth_mac.v'){vh (Join-Path $s0 'evidence/phase4/pre_phase4_inputs/tb_booth_mac.v') $r.sha256 $r.size_bytes}else{vh (Join-Path $s0 $r.path_from_work_root) $r.sha256 $r.size_bytes};$n++};if($n-ne42){throw "Phase3 count $n"};"Phase3 historical $n/42 PASS"
$n=vc (Join-Path $s0 'evidence/phase4/phase4_manifest.csv') $s0 'path_from_work_root' 'size_bytes';if($n-ne65){throw "Phase4 count $n"};"Phase4 $n/65 PASS"
$n=vc (Join-Path $s0 'evidence/phase5/phase5_manifest.csv') $s0 'path_from_work_root' 'size_bytes';if($n-ne453){throw "Phase5 count $n"};"Step0 Phase5 $n/453 PASS (full preserved evidence)"
$n=vc (Join-Path $s1 'evidence/phase6/step1_manifest.csv') $s1 'path_from_work_root' 'size_bytes';if($n-ne986){throw "Step1 count $n"};"Step1 $n/986 PASS (full preserved evidence)"
vh (Join-Path $s1 'evidence/phase6/s1_07_p0p75/evidence.sha256') 'd03cf0e80762d03743bc52c653e6c4e2947ec4155b4690d3ae3c2d11e5f7b64c'
vh (Join-Path $s1 'evidence/phase6/functional/evidence.sha256') '87a72ba3386a9e0ffd0ba125438e2fc8a93fc5617f1c13768c2e8d52d7954014'
if($ParentsOnly){"Parents-only preserved evidence checked. PASS";return}
$n=vlist (Join-Path $ev 'expected_step2_inputs.sha256') $s2; if($n-ne5){throw "Step2 active input count $n"};"Step2 active inputs $n/5 PASS"
$n=vlist (Join-Path $ev 'functional/evidence.sha256') (Join-Path $ev 'functional');if($n-ne55){throw "Functional count $n"};"Step2 functional archive $n/55 PASS"
$total=0;$trials=Import-Csv (Join-Path $ev 'summary.csv')
foreach($row in $trials){$b=Join-Path $ev $row.variant;$n=vlist (Join-Path $b 'evidence.sha256') $b;$total+=$n;"$($row.variant) raw $n/$n PASS"}
"Step2 all $($trials.Count) trials raw $total/$total PASS"
foreach($dir in Get-ChildItem -LiteralPath $ev -Directory|Where-Object Name -match '^s2_.*_sta_\d+$'){$n=vlist (Join-Path $dir.FullName 'evidence.sha256') $dir.FullName;"$($dir.Name) raw $n/$n PASS"}
$cur=Get-Content -Encoding UTF8 (Join-Path $ev 'server_final_check.log')
$old=Get-Content -Encoding UTF8 (Join-Path $s0 'evidence/phase5/server_final_check.log')
$pat='^[a-f0-9]{64}  orfs/(results|reports)/'
$a=@($cur|Where-Object{$_ -match$pat});$b=@($old|Where-Object{$_ -match$pat})
if($a.Count-ne4 -or $b.Count-ne4 -or (Compare-Object $a $b)){throw 'Part1 remote hash mismatch'}
if($cur-notcontains'STEP2_FINAL_PRESERVATION_OK' -or $cur-notcontains'SSH_EXIT=0'){throw 'remote final missing'}
"Remote Step0 and Step1 preserved and Part1 native 4/4, no own ORFS processes; Step2 archive/inputs confirmed. PASS"
