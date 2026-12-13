#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""restore_text.py - khoi phuc goi LIVEAPP-PACK tu cac tin nhan van ban da luu.

Ben nhan luu NGUYEN VAN cac tin (Teams/Outlook) vao mot hoac nhieu file .txt (thu tu khong quan trong,
dong ten nguoi gui/gio cua Teams xen giua cung khong sao), roi chay script nay.

Script chi DOC file dau vao va GHI file vao thu muc dich. Khong dung mang, khong gui gi cho ai.
Kiem tra: du phan, sha256 tung phan, sha256 ca goi, sha256 tung tep, ten tep an toan.

Dung:
  py -3 restore_text.py pack.txt [file_khac.txt | thu_muc ...] [--dest DIR] [--list] [--force] [--keep-archive]
    --dest DIR      thu muc dich (mac dinh: thu muc hien tai)
    --list          chi liet ke noi dung goi, khong ghi tep
    --force         ghi de tep da co nhung khac noi dung (mac dinh: bo qua va bao)
    --keep-archive  giu lai file <ma_goi>.lpk.gz trong thu muc dich
Ma thoat: 0 = tat ca dat; 1 = co loi (thieu phan, sai hash, ...).
"""
import argparse
import base64
import gzip
import hashlib
import re
import sys
from pathlib import Path

HDR = re.compile(r"^\[LIVEAPP-PACK (\S+) (\d+)/(\d+)\]$")
END = re.compile(r"^\[END (\S+) (\d+)/(\d+)\]$")
META = re.compile(r"^(sz|h|sha)=")
NONB64 = re.compile(r"[^A-Za-z0-9+/=]")
INVISIBLE = re.compile("[​‌‍⁠﻿]")


def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def collect_files(inputs):
    files = []
    for s in inputs:
        p = Path(s)
        if p.is_dir():
            files.extend(sorted(x for x in p.rglob("*.txt") if x.is_file()))
        elif p.is_file():
            files.append(p)
        else:
            raise FileNotFoundError(f"Khong thay: {s}")
    return files


def parse_parts(files, out=print):
    """Doc cac file, tra ve (packs, problems). Chi lay noi dung giua [LIVEAPP-PACK ...] va [END ...]."""
    packs = {}
    problems = []

    def new_cur(m, fname):
        return {"id": m.group(1), "n": int(m.group(2)), "total": int(m.group(3)),
                "sz": None, "h": None, "sha": None, "buf": [], "dirty": 0, "file": fname}

    def finish(cur):
        pid, n, total = cur["id"], cur["n"], cur["total"]
        payload = "".join(cur["buf"])
        h8 = hashlib.sha256(payload.encode("ascii")).hexdigest()[:8]
        if cur["h"] and cur["h"].lower() != h8:
            problems.append(f"{pid}: phan {n}/{total} SAI hash (nhan {h8}, can {cur['h']}) - noi dung bi sua khi gui/dan; gui lai phan nay")
            return
        if cur["dirty"]:
            out(f"  [canh bao] {pid} phan {n}: bo {cur['dirty']} ky tu la (khoang trang/ky tu an) - hash van khop")
        pk = packs.setdefault(pid, {"total": total, "sz": None, "sha": None, "parts": {}})
        if pk["total"] != total:
            problems.append(f"{pid}: phan {n} bao tong {total} nhung phan khac bao {pk['total']} (tron hai ban gui?)")
            return
        for key in ("sz", "sha"):
            if cur[key] is not None:
                if pk[key] is None:
                    pk[key] = cur[key]
                elif pk[key] != cur[key]:
                    problems.append(f"{pid}: phan {n} co {key} khac cac phan khac (tron hai phien ban cua goi?)")
                    return
        if n in pk["parts"]:
            if pk["parts"][n] != payload:
                problems.append(f"{pid}: phan {n} xuat hien 2 lan nhung noi dung khac nhau")
            return
        pk["parts"][n] = payload

    for f in files:
        text = f.read_text(encoding="utf-8-sig", errors="replace")
        state = "out"
        cur = None
        for raw in text.splitlines():
            line = INVISIBLE.sub("", raw).strip()
            if state == "out":
                m = HDR.match(line)
                if m:
                    cur = new_cur(m, f.name)
                    state = "meta"
                continue
            m = HDR.match(line)
            if m:  # gap dau moi khi chua thay [END]: phan truoc bi cat
                problems.append(f"{cur['id']}: phan {cur['n']}/{cur['total']} khong co dong [END] (tin bi cat?) trong {f.name}")
                cur = new_cur(m, f.name)
                state = "meta"
                continue
            if state == "meta":
                if META.match(line):
                    for k, v in re.findall(r"\b(sz|h|sha)=(\S+)", line):
                        if k == "sz":
                            cur["sz"] = int(v) if v.isdigit() else None
                        elif k == "h":
                            cur["h"] = v
                        else:
                            cur["sha"] = v.lower()
                    continue
                if line == "":
                    continue
                state = "data"
            if state == "data":
                e = END.match(line)
                if e:
                    if (e.group(1), int(e.group(2)), int(e.group(3))) != (cur["id"], cur["n"], cur["total"]):
                        problems.append(f"{cur['id']}: dong [END] khong khop dong dau (phan {cur['n']})")
                    else:
                        finish(cur)
                    cur = None
                    state = "out"
                    continue
                nows = line.replace(" ", "").replace("\t", "")
                clean = NONB64.sub("", nows)
                if len(clean) != len(nows):
                    cur["dirty"] += len(nows) - len(clean)
                cur["buf"].append(clean)
        if cur is not None and state != "out":
            problems.append(f"{cur['id']}: phan {cur['n']}/{cur['total']} khong co dong [END] (tin bi cat?) trong {f.name}")
    return packs, problems


def assemble(pid, pk, problems):
    """Ghep cac phan thanh bytes cua file nen (gzip); None neu loi."""
    total = pk["total"]
    missing = [i for i in range(1, total + 1) if i not in pk["parts"]]
    if missing:
        problems.append(f"{pid}: THIEU phan {', '.join(str(i) for i in missing)} / {total} - nhan/gui lai cac phan nay roi chay lai")
        return None
    b64 = "".join(pk["parts"][i] for i in range(1, total + 1))
    try:
        data = base64.b64decode(b64, validate=True)
    except Exception as e:  # noqa: BLE001
        problems.append(f"{pid}: giai ma base64 loi: {e}")
        return None
    if pk["sz"] is not None and len(data) != pk["sz"]:
        problems.append(f"{pid}: kich thuoc {len(data)} != {pk['sz']}")
        return None
    if pk["sha"] and sha256_hex(data) != pk["sha"]:
        problems.append(f"{pid}: sha256 ca goi KHONG khop")
        return None
    return data


def safe_name(name: str) -> bool:
    if not name or name.startswith("/") or "\\" in name or re.match(r"^[A-Za-z]:", name):
        return False
    return ".." not in name.split("/")


def read_archive(data):
    """data = gzip(LPK2). Tra ve (entries, loi). entries = [(ten, sha256, bytes)]."""
    try:
        whole = gzip.decompress(data)
    except Exception as e:  # noqa: BLE001
        return None, f"khong giai nen duoc: {e}"
    m = re.match(rb"LPK2 manifest_bytes=(\d{10})\n", whole)
    if not m:
        return None, "sai dinh dang (thieu dong LPK2)"
    n = int(m.group(1))
    if n > len(whole):
        return None, "manifest vuot qua kich thuoc du lieu"
    lines = whole[:n].decode("utf-8").split("\n")
    mc = re.fullmatch(r"files: (\d+)", lines[3]) if len(lines) > 4 else None
    if not mc:
        return None, "manifest thieu dong 'files:'"
    count = int(mc.group(1))
    entries = []
    off = n
    for ln in lines[4:4 + count]:
        parts = ln.split(" ", 2)
        if len(parts) != 3 or not re.fullmatch(r"[0-9a-f]{64}", parts[0]) or not parts[1].isdigit():
            return None, f"dong manifest loi: {ln[:60]}"
        size = int(parts[1])
        body = whole[off:off + size]
        if len(body) != size:
            return None, "du lieu bi cut"
        entries.append((parts[2], parts[0], body))
        off += size
    if len(entries) != count or off != len(whole):
        return None, "so tep/du lieu khong khop manifest"
    return entries, None


def restore(inputs, dest=".", list_only=False, force=False, keep_archive=False, out=print):
    """Tra ve 0 neu tat ca dat, 1 neu co loi. Dung duoc nhu ham thu vien."""
    files = collect_files(inputs)
    if not files:
        out("Khong co file .txt nao de doc.")
        return 1
    out(f"Doc {len(files)} file ...")
    packs, problems = parse_parts(files, out)
    if not packs:
        out("Khong tim thay khoi [LIVEAPP-PACK ...] nao. Kiem tra ban da luu NGUYEN VAN cac tin chua.")
        return 1
    dest_path = Path(dest).resolve()
    failed = 0
    for pid in sorted(packs):
        pk = packs[pid]
        out(f"\n== {pid}: {len(pk['parts'])}/{pk['total']} phan")
        data = assemble(pid, pk, problems)
        if data is None:
            failed += 1
            continue
        entries, err = read_archive(data)
        if err:
            problems.append(f"{pid}: {err}")
            failed += 1
            continue
        wrote = same = skipped = bad = 0
        out(f"  Goi hop le (sha256 ca goi khop). {len(entries)} tep.")
        for name, want, body in entries:
            if not safe_name(name):
                problems.append(f"{pid}: ten tep khong an toan, bo qua: {name}")
                bad += 1
                continue
            if sha256_hex(body) != want:
                problems.append(f"{pid}: tep {name} KHONG khop manifest")
                bad += 1
                continue
            if list_only:
                out(f"  {len(body):9d}  {name}")
                continue
            target = (dest_path / Path(*name.split("/"))).resolve()
            if dest_path not in target.parents:
                problems.append(f"{pid}: duong dan thoat khoi thu muc dich: {name}")
                bad += 1
                continue
            if target.exists():
                if sha256_hex(target.read_bytes()) == want:
                    same += 1
                    continue
                if not force:
                    out(f"  [bo qua] da co, khac noi dung (dung --force de ghi de): {name}")
                    skipped += 1
                    continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
            wrote += 1
        if bad:
            failed += 1
        if not list_only:
            out(f"  Ghi moi/ghi de: {wrote}; da giong het: {same}; bo qua (khac): {skipped}; loi: {bad}")
            if keep_archive:
                dest_path.mkdir(parents=True, exist_ok=True)
                (dest_path / f"{pid}.lpk.gz").write_bytes(data)
    if problems:
        out("\nVAN DE:")
        for p in problems:
            out("  - " + p)
    out("\nKET QUA: " + ("TAT CA DAT" if not problems and not failed else f"CO LOI ({len(problems)} van de)"))
    return 0 if not problems and not failed else 1


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            pass
    ap = argparse.ArgumentParser(description="Khoi phuc goi LIVEAPP-PACK tu van ban")
    ap.add_argument("inputs", nargs="+", help="file .txt hoac thu muc chua cac tin da luu")
    ap.add_argument("--dest", default=".", help="thu muc dich (mac dinh: hien tai)")
    ap.add_argument("--list", action="store_true", help="chi liet ke, khong ghi")
    ap.add_argument("--force", action="store_true", help="ghi de tep khac noi dung")
    ap.add_argument("--keep-archive", action="store_true", help="giu file nen <ma>.lpk.gz")
    a = ap.parse_args(argv)
    return restore(a.inputs, a.dest, a.list, a.force, a.keep_archive)


if __name__ == "__main__":
    sys.exit(main())
