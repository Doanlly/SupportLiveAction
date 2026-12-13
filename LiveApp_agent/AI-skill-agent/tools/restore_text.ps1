<#
restore_text.ps1 - khoi phuc goi LIVEAPP-PACK tu cac tin nhan van ban da luu (Windows PowerShell 5.1+).

Ben nhan luu NGUYEN VAN cac tin (Teams/Outlook) vao mot hoac nhieu file .txt (thu tu khong quan trong;
dong ten nguoi gui/gio cua Teams xen giua cung khong sao), roi chay script nay.
Chi DOC file dau vao va GHI file vao thu muc dich. Khong dung mang, khong gui gi cho ai.
Kiem tra: du phan, sha256 tung phan, sha256 ca goi, sha256 tung tep, ten tep an toan.

Dung:
  powershell -NoProfile -ExecutionPolicy Bypass -File .\restore_text.ps1 pack.txt [-Dest DIR] [-ListOnly] [-Force] [-KeepArchive]
    -In          file .txt hoac thu muc chua cac tin da luu; nhieu file: cach nhau dau cach, hoac de vao mot thu muc roi truyen thu muc
    -Dest        thu muc dich (mac dinh: thu muc hien tai)
    -ListOnly    chi liet ke, khong ghi tep
    -Force       ghi de tep da co nhung khac noi dung (mac dinh: bo qua va bao)
    -KeepArchive giu lai file <ma_goi>.lpk.gz trong thu muc dich
Ma thoat: 0 = tat ca dat; 1 = co loi.
#>
param(
    [Parameter(Mandatory = $true, Position = 0)][string[]]$In,
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$More,
    [string]$Dest = (Get-Location).Path,
    [switch]$ListOnly,
    [switch]$Force,
    [switch]$KeepArchive
)
$ErrorActionPreference = 'Stop'
if ($More) { $In = @($In) + @($More) }
Add-Type -AssemblyName System.IO.Compression
$sha = [System.Security.Cryptography.SHA256]::Create()
$utf8 = New-Object System.Text.UTF8Encoding($false)
$problems = New-Object System.Collections.ArrayList

