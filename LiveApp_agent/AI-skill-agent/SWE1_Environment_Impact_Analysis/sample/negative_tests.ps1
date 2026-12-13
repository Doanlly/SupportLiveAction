# negative_tests.ps1 - chung minh cac guard cua tools\write_impact_table.py (chay tu thu muc agent SWE1_Environment_Impact_Analysis)
#   powershell -ExecutionPolicy Bypass -File sample\negative_tests.ps1
# Chay sau sample\run_sample.ps1. Chi doc sample\output\ va sample\input\; moi thu nghiem ghi vao thu muc tam %TEMP%\ld_env_negtests.
# Khong mang, khong git.
$ErrorActionPreference = "Stop"
$tool = (Resolve-Path "tools\write_impact_table.py").Path
$base = (Resolve-Path "sample\output\LD_SWE1_LiveGuardian_SRS.md").Path
$orig = (Resolve-Path "sample\input\LD_SWE1_LiveGuardian_SRS.md").Path
$tmp  = Join-Path $env:TEMP "ld_env_negtests"
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
New-Item -ItemType Directory $tmp | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding($false)
$script:fails = 0

function Quote($s) { if ($s -match '[\s()]') { '"' + $s + '"' } else { $s } }
function RunTool([string[]]$a, [string]$script = $tool) {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = "py"
    $psi.Arguments = "-3 -I " + (Quote $script) + " " + (($a | ForEach-Object { Quote $_ }) -join " ")
    $psi.RedirectStandardOutput = $true; $psi.RedirectStandardError = $true; $psi.UseShellExecute = $false
    $psi.StandardOutputEncoding = [Text.Encoding]::UTF8; $psi.StandardErrorEncoding = [Text.Encoding]::UTF8
    $p = [Diagnostics.Process]::Start($psi)
    $o = $p.StandardOutput.ReadToEnd() + $p.StandardError.ReadToEnd(); $p.WaitForExit()
    [pscustomobject]@{ Code = $p.ExitCode; Text = ($o -replace "\r?\n", " | ").Trim() }
}
function Expect($name, [int]$want, $r) {
    $ok = ($r.Code -eq $want)
    if (-not $ok) { $script:fails++ }
    $t = $r.Text; if ($t.Length -gt 230) { $t = $t.Substring(0, 230) + "..." }
    Write-Host ("{0} [{1}] want exit {2}, got {3} :: {4}" -f $(if ($ok) { "OK  " } else { "FAIL" }), $name, $want, $r.Code, $t)
}
function NewCopy($name) { $p = Join-Path $tmp $name; Copy-Item $base $p -Force; $p }
function Put($name, $text) { $p = Join-Path $tmp $name; [IO.File]::WriteAllText($p, $text, $utf8); $p }
function Frame($col, $id, $res, $type, $sev, $desc, $risk) {
    "| Field | Value |`n| --- | --- |`n| Requirement ID | $id |`n| $col | $res |`n| Impact Type | $type |`n| Impact Description | $desc |`n| Severity | $sev |`n| Risk | $risk |`n"
}
$goodDesc = "The SW shall use the Screen to keep the display on during the LIVE session."
$goodRisk = "None identified. The requirement describes a single state held for the whole session, not repeated allocation."

# N0 baseline
Expect "N0 baseline check passes" 0 (RunTool @("--mode","check","--file",$base,"--against",$orig))

# N1 Severity lowered on a Constraint whose scenario is Critical -> check must fail
$f = NewCopy "n1.md"
Expect "N1a patch Severity=Medium (accepted as edit)" 0 (RunTool @("--mode","patch-field","--section","5.1","--resource","CPU (SoC compute)","--impact-type","Constraint","--field","Severity","--file",$f,"--content-file",(Put "n1v.txt" "Medium")))
Expect "N1b check rejects Medium (Critical scenario)" 1 (RunTool @("--mode","check","--file",$f,"--against",$orig))

# N2 UC-level Requirement ID instead of scenario IDs
$f = NewCopy "n2.md"
Expect "N2 UC-level Requirement ID refused" 1 (RunTool @("--mode","append-table","--section","5.1","--resource","Screen","--impact-type","Usage","--file",$f,"--content-file",(Put "n2c.md" (Frame "HW Element" "LD_GuardianAlert_UC_001" "Screen" "Usage" "Low" $goodDesc $goodRisk))))

# N3 duplicate (Resource, Impact Type) table
$f = NewCopy "n3.md"
Expect "N3 duplicate RAM (Usage) table refused" 1 (RunTool @("--mode","append-table","--section","5.4","--resource","RAM","--impact-type","Usage","--file",$f,"--content-file",(Put "n3c.md" (Frame "Resource Type" "LD_GuardianAlert_UC_001_SC_MAIN_001" "RAM" "Usage" "Low" "The SW shall use RAM to hold data." $goodRisk))))

