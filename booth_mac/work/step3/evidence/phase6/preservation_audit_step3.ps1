# Read-only parent/original/Step3 archive audit. Print to stdout.
param([switch]$ParentsOnly,[switch]$FunctionalOnly,[string]$SelectedVariant="")
$ErrorActionPreference='Stop'
$ev=$PSScriptRoot
$s3=(Resolve-Path (Join-Path $ev '../..')).Path
$root=(Resolve-Path (Join-Path $ev '../../../../..')).Path
$s0=Join-Path $root 'booth_mac/work/step0'
$s1=Join-Path $root 'booth_mac/work/step1'
$s2=Join-Path $root 'booth_mac/work/step2'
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

$step2Manifest=Join-Path $s2 'evidence/phase6/step2_manifest.csv'
vh $step2Manifest '6128638e612a32548443cef533a259a500c25841305e4638592db13646a33c29'
$n=vc $step2Manifest $s2 'path_from_work_root' 'size_bytes';if($n-ne477){throw "Step2 count $n"};"Step2 $n/477 PASS (full preserved evidence)"
vh (Join-Path $s2 'evidence/phase6/s2_02_p0p70/evidence.sha256') 'eb1af3c0aee28218d8c0547fd4258fe6d7b0164dc66132ecbdeb80774502b4ce'
vh (Join-Path $s2 'evidence/phase6/functional/evidence.sha256') 'f26e69c791f792b2e3f3d29e317eac4bb4a6121cd3a17f04ed451fbd74c09bbf'
if($ParentsOnly){"Parents-only preserved evidence checked. PASS";return}
$n=vlist (Join-Path $ev 'expected_step3_inputs.sha256') $s3; if($n-ne5){throw "Step3 active input count $n"};"Step3 active inputs $n/5 PASS"
function vraw($b){
    $mf=Join-Path $b 'evidence.sha256'
    $seen=@{}
    foreach($l in Get-Content -Encoding UTF8 -LiteralPath $mf){
        if($l-notmatch'^([0-9a-fA-F]{64})  (.+)$'){throw "Invalid SHA line $l"}
        $h=$Matches[1];$rel=$Matches[2]
        $p=[IO.Path]::GetFullPath((Join-Path $b $rel))
        if(-not $p.StartsWith(([IO.Path]::GetFullPath($b).TrimEnd([IO.Path]::DirectorySeparatorChar)+[IO.Path]::DirectorySeparatorChar),[StringComparison]::OrdinalIgnoreCase)){throw "Raw manifest path escapes archive $rel"}
        if($p -eq $mf -or $seen.ContainsKey($p)){throw "Duplicate/self raw path $p"}
        vh $p $h
        $seen[$p]=$true
    }
    $actual=@(Get-ChildItem -LiteralPath $b -File -Recurse|Where-Object FullName -ne $mf)
    if($seen.Count -ne $actual.Count){throw "Raw manifest coverage mismatch $b"}
    foreach($f in $actual){if(-not $seen.ContainsKey($f.FullName)){throw "Unlisted file $($f.FullName)"}}
    $seen.Count
}
$n=vraw (Join-Path $ev 'functional');if($n-ne66){throw "Functional count $n"};"Step3 functional archive $n/66 PASS"
if($FunctionalOnly){"Parents and functional preservation PASS (not a timing claim)";return}
$total=0;$trials=@(Import-Csv (Join-Path $ev 'summary.csv'))
$seenTrial=@{}
foreach($row in $trials){
    if($row.variant -notmatch '^s3_[0-9]+_p[0-9]+p[0-9]{2}(_retry[0-9]+)?$' -or $seenTrial.ContainsKey($row.variant)){throw "Invalid/duplicate trial $($row.variant)"}
    $seenTrial[$row.variant]=$true
    $b=Join-Path $ev $row.variant;$n=vraw $b
    if($n -ne [int]$row.evidence_hash_match -or $n -ne [int]$row.evidence_hash_count){throw "Summary/manifest mismatch $($row.variant)"}
    if($row.flow -eq 'COMPLETE' -and $row.timing -in @('PASS','FAIL') -and $n-ne97){throw "Complete physical archive count $n"}
    $total+=$n;"$($row.variant) raw $n/$n PASS"
}
$actual=@(Get-ChildItem -LiteralPath $ev -Directory|Where-Object Name -match '^s3_[0-9]+_p[0-9]+p[0-9]{2}(_retry[0-9]+)?$')
if($actual.Count-ne$trials.Count){throw 'Physical inventory mismatch'}
foreach($x in $actual){if(-not $seenTrial.ContainsKey($x.Name)){throw "Unrecorded trial $($x.Name)"}}
"Step3 all $($trials.Count) trials raw $total/$total PASS"
$staDirs=@(Get-ChildItem -LiteralPath $ev -Directory|Where-Object Name -match '^s3_.*_sta_\d+$')
foreach($dir in $staDirs){
    $n=vraw $dir.FullName;"$($dir.Name) raw $n/$n PASS"
    if($SelectedVariant -and $dir.Name -match ('^'+[regex]::Escape($SelectedVariant)+'_sta_\d+$') -and $n-ne9){throw "Selected STA archive count $n"}
}
if($SelectedVariant -and -not ($staDirs.Name -match ('^'+[regex]::Escape($SelectedVariant)+'_sta_\d+$'))){throw 'Missing selected supplementary archive'}
$cur=Get-Content -Encoding UTF8 (Join-Path $ev 'server_final_check.log')
$old=Get-Content -Encoding UTF8 (Join-Path $s0 'evidence/phase5/server_final_check.log')
$pat='^[a-f0-9]{64}  orfs/(results|reports)/'
$a=@($cur|Where-Object{$_ -match$pat});$b=@($old|Where-Object{$_ -match$pat})
if($a.Count-ne4 -or $b.Count-ne4 -or (Compare-Object $a $b)){throw 'Part1 remote hash mismatch'}
if($cur-notcontains'STEP3_FINAL_PRESERVATION_OK' -or $cur-notcontains'SSH_EXIT=0'){throw 'remote final missing'}
if($SelectedVariant){
    $expected=(Get-FileHash (Join-Path $ev "$SelectedVariant/inputs/orfs/seq/constraint.sdc")).Hash.ToLower()
    $localLine="$expected  orfs/seq/constraint.sdc"
    if(-not($cur|Where-Object{$_ -eq $localLine})){throw 'Remote selected SDC hash missing'}
}
"Remote Step0/1/2 preserved and Part1 native 4/4, no own ORFS processes; Step3 archive/inputs confirmed. PASS"
