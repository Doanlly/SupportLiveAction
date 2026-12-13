<#
.SYNOPSIS
  Install the SWE.3 (SDD + Kotlin code) skills of the LiveApp agent into a workspace.

.DESCRIPTION
  Copies  .claude\skills\<skill>\  (7 skills incl. references and scripts),  _COMMON\  and the SDD template
  into <Workspace>, so that Claude Code can be opened at the workspace root where docs\ and src\ live.
  Nothing under <Workspace>\docs or <Workspace>\src is touched. The original agent folder is left unchanged.
  Existing files are NOT overwritten unless -Force is given. Python caches are skipped.
  ASCII-only on purpose (Windows PowerShell 5.1 reads BOM-less files as ANSI).

.PARAMETER Workspace
  Target workspace root. Default: two levels above the agent folder (C:\AZ_Project\LiveApp for the standard layout).

.PARAMETER Force
  Overwrite existing files of the same name.

.PARAMETER WithSample
  Also copy sample\ (small worked example, component 'matcher') to <Workspace>\_sample_swe3\ .

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .claude\skills\install.ps1
  powershell -ExecutionPolicy Bypass -File .claude\skills\install.ps1 -Workspace D:\LiveApp -Force -WhatIf
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]$Workspace,
    [switch]$Force,
    [switch]$WithSample
)

$ErrorActionPreference = 'Stop'

$skillsDir = $PSScriptRoot                                   # <agent>\.claude\skills
$agentDir  = (Resolve-Path (Join-Path $skillsDir '..\..')).Path
if (-not $Workspace) { $Workspace = (Resolve-Path (Join-Path $agentDir '..\..')).Path }
if (-not (Test-Path -LiteralPath $Workspace)) { throw "Workspace not found: $Workspace" }
$Workspace = (Resolve-Path -LiteralPath $Workspace).Path

if ($Workspace -eq $agentDir) { throw 'Workspace must differ from the agent folder.' }

Write-Host "Agent folder : $agentDir"
Write-Host "Workspace    : $Workspace"

$expected = @('pipeline-orchestrator', 'unit-decompose-specify', 'dynamic-design', 'finalize-design',
              'code-construct', 'design-code-review', 'listener-flow-migration')
$script:copied = 0
$script:skipped = 0

function Copy-Tree {
    param([string]$From, [string]$To)
    Get-ChildItem -LiteralPath $From -Recurse -File -Force |
        Where-Object { $_.FullName -notmatch '\\__pycache__\\' -and $_.Extension -ne '.pyc' } |
        ForEach-Object {
            $rel = $_.FullName.Substring($From.Length).TrimStart('\')
            $dest = Join-Path $To $rel
            if ((Test-Path -LiteralPath $dest) -and -not $Force) { $script:skipped++; return }
            if ($PSCmdlet.ShouldProcess($dest, 'Copy')) {
                New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
                Copy-Item -LiteralPath $_.FullName -Destination $dest -Force
                $script:copied++
            }
        }
}

foreach ($s in $expected) {
    $src = Join-Path $skillsDir $s
    if (-not (Test-Path -LiteralPath (Join-Path $src 'SKILL.md'))) { Write-Warning "Skill missing, skipped: $s"; continue }
    Copy-Tree -From $src -To (Join-Path $Workspace ".claude\skills\$s")
}

# shared binding rules + optional dormant tools + template
Copy-Tree -From (Join-Path $agentDir '_COMMON') -To (Join-Path $Workspace '_COMMON')
if (Test-Path -LiteralPath (Join-Path $agentDir '_dormant')) {
    Copy-Tree -From (Join-Path $agentDir '_dormant') -To (Join-Path $Workspace '_dormant')
}
$tpl = Join-Path $agentDir 'LD_SWE3_SDD_[Component_Name].md'
$tplDest = Join-Path $Workspace 'LD_SWE3_SDD_[Component_Name].md'
if (Test-Path -LiteralPath $tpl) {
    if ((Test-Path -LiteralPath $tplDest) -and -not $Force) { $script:skipped++ }
    elseif ($PSCmdlet.ShouldProcess($tplDest, 'Copy')) { Copy-Item -LiteralPath $tpl -Destination $tplDest -Force; $script:copied++ }
}
if ($WithSample) { Copy-Tree -From (Join-Path $agentDir 'sample') -To (Join-Path $Workspace '_sample_swe3') }

# make sure the I/O folders exist (empty is fine)
foreach ($d in @('docs\SWE.3', 'docs\REVIEW', 'src')) {
    $p = Join-Path $Workspace $d
    if (-not (Test-Path -LiteralPath $p) -and $PSCmdlet.ShouldProcess($p, 'Create folder')) { New-Item -ItemType Directory -Force -Path $p | Out-Null }
}

Write-Host ("Done. Copied {0} file(s), skipped {1} existing (use -Force to overwrite)." -f $script:copied, $script:skipped)
Write-Host 'Next: open Claude Code in the workspace root and start with the pipeline-orchestrator skill (see README.md).'
Write-Host 'Validators (from workspace root):  py -3 -I .claude\skills\dynamic-design\scripts\validate_phase_b.py <Component>'