# N4 wrong resource column name for the section (HW Element used in 5.4)
$f = NewCopy "n4.md"
Expect "N4 wrong column name for 5.4 refused" 1 (RunTool @("--mode","append-table","--section","5.4","--resource","Encrypted key-value storage","--impact-type","Usage","--file",$f,"--content-file",(Put "n4c.md" (Frame "HW Element" "LD_GuardianAlert_UC_001_SC_MAIN_001" "Encrypted key-value storage" "Usage" "Low" "The SW shall use the Encrypted key-value storage to read a setting." $goodRisk))))

# N5 Impact Type outside {Usage, Constraint}
$f = NewCopy "n5.md"
Expect "N5 Impact Type 'Change Behavior' refused (argparse)" 2 (RunTool @("--mode","append-table","--section","5.1","--resource","Screen","--impact-type","Change Behavior","--file",$f,"--content-file",(Put "n5c.md" (Frame "HW Element" "LD_GuardianAlert_UC_001_SC_MAIN_001" "Screen" "Usage" "Low" $goodDesc $goodRisk))))

# N6/N7 Severity inconsistent with Impact Type
$f = NewCopy "n6.md"
Expect "N6 Usage with Severity Medium refused" 1 (RunTool @("--mode","append-table","--section","5.1","--resource","Screen","--impact-type","Usage","--file",$f,"--content-file",(Put "n6c.md" (Frame "HW Element" "LD_GuardianAlert_UC_001_SC_MAIN_001" "Screen" "Usage" "Medium" $goodDesc $goodRisk))))
Expect "N7 Constraint with Severity Low refused" 1 (RunTool @("--mode","append-table","--section","5.1","--resource","Screen","--impact-type","Constraint","--file",$f,"--content-file",(Put "n7c.md" (Frame "HW Element" "LD_GuardianAlert_UC_001_SC_MAIN_001" "Screen" "Constraint" "Low" $goodDesc $goodRisk))))

# N8 Impact Description not in "The SW shall use ..." form; Risk in wrong form
Expect "N8a Description without 'The SW shall use' refused" 1 (RunTool @("--mode","append-table","--section","5.1","--resource","Screen","--impact-type","Usage","--file",$f,"--content-file",(Put "n8c.md" (Frame "HW Element" "LD_GuardianAlert_UC_001_SC_MAIN_001" "Screen" "Usage" "Low" "The screen is kept on." $goodRisk))))
Expect "N8b short 'None identified.' Risk refused" 1 (RunTool @("--mode","append-table","--section","5.1","--resource","Screen","--impact-type","Usage","--file",$f,"--content-file",(Put "n8d.md" (Frame "HW Element" "LD_GuardianAlert_UC_001_SC_MAIN_001" "Screen" "Usage" "Low" $goodDesc "None identified."))))

# N9 set-no-impact on a subsection that already has tables; reset-section without --yes
$f = NewCopy "n9.md"
Expect "N9a set-no-impact on 5.1 (has tables) refused" 1 (RunTool @("--mode","set-no-impact","--section","5.1","--file",$f,"--content-file",(Put "n9c.md" "No impact identified. This text is long enough to pass the length rule but 5.1 already holds tables.")))
Expect "N9b reset-section without --yes refused" 1 (RunTool @("--mode","reset-section","--section","all","--file",$f))

# N10 text outside Section 5 changed -> --against must fail
$f = NewCopy "n10.md"
$t = [IO.File]::ReadAllText($f, $utf8)
$i = $t.IndexOf("shall detect a prohibited phrase"); $t = $t.Remove($i, 5).Insert($i, "SHALL")
[IO.File]::WriteAllText($f, $t, $utf8)
Expect "N10 edit outside Section 5 detected by --against" 1 (RunTool @("--mode","check","--file",$f,"--against",$orig))

# N11 coverage: scenario left uncovered / exempt handling
$f = NewCopy "n11.md"
RunTool @("--mode","patch-field","--section","5.4","--resource","Internal storage (app-private files)","--impact-type","Usage","--field","Requirement ID","--file",$f,"--content-file",(Put "n11v.txt" "LD_GuardianAlert_UC_001_SC_MAIN_001")) | Out-Null
Expect "N11a scenario left uncovered -> FAIL" 1 (RunTool @("--mode","check","--file",$f,"--against",$orig))
Expect "N11b same, declared --exempt -> PASS" 0 (RunTool @("--mode","check","--file",$f,"--against",$orig,"--exempt","LD_GuardianAlert_UC_001_SC_EXCEPTION_001"))
Expect "N11c exempting a scenario that IS cited -> FAIL" 1 (RunTool @("--mode","check","--file",$f,"--against",$orig,"--exempt","LD_GuardianAlert_UC_001_SC_EXCEPTION_001,LD_GuardianAlert_UC_001_SC_MAIN_001"))

