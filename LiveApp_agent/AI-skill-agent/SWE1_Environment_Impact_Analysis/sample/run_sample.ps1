# run_sample.ps1 - dung lai Section 5 cua mau LiveGuardian (chay tu thu muc agent SWE1_Environment_Impact_Analysis)
#   powershell -ExecutionPolicy Bypass -File sample\run_sample.ps1
# Khong mang, khong git, khong gui di dau. Chi doc sample\input\, chi ghi sample\output\.
$ErrorActionPreference = "Stop"
$tool = "tools\write_impact_table.py"
$umb  = "..\SWE1_Requirements_Analysis\tools"
$in   = "sample\input\LD_SWE1_LiveGuardian_SRS.md"
$out  = "sample\output\LD_SWE1_LiveGuardian_SRS.md"
$w    = "sample\work"

function Run {
    Write-Host ">> py -3 -I $($args -join ' ')"
    & py -3 -I @args
    if ($LASTEXITCODE -ne 0) { throw "FAILED (exit $LASTEXITCODE): $($args -join ' ')" }
}

New-Item -ItemType Directory -Force (Split-Path $out) | Out-Null
Copy-Item $in $out -Force                                   # STEP 5a: lam viec tren BAN SAO
Run $tool --mode scenarios --file $out                      # tom tat scenario (khong doc ca file)
Run $tool --mode reset-section --section all --file $out --yes   # Section 5 cua input da co ban nhap -> dat lai

Run $tool --mode append-table --section 5.1 --resource "Vibration Motor"  --impact-type Usage      --file $out --content-file "$w\5.1_vibration-motor_usage.md"
Run $tool --mode append-table --section 5.1 --resource "CPU (SoC compute)" --impact-type Constraint --file $out --content-file "$w\5.1_cpu-soc-compute_constraint.md"
Run $tool --mode set-no-impact --section 5.2 --file $out --content-file "$w\5.2_no-impact.md"
Run $tool --mode set-no-impact --section 5.3 --file $out --content-file "$w\5.3_no-impact.md"
Run $tool --mode append-table --section 5.4 --resource "RAM" --impact-type Usage                                    --file $out --content-file "$w\5.4_ram_usage.md"
Run $tool --mode append-table --section 5.4 --resource "Room / SQLite database" --impact-type Usage                 --file $out --content-file "$w\5.4_room-sqlite-database_usage.md"
Run $tool --mode append-table --section 5.4 --resource "Room / SQLite database" --impact-type Constraint            --file $out --content-file "$w\5.4_room-sqlite-database_constraint.md"
Run $tool --mode append-table --section 5.4 --resource "Internal storage (app-private files)" --impact-type Usage   --file $out --content-file "$w\5.4_internal-storage-app-private-files_usage.md"

Run "$umb\update_toc.py" $out                               # cap nhat muc luc (cong cu cua umbrella, chi ghi vao ban sao)
Run $tool --mode check --file $out --against $in            # cau truc 6 hang, Severity, phu scenario, chi Section 5 thay doi
Run "$umb\check_srs.py" $out                                # kiem tra tuong thich voi umbrella (ky vong 0 loi)
Write-Host "DONE"
