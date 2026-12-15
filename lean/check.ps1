$ErrorActionPreference = "Stop"

$leanExe = $null
foreach ($candidate in @(
  "$env:USERPROFILE\kidotic\lean\lean-4.32.0-windows\bin\lean.exe",
  "C:\Users\Administrator\kidotic\lean\lean-4.32.0-windows\bin\lean.exe"
)) {
  if (Test-Path $candidate) { $leanExe = $candidate; break }
}
if (-not $leanExe) {
  $cmd = Get-Command lean -ErrorAction SilentlyContinue
  if ($cmd) { $leanExe = $cmd.Source }
}
if (-not $leanExe) {
  Write-Error "Lean 4 executable not found."
  exit 1
}

$leanDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "[lean] compiling KidoticCore.lean"
& $leanExe -E warning -o "$leanDir\KidoticCore.olean" "$leanDir\KidoticCore.lean"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$env:LEAN_PATH = $leanDir
Write-Host "[lean] running axiom audit (verify.lean)"
$out = & $leanExe "$leanDir\verify.lean" 2>&1
$out | ForEach-Object { Write-Host $_ }
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if ($out -match "sorryAx") {
  Write-Error "FAILED: sorryAx detected in verified theorems."
  exit 1
}
Write-Host "[lean] ok: all Stage 1 theorems depend only on core axioms (0 sorryAx)."