# N12 placeholder left in a subsection -> check fails
$f = NewCopy "n12.md"
RunTool @("--mode","reset-section","--section","5.3","--file",$f,"--yes") | Out-Null
Expect "N12 placeholder left in 5.3 -> FAIL" 1 (RunTool @("--mode","check","--file",$f,"--against",$orig))

# N13 CRLF + BOM file keeps its line endings and BOM after an edit (check is run against a CRLF+BOM version of the input)
$f = Join-Path $tmp "n13.md"; $o2 = Join-Path $tmp "n13_orig.md"
$bom = New-Object System.Text.UTF8Encoding($true)
$tb = [IO.File]::ReadAllText($base, $utf8) -replace "`r`n", "`n" -replace "`n", "`r`n"
$to = [IO.File]::ReadAllText($orig, $utf8) -replace "`r`n", "`n" -replace "`n", "`r`n"
[IO.File]::WriteAllText($f, $tb, $bom); [IO.File]::WriteAllText($o2, $to, $bom)
$newRisk = "None identified. The requirement describes one session-scoped data set loaded at session start, and nothing in the scenarios grows it while the session runs."
Expect "N13a patch-field on CRLF+BOM file" 0 (RunTool @("--mode","patch-field","--section","5.4","--resource","RAM","--impact-type","Usage","--field","Risk","--file",$f,"--content-file",(Put "n13v.txt" $newRisk)))
$bytes = [IO.File]::ReadAllBytes($f)
$hasBom = ($bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
$txt = [IO.File]::ReadAllText($f, $utf8)
$bareLf = ([regex]::Matches($txt, "(?<!\r)\n")).Count
$ok = ($hasBom -and $bareLf -eq 0)
if (-not $ok) { $script:fails++ }
Write-Host ("{0} [N13b BOM kept={1}, bare LF count={2}]" -f $(if ($ok) { "OK  " } else { "FAIL" }), $hasBom, $bareLf)
Expect "N13c check on CRLF+BOM file passes" 0 (RunTool @("--mode","check","--file",$f,"--against",$o2))

# N14 positive path: tables in 5.2 and 5.3 (Resource Type column) are accepted, merged scenario list ok, umbrella check_srs.py stays at 0 errors
$f = NewCopy "n14.md"
$fgsDesc = "The SW shall use the Foreground Service (microphone) to keep the microphone capture running for the whole LIVE session while the screen is off."
$fgsRisk = "Holding the microphone service for the whole session may be ended by vendor battery management or by the Doze restrictions on background work - because a long-running service with the screen off is the pattern that battery optimizers target."
$netDesc = "The SW shall use the HTTPS network (Wi-Fi or cellular) to send a request to a Supabase Edge Function and receive the response."
$netRisk = "None identified. The scenario describes a single request for one user action, not repeated or continuous traffic."
RunTool @("--mode","reset-section","--section","5.2","--file",$f,"--yes") | Out-Null
RunTool @("--mode","reset-section","--section","5.3","--file",$f,"--yes") | Out-Null
Expect "N14a append-table 5.2 (Constraint, High, Resource Type)" 0 (RunTool @("--mode","append-table","--section","5.2","--resource","Foreground Service (microphone)","--impact-type","Constraint","--file",$f,"--content-file",(Put "n14a.md" (Frame "Resource Type" "LD_GuardianAlert_UC_001_SC_MAIN_001" "Foreground Service (microphone)" "Constraint" "High" $fgsDesc $fgsRisk))))
Expect "N14b append-table 5.3 (Usage, Low, Resource Type)" 0 (RunTool @("--mode","append-table","--section","5.3","--resource","HTTPS network (Wi-Fi or cellular)","--impact-type","Usage","--file",$f,"--content-file",(Put "n14b.md" (Frame "Resource Type" "LD_MandatoryPhrase_UC_001_SC_MAIN_001" "HTTPS network (Wi-Fi or cellular)" "Usage" "Low" $netDesc $netRisk))))
Expect "N14c check passes with tables in 5.2 and 5.3" 0 (RunTool @("--mode","check","--file",$f,"--against",$orig))
$umb = (Resolve-Path "..\SWE1_Requirements_Analysis\tools\check_srs.py").Path
Expect "N14d umbrella check_srs.py: 0 errors on that copy" 0 (RunTool @($f) $umb)

Remove-Item $tmp -Recurse -Force
if ($script:fails -eq 0) { Write-Host "ALL NEGATIVE TESTS BEHAVED AS DESIGNED" } else { Write-Host "$($script:fails) TEST(S) DID NOT BEHAVE AS DESIGNED"; exit 1 }
