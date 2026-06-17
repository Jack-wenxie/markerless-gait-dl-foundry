$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot

if ($env:MGDF_PYTHON) {
  $python = $env:MGDF_PYTHON
} else {
  $python = $null
  foreach ($candidate in @("python3", "python")) {
    $command = Get-Command $candidate -ErrorAction SilentlyContinue
    if ($command) {
      $python = $command.Source
      break
    }
  }
}

if (-not $python) {
  throw "Python not found. Set MGDF_PYTHON or add python to PATH."
}

$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = Join-Path $repo "src"

& $python -m mgdf.baseline --root $repo --write
exit $LASTEXITCODE
