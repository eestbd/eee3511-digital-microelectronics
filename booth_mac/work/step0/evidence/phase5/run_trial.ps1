param(
 [Parameter(Mandatory=$true)] [string]$Variant,
 [Parameter(Mandatory=$true)] [string]$Period,
 [ValidateSet('default','pyyaml')] [string]$Mode='default'
)
# Phase5 single-trial runner. Invocation each time requires decision from actual previous run.
$ErrorActionPreference='Continue'
$ev=$PSScriptRoot
$r='DM26_060@165.132.46.232'
$opts=@('-o','BatchMode=yes','-o','ConnectTimeout=12','-o','StrictHostKeyChecking=yes')
if($Variant -notmatch '^s0_[0-9]+_p[0-9]+p[0-9]+(_retry[0-9]+)?$' -or $Period -notmatch '^\d+\.\d{2}$'){throw 'Invalid variant or period'}
$dest=Join-Path $ev $Variant
$sshlog=Join-Path $ev "$Variant.ssh.log"
if((Test-Path -LiteralPath $dest) -or (Test-Path -LiteralPath $sshlog)){throw 'Local artifact collision'}
& ssh.exe @opts -T $r "bash ~/booth_mac/evidence/phase5/server_flow.sh $Variant $Period $Mode" 2>&1 | ForEach-Object {"$_"} | Out-File -FilePath $sshlog -Encoding UTF8
$rc=$LASTEXITCODE
Add-Content -Encoding UTF8 $sshlog "SSH_EXIT=$rc"
Get-Content -Encoding UTF8 $sshlog -Tail 10
& scp.exe @opts -r "$($r):/home/DM26_060/booth_mac/evidence/phase5/$Variant" $dest
$scp=$LASTEXITCODE
Write-Output "SCP_EXIT=$scp SSH_EXIT=$rc"
if($scp -ne 0){exit $scp}
exit $rc