function Get-Hex([byte[]]$b) {
    return ([System.BitConverter]::ToString($sha.ComputeHash($b))).Replace('-', '').ToLower()
}
function Add-Problem([string]$m) { [void]$problems.Add($m) }
function Test-SafeName([string]$n) {
    if ([string]::IsNullOrEmpty($n) -or $n.StartsWith('/') -or $n.Contains('\') -or ($n -match '^[A-Za-z]:')) { return $false }
    foreach ($seg in $n.Split('/')) { if ($seg -eq '..') { return $false } }
    return $true
}

# ---- thu thap file dau vao
$files = @()
foreach ($p in $In) {
    if (Test-Path -LiteralPath $p -PathType Container) {
        $files += @(Get-ChildItem -LiteralPath $p -Recurse -File -Filter *.txt | Sort-Object FullName | ForEach-Object { $_.FullName })
    } elseif (Test-Path -LiteralPath $p -PathType Leaf) {
        $files += (Resolve-Path -LiteralPath $p).Path
    } else {
        throw "Khong thay: $p"
    }
}
if ($files.Count -eq 0) { Write-Host 'Khong co file .txt nao de doc.'; exit 1 }
Write-Host ("Doc {0} file ..." -f $files.Count)

# ---- doc cac phan
$rxHdr = [regex]'^\[LIVEAPP-PACK (\S+) (\d+)/(\d+)\]$'
$rxEnd = [regex]'^\[END (\S+) (\d+)/(\d+)\]$'
$rxMeta = [regex]'^(sz|h|sha)='
$rxNon = [regex]'[^A-Za-z0-9+/=]'
$rxInv = [regex]'[​‌‍⁠﻿]'
$packs = @{}

function New-Cur($m) {
    return @{ id = $m.Groups[1].Value; n = [int]$m.Groups[2].Value; total = [int]$m.Groups[3].Value;
              sz = $null; h = $null; sha = $null; buf = (New-Object System.Collections.ArrayList); dirty = 0 }
}
function Complete-Part($cur) {
    $payload = ($cur.buf -join '')
    $h8 = (Get-Hex ([System.Text.Encoding]::ASCII.GetBytes($payload))).Substring(0, 8)
    $id = $cur.id; $n = $cur.n; $total = $cur.total
    if ($cur.h -and $cur.h.ToLower() -ne $h8) {
        Add-Problem ("{0}: phan {1}/{2} SAI hash (nhan {3}, can {4}) - noi dung bi sua khi gui/dan; gui lai phan nay" -f $id, $n, $total, $h8, $cur.h)
        return
    }
    if ($cur.dirty -gt 0) { Write-Host ("  [canh bao] {0} phan {1}: bo {2} ky tu la - hash van khop" -f $id, $n, $cur.dirty) }
    if (-not $packs.ContainsKey($id)) { $packs[$id] = @{ total = $total; sz = $null; sha = $null; parts = @{} } }
    $pk = $packs[$id]
    if ($pk.total -ne $total) {
        Add-Problem ("{0}: phan {1} bao tong {2} nhung phan khac bao {3} (tron hai ban gui?)" -f $id, $n, $total, $pk.total)
        return
    }
    foreach ($key in @('sz', 'sha')) {
        if ($null -ne $cur[$key]) {
            if ($null -eq $pk[$key]) { $pk[$key] = $cur[$key] }
            elseif ($pk[$key] -ne $cur[$key]) {
                Add-Problem ("{0}: phan {1} co {2} khac cac phan khac (tron hai phien ban cua goi?)" -f $id, $n, $key)
                return
            }
        }
    }
    if ($pk.parts.ContainsKey($n)) {
        if ($pk.parts[$n] -ne $payload) { Add-Problem ("{0}: phan {1} xuat hien 2 lan nhung noi dung khac nhau" -f $id, $n) }
        return
    }
    $pk.parts[$n] = $payload
}

foreach ($f in $files) {
    $text = [System.IO.File]::ReadAllText($f)
    $state = 'out'
    $cur = $null
    foreach ($raw in ($text -split '\r?\n')) {
        $line = $rxInv.Replace($raw, '').Trim()
        if ($state -eq 'out') {
            $m = $rxHdr.Match($line)
            if ($m.Success) { $cur = New-Cur $m; $state = 'meta' }
            continue
        }
        $m = $rxHdr.Match($line)
        if ($m.Success) {
            Add-Problem ("{0}: phan {1}/{2} khong co dong [END] (tin bi cat?)" -f $cur.id, $cur.n, $cur.total)
            $cur = New-Cur $m
            $state = 'meta'
            continue
        }
        if ($state -eq 'meta') {
            if ($rxMeta.IsMatch($line)) {
                foreach ($mm in [regex]::Matches($line, '\b(sz|h|sha)=(\S+)')) {
                    $k = $mm.Groups[1].Value; $v = $mm.Groups[2].Value
                    if ($k -eq 'sz') { if ($v -match '^\d+$') { $cur.sz = [long]$v } }
                    elseif ($k -eq 'h') { $cur.h = $v }
                    else { $cur.sha = $v.ToLower() }
                }
                continue
            }
            if ($line -eq '') { continue }
            $state = 'data'
        }
        if ($state -eq 'data') {
            $e = $rxEnd.Match($line)
            if ($e.Success) {
                if ($e.Groups[1].Value -ne $cur.id -or [int]$e.Groups[2].Value -ne $cur.n -or [int]$e.Groups[3].Value -ne $cur.total) {
                    Add-Problem ("{0}: dong [END] khong khop dong dau (phan {1})" -f $cur.id, $cur.n)
                } else {
                    Complete-Part $cur
                }
                $cur = $null
                $state = 'out'
                continue
            }
            $nows = $line.Replace(' ', '').Replace("`t", '')
            $clean = $rxNon.Replace($nows, '')
            if ($clean.Length -ne $nows.Length) { $cur.dirty += ($nows.Length - $clean.Length) }
            [void]$cur.buf.Add($clean)
        }
    }
    if ($null -ne $cur -and $state -ne 'out') {
        Add-Problem ("{0}: phan {1}/{2} khong co dong [END] (tin bi cat?) trong {3}" -f $cur.id, $cur.n, $cur.total, (Split-Path $f -Leaf))
    }
}
if ($packs.Count -eq 0) {
    Write-Host 'Khong tim thay khoi [LIVEAPP-PACK ...] nao. Kiem tra ban da luu NGUYEN VAN cac tin chua.'
    exit 1
}

# ---- ghep, kiem tra, giai nen (dinh dang LPK2: gzip cua [manifest + du lieu cac tep noi tiep nhau])
$destFull = [System.IO.Path]::GetFullPath($Dest).TrimEnd('\')
$failed = 0
foreach ($pkId in ($packs.Keys | Sort-Object)) {
    $pk = $packs[$pkId]
    Write-Host ("`n== {0}: {1}/{2} phan" -f $pkId, $pk.parts.Count, $pk.total)
    $missing = @()
    for ($i = 1; $i -le $pk.total; $i++) { if (-not $pk.parts.ContainsKey($i)) { $missing += $i } }
    if ($missing.Count -gt 0) {
        Add-Problem ("{0}: THIEU phan {1} / {2} - nhan/gui lai cac phan nay roi chay lai" -f $pkId, ($missing -join ', '), $pk.total)
        $failed++
        continue
    }
    $sb = New-Object System.Text.StringBuilder
    for ($i = 1; $i -le $pk.total; $i++) { [void]$sb.Append($pk.parts[$i]) }
    try { $data = [System.Convert]::FromBase64String($sb.ToString()) }
    catch { Add-Problem ("{0}: giai ma base64 loi: {1}" -f $pkId, $_.Exception.Message); $failed++; continue }
    if ($null -ne $pk.sz -and $data.Length -ne $pk.sz) {
        Add-Problem ("{0}: kich thuoc {1} != {2}" -f $pkId, $data.Length, $pk.sz); $failed++; continue
    }
    if ($pk.sha -and (Get-Hex $data) -ne $pk.sha) {
        Add-Problem ("{0}: sha256 ca goi KHONG khop" -f $pkId); $failed++; continue
    }
    try {
        $ms = New-Object System.IO.MemoryStream(, $data)
        $gz = New-Object System.IO.Compression.GZipStream($ms, [System.IO.Compression.CompressionMode]::Decompress)
        $om = New-Object System.IO.MemoryStream
        $gz.CopyTo($om)
        $gz.Dispose()
        $whole = $om.ToArray()
    } catch { Add-Problem ("{0}: khong giai nen duoc: {1}" -f $pkId, $_.Exception.Message); $failed++; continue }
    $head = $utf8.GetString($whole, 0, [Math]::Min(40, $whole.Length))
    $hm = [regex]::Match($head, '^LPK2 manifest_bytes=(\d{10})\n')
    if (-not $hm.Success) { Add-Problem ("{0}: sai dinh dang (thieu dong LPK2)" -f $pkId); $failed++; continue }
    $mlen = [int]$hm.Groups[1].Value
    if ($mlen -gt $whole.Length) { Add-Problem ("{0}: manifest vuot qua kich thuoc du lieu" -f $pkId); $failed++; continue }
    $mlines = $utf8.GetString($whole, 0, $mlen).Split("`n")
    $cm = [regex]::Match($(if ($mlines.Count -gt 4) { $mlines[3] } else { '' }), '^files: (\d+)$')
    if (-not $cm.Success) { Add-Problem ("{0}: manifest thieu dong 'files:'" -f $pkId); $failed++; continue }
    $count = [int]$cm.Groups[1].Value
    $entries = New-Object System.Collections.ArrayList
    $off = $mlen
    $okArc = $true
    for ($k = 0; $k -lt $count; $k++) {
        $parts3 = $mlines[4 + $k].Split([char[]]@(' '), 3)
        if ($parts3.Count -ne 3 -or $parts3[0] -notmatch '^[0-9a-f]{64}$' -or $parts3[1] -notmatch '^\d+$') {
            Add-Problem ("{0}: dong manifest loi: {1}" -f $pkId, $mlines[4 + $k]); $okArc = $false; break
        }
        $size = [int]$parts3[1]
        if ($off + $size -gt $whole.Length) { Add-Problem ("{0}: du lieu bi cut" -f $pkId); $okArc = $false; break }
        $body = New-Object byte[] $size
        [System.Array]::Copy($whole, $off, $body, 0, $size)
        [void]$entries.Add(@{ name = $parts3[2]; sha = $parts3[0]; body = $body })
        $off += $size
    }
    if ($okArc -and $off -ne $whole.Length) { Add-Problem ("{0}: du lieu thua sau tep cuoi" -f $pkId); $okArc = $false }
    if (-not $okArc) { $failed++; continue }
    Write-Host ("  Goi hop le (sha256 ca goi khop). {0} tep." -f $entries.Count)
    $wrote = 0; $same = 0; $skipped = 0; $bad = 0
    foreach ($ent in $entries) {
        $name = $ent.name; $body = $ent.body
        if (-not (Test-SafeName $name)) { Add-Problem ("{0}: ten tep khong an toan, bo qua: {1}" -f $pkId, $name); $bad++; continue }
        if ((Get-Hex $body) -ne $ent.sha) { Add-Problem ("{0}: tep {1} KHONG khop manifest" -f $pkId, $name); $bad++; continue }
        if ($ListOnly) { Write-Host ("  {0,9}  {1}" -f $body.Length, $name); continue }
        $target = [System.IO.Path]::GetFullPath((Join-Path $destFull ($name.Replace('/', '\'))))
        if (-not $target.StartsWith($destFull + '\')) {
            Add-Problem ("{0}: duong dan thoat khoi thu muc dich: {1}" -f $pkId, $name); $bad++; continue
        }
        if (Test-Path -LiteralPath $target -PathType Leaf) {
            if ((Get-Hex ([System.IO.File]::ReadAllBytes($target))) -eq $ent.sha) { $same++; continue }
            if (-not $Force) {
                Write-Host ("  [bo qua] da co, khac noi dung (dung -Force de ghi de): {0}" -f $name)
                $skipped++; continue
            }
        }
        $dir = Split-Path -Parent $target
        if (-not (Test-Path -LiteralPath $dir)) { [void](New-Item -ItemType Directory -Force -Path $dir) }
        [System.IO.File]::WriteAllBytes($target, $body)
        $wrote++
    }
    if ($bad -gt 0) { $failed++ }
    if (-not $ListOnly) {
        Write-Host ("  Ghi moi/ghi de: {0}; da giong het: {1}; bo qua (khac): {2}; loi: {3}" -f $wrote, $same, $skipped, $bad)
        if ($KeepArchive) {
            if (-not (Test-Path -LiteralPath $destFull)) { [void](New-Item -ItemType Directory -Force -Path $destFull) }
            [System.IO.File]::WriteAllBytes((Join-Path $destFull ($pkId + '.lpk.gz')), $data)
        }
    }
}
if ($problems.Count -gt 0) {
    Write-Host "`nVAN DE:"
    foreach ($p in $problems) { Write-Host ("  - " + $p) }
}
if ($problems.Count -eq 0 -and $failed -eq 0) { Write-Host "`nKET QUA: TAT CA DAT"; exit 0 }
Write-Host ("`nKET QUA: CO LOI ({0} van de)" -f $problems.Count)
exit 1
