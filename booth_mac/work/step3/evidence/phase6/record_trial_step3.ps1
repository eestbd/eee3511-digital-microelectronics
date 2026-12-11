param([Parameter(Mandatory=$true)][string]$Variant,[Parameter(Mandatory=$true)][string]$NextDecision)
$ErrorActionPreference='Stop'
$ev=$PSScriptRoot
$p=Join-Path $ev $Variant
$analysis=Join-Path $ev "$Variant.analysis.json"
if(Test-Path $analysis) { $m=Get-Content -Encoding UTF8 -Raw $analysis | ConvertFrom-Json }
else {
  $raw=@(& python -B (Join-Path $ev 'analyze_trial.py') $p)
  if($LASTEXITCODE -ne 0){throw 'analysis execution failed'}
  [IO.File]::WriteAllLines($analysis,[string[]]$raw,[Text.UTF8Encoding]::new($false))
  $m=($raw -join "`n")|ConvertFrom-Json
}
$summary=Join-Path $ev 'summary.csv'
if(Test-Path $summary){if((Import-Csv $summary).variant -contains $Variant){throw "Trial already recorded: $Variant"}}
$setup=$m.setup.global_path.paths | Select-Object -First 1
$hold=$m.hold.global_path.paths | Select-Object -First 1
$row=[pscustomobject]@{
 variant=$Variant; period_ns=$m.period_ns; flow=$m.flow_status; make_exit=$m.make_exit; tee_exit=$m.tee_exit; timing=$m.timing_status
 setup_ws_ns=$m.setup.worst_slack_ns; setup_violations=$m.setup.violation_count_json; setup_tns_ns=$m.setup.tns_ns
 hold_ws_ns=$m.hold.worst_slack_ns; hold_violations=$m.hold.violation_count_json; hold_tns_ns=$m.hold.tns_ns
 design_area_um2=$m.area.design_area_um2_native_report
 setup_start=$setup.startpoint; setup_end=$setup.endpoint; hold_start=$hold.startpoint; hold_end=$hold.endpoint
 evidence_hash_match=$m.integrity.matched; evidence_hash_count=$m.integrity.count
 started_server=(Get-Content (Join-Path $p 'started_at.txt') -ErrorAction SilentlyContinue)
 finished_server=(Get-Content (Join-Path $p 'finished_at.txt') -ErrorAction SilentlyContinue)
 next_decision=$NextDecision
}
$row|Export-Csv -Path $summary -Append -NoTypeInformation -Encoding UTF8
$now=Get-Date -Format 'HH:mm'
$log= @"

### $now — S3-20261207-01 (Verifier / Recorder: $Variant)

- Clock $($row.period_ns) ns. Flow $($row.flow), make/tee exit $($row.make_exit)/$($row.tee_exit); final Timing **$($row.timing)**. Setup worst $($row.setup_ws_ns) ns / count=$($row.setup_violations) / TNS=$($row.setup_tns_ns) ns; hold worst $($row.hold_ws_ns) ns / count=$($row.hold_violations) / TNS=$($row.hold_tns_ns) ns. Design area $($row.design_area_um2) µm² (native report).
- Setup start: $($row.setup_start) → $($row.setup_end); hold start: $($row.hold_start) → $($row.hold_end). Exact global JSON + report cross-check, raw archive $($row.evidence_hash_match)/$($row.evidence_hash_count) hashes. Server $($row.started_server) to $($row.finished_server), actual local archived evidence step3/evidence/phase6/$Variant/, $Variant.analysis.json, summary.csv and SSH log.
- Validation issues: $($m.issues -join '; '); next decision: $NextDecision
"@
$project=(Resolve-Path (Join-Path $ev '../../../../..')).Path
[IO.File]::AppendAllText((Join-Path $project 'docs/PROGRESS.md'),$log+"`n",[Text.UTF8Encoding]::new($false))
$row|Format-List
