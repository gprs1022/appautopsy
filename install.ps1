# Run from a local clone; select the skills directory supported by your host.
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$Target,
    [switch]$Force,
    [switch]$DryRun
)
$ErrorActionPreference = 'Stop'
$installerArgs = @((Join-Path $PSScriptRoot 'scripts/install-skills.py'), '--target', $Target)
if ($Force) { $installerArgs += '--force' }
if ($DryRun) { $installerArgs += '--dry-run' }
$pythonCommand = $null
$pythonPrefix = @()
foreach ($candidate in @('py', 'python', 'python3')) {
    if (-not (Get-Command $candidate -ErrorAction SilentlyContinue)) { continue }
    $candidatePrefix = @()
    if ($candidate -eq 'py') { $candidatePrefix = @('-3') }
    & $candidate @candidatePrefix -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>$null
    if ($LASTEXITCODE -eq 0) {
        $pythonCommand = $candidate
        $pythonPrefix = $candidatePrefix
        break
    }
}
if (-not $pythonCommand) { throw 'Python 3.8+ is required. Install Python, reopen the terminal, and retry.' }
& $pythonCommand @pythonPrefix @installerArgs
if ($LASTEXITCODE -ne 0) { throw "Skill installer failed (exit $LASTEXITCODE)." }
