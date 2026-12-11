param(
 [Parameter(Mandatory=$true)] [string]$Variant,
 [Parameter(Mandatory=$true)] [string]$Period
)
# Step3 single trial, called only after actual preceding result.
$ErrorActionPreference='Continue'
$ev=$PSScriptRoot
$r='DM26_060@165.132.46.232'
$opts=@('-o','BatchMode=yes','-o','ConnectTimeout=12','-o','StrictHostKeyChecking=yes')
if($Variant -notmatch '^s3_[0-9]+_p[0-9]+p[0-9]{2}(_retry[0-9]+)?$' -or $Period -notmatch '^\d+\.\d{2}$'){throw 'Invalid variant or period'}
$dest=Join-Path $ev $Variant; $sshlog=Join-Path $ev "$Variant.ssh.log"
if((Test-Path -LiteralPath $dest) -or (Test-Path -LiteralPath $sshlog)){throw 'Local artifact collision'}
& ssh.exe @opts -T $r "bash ~/booth_mac/evidence/phase6_step3/server_flow_step3.sh $Variant $Period default" 2>&1 | ForEach-Object {"$_"} | Out-File -FilePath $sshlog -Encoding UTF8
$rc=$LASTEXITCODE
Add-Content -Encoding UTF8 $sshlog "SSH_EXIT=$rc"
Get-Content -Encoding UTF8 $sshlog -Tail 12
& scp.exe @opts -r "$($r):/home/DM26_060/booth_mac/evidence/phase6_step3/$Variant" $dest
$scp=$LASTEXITCODE
Write-Output "SCP_EXIT=$scp SSH_EXIT=$rc"
if($scp -ne 0){exit $scp}
exit $rc
