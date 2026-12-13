#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/update_dependency_field.py  (SWE.1 Dependency Analysis, LiveApp / LD)

Ghi field Dependency vao cac scenario table 3 cot "| Field | Subfield | Content |" cua MOT HOAC NHIEU file SRS
(vd "| ID | | LD_GuardianAlert_UC_001_SC_MAIN_001 |", "| Dependency | | None |"). Neo theo SC_ID day du
(khong theo so dong); cross-file: moi key cua mapping duoc tim trong tat ca --files.

Usage (Windows, stdlib only, khong mang):
  py -3 -I tools/update_dependency_field.py --files A.md B.md --mapping map.json --outdir output/
  py -3 -I tools/update_dependency_field.py --files A.md --mapping map.json --dry-run
  py -3 -I tools/update_dependency_field.py --files A.md --mapping map.json --outdir output/ --corpus C.md D.md

  --outdir   ghi BAN SAO cung ten vao thu muc nay; file nguon KHONG bi sua (khuyen nghi, mac dinh cua skill).
             Khong co --outdir: sua tai cho (bi chan neu duong dan co thu muc ten "input").
  --corpus   file chi doc, dung de kiem tra ID dich ton tai (file khong nam trong scope cap nhat).
  --dry-run  kiem tra mapping va in ket qua, khong ghi file.
  --partial  van ghi cac scenario hop le khi co scenario loi (mac dinh: co loi thi KHONG ghi gi).

map.json: { "<SC_ID>": "<gia tri Dependency>", ... }   gia tri hop le (grammar may doc duoc):
  None
  <SC_ID> (State|Data|Activation|Service) — <Given atom nguyen van, noi nhieu atom bang " AND ">
  <NFR_ID> (NFR-Timing|NFR-Reliability|NFR-Security|NFR-Usability|NFR-Resource|NFR-Maintainability) — <nguong + pham vi ap dung>
  "<Given atom>" (Data|Service): GAP <Q-spec|Q-beh|Q-des|Q-prod>-nn
  nhieu item noi bang "; " (dau gach dai U+2014 sau Type). KHONG cho phep T.B.D, "|", xuong dong, ID ben trong phan trich,
  tham chieu UC (phai la scenario), tu tham chieu, ID khong ton tai, cung ID 2 lan.

Sau khi ghi: kiem tra chi cac dong "| Dependency |" bi doi (so dong, so luong). Exit: 0 = OK, 1 = co loi, 2 = loi tham so/IO.
"""
import argparse
import json
import os
import re
import sys

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

EM = "—"
SC_ID = r"LD_[A-Za-z0-9]+_UC_\d{3}_SC_(?:MAIN|ALTERNATE|EDGE|EXCEPTION)_\d{3}"
NFR_ID = r"LD_NFR_[A-Z]+_\d{3}"
ANY_ID = re.compile(rf"LD_[A-Za-z0-9]+_UC_\d{{3}}(?:_SC_(?:MAIN|ALTERNATE|EDGE|EXCEPTION)_\d{{3}})?|{NFR_ID}")
REF_ITEM = re.compile(rf"^({SC_ID}|{NFR_ID}) \(([A-Za-z-]+)\) {EM} (\S.*)$")
GAP_ITEM = re.compile(r'^"(\S[^"]*)" \((Data|Service)\): GAP (Q-(?:spec|beh|des|prod)-\d{2,3})$')
REF_TYPES = {"State", "Data", "Activation", "Service"}
NFR_TYPES = {"NFR-Timing", "NFR-Reliability", "NFR-Security", "NFR-Usability", "NFR-Resource", "NFR-Maintainability"}


def _read(path):
    with open(path, "r", encoding="utf-8", newline="") as f:  # newline="" giu nguyen LF/CRLF
        return f.read()


def _write(path, content):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(content)


def _reject_if_input_path(path):
    parts = os.path.normpath(path).split(os.sep)
    if any(p.lower() == "input" for p in parts):
        print(f"ERROR: --file '{path}' nam trong thu muc ten \"input\" (file nguon, chua qua phan tich). Dung --outdir de ghi ban sao.",
              file=sys.stderr)
        sys.exit(1)


def ids_in_file(text):
    sc = set(re.findall(rf"^\| ID \| +\| ({SC_ID}) \|", text, re.MULTILINE))
    nfr = set(re.findall(rf"^\| ID \| ({NFR_ID}) \|", text, re.MULTILINE))
    return sc, nfr


def validate_value(sc_id, value, sc_known, nfr_known):
    """Raise ValueError neu gia tri vi pham grammar. sc_known / nfr_known: tap ID dich hop le."""
    if "\n" in value or "\r" in value:
        raise ValueError(f"{sc_id}: value chua newline (se pha cau truc 1 dong bang)")
    if "|" in value:
        raise ValueError(f'{sc_id}: value chua "|" (se lech cot bang)')
    if value == "None":
        return
    if re.fullmatch(r"\s*T\.?B\.?D\.?\s*", value, re.I) or not value.strip():
        raise ValueError(f"{sc_id}: T.B.D/rong khong hop le sau phan tich - dung None, link, hoac \"...\" (Data|Service): GAP Q-xxx-nn")
    for m in ANY_ID.finditer(value):
        if "_SC_" not in m.group(0) and not m.group(0).startswith("LD_NFR_"):
            raise ValueError(f"{sc_id}: '{m.group(0)}' la ID cua UC - phai dan ID scenario day du (..._SC_<TYPE>_nnn)")
    seen = set()
    for item in value.split("; "):
        m, g = REF_ITEM.match(item), GAP_ITEM.match(item)
        if m:
            tgt, typ, clause = m.group(1), m.group(2), m.group(3)
            is_nfr = tgt.startswith("LD_NFR_")
            if tgt == sc_id:
                raise ValueError(f"{sc_id}: tu tham chieu")
            if tgt in seen:
                raise ValueError(f"{sc_id}: {tgt} xuat hien 2 lan - gop cac atom cung dich thanh 1 item (noi bang \" AND \")")
            seen.add(tgt)
            if (is_nfr and tgt not in nfr_known) or (not is_nfr and tgt not in sc_known):
                raise ValueError(f"{sc_id}: dich {tgt} khong ton tai trong cac file da cho")
            if is_nfr and typ not in NFR_TYPES:
                raise ValueError(f"{sc_id}: Type '{typ}' khong hop le cho NFR ({', '.join(sorted(NFR_TYPES))})")
            if not is_nfr and typ not in REF_TYPES:
                raise ValueError(f"{sc_id}: Type '{typ}' khong hop le cho scenario ({', '.join(sorted(REF_TYPES))})")
            if ANY_ID.search(clause):
                raise ValueError(f"{sc_id}: phan trich Given cua {tgt} chua ID - se bi doc nhu dependency them; bo ID khoi phan trich")
        elif g:
            if ANY_ID.search(g.group(1)):
                raise ValueError(f"{sc_id}: phan trich GAP chua ID")
        else:
            raise ValueError(f"{sc_id}: item khong dung grammar: '{item[:70]}' (xem docstring / prompts/03_output.md)")


def find_scenario_block(text, scenario_id):
    """(start, end) = tu ngay sau dong '| ID | | {id} |' den truoc heading ke tiep (cap 1-5) hoac het file."""
    id_row = re.search(rf"^\| ID \| +\| {re.escape(scenario_id)} \|", text, re.MULTILINE)
    if not id_row:
        raise ValueError(f"khong tim thay Scenario ID: {scenario_id}")
    nxt = re.search(r"\n#{1,5} ", text[id_row.end():])
    return id_row.end(), (id_row.end() + nxt.start() if nxt else len(text))


def do_update(text, scenario_id, value, field_name="Dependency"):
    start, end = find_scenario_block(text, scenario_id)
    block = text[start:end]
    pattern = re.compile(rf"^\| {re.escape(field_name)} \|[^\r\n]*", re.MULTILINE)
    ms = list(pattern.finditer(block))
    if not ms:
        raise ValueError(f'{scenario_id}: khong tim thay dong "{field_name}"')
    if len(ms) > 1:
        raise ValueError(f'{scenario_id}: dong "{field_name}" khop {len(ms)} lan - dung lai')
    m = ms[0]
    row = block[m.start():m.end()]
    pm = re.match(r"^(\|[^|]*\|[^|]*\|)", row)
    prefix = pm.group(1) if pm else f"| {field_name} |"
    return text[: start + m.start()] + f"{prefix} {value} |" + text[start + m.end():]


def only_dependency_rows_changed(old, new):
    a, b = old.splitlines(), new.splitlines()
    if len(a) != len(b):
        return False, "so dong khac nhau"
    n = 0
    for x, y in zip(a, b):
        if x != y:
            n += 1
            if not x.startswith("| Dependency |") or not y.startswith("| Dependency |"):
                return False, f"dong khac ngoai Dependency: '{x[:50]}'"
    return True, f"{n} dong Dependency doi"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--files", "--file", nargs="+", required=True, dest="files", help="file SRS (scope cap nhat)")
    ap.add_argument("--mapping", required=True, help="JSON {SC_ID: gia tri}")
    ap.add_argument("--outdir", help="ghi ban sao vao day (file nguon giu nguyen)")
    ap.add_argument("--corpus", nargs="*", default=[], help="file chi doc de kiem tra ID dich")
    ap.add_argument("--field-name", default="Dependency")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--partial", action="store_true")
    args = ap.parse_args()

    for p in list(args.files) + list(args.corpus) + [args.mapping]:
        if not os.path.exists(p):
            print(f"ERROR: khong tim thay: {p}", file=sys.stderr)
            sys.exit(2)
    if not args.outdir and not args.dry_run:
        for p in args.files:
            _reject_if_input_path(p)

    with open(args.mapping, "r", encoding="utf-8") as f:
        mapping = json.load(f)

    texts = {p: _read(p) for p in args.files}
    owner = {}  # sc_id -> file
    sc_known, nfr_known, failed = set(), set(), []
    for p, t in texts.items():
        sc, nfr = ids_in_file(t)
        for i in sc:
            if i in owner:
                failed.append(f"ID {i} trung giua {os.path.basename(owner[i])} va {os.path.basename(p)} - xu ly truoc")
            owner[i] = p
        sc_known |= sc
        nfr_known |= nfr
    for p in args.corpus:
        sc, nfr = ids_in_file(_read(p))
        sc_known |= sc
        nfr_known |= nfr

    ok = 0
    new_texts = dict(texts)
    for sid, value in mapping.items():
        try:
            if sid not in owner:
                raise ValueError(f"{sid}: khong nam trong file nao cua --files")
            if args.field_name == "Dependency":
                validate_value(sid, value, sc_known, nfr_known)
            new_texts[owner[sid]] = do_update(new_texts[owner[sid]], sid, value, args.field_name)
            ok += 1
        except ValueError as e:
            failed.append(str(e))

    missing = sorted(set(owner) - set(mapping))
    if missing:
        print(f"CANH BAO: {len(missing)} scenario trong scope KHONG co trong mapping (giu gia tri cu): " + ", ".join(missing[:6])
              + (" ..." if len(missing) > 6 else ""), file=sys.stderr)

    for p in args.files:
        good, note = only_dependency_rows_changed(texts[p], new_texts[p])
        if not good:
            failed.append(f"{os.path.basename(p)}: {note}")
        else:
            print(f"  {os.path.basename(p)}: {note}")

    write = not args.dry_run and (not failed or args.partial)
    if write:
        for p in args.files:
            dst = os.path.join(args.outdir, os.path.basename(p)) if args.outdir else p
            if args.outdir:
                os.makedirs(args.outdir, exist_ok=True)
            _write(dst, new_texts[p])
    print(f"OK update {ok}/{len(mapping)} dong '{args.field_name}' trong {len(args.files)} file"
          + (" (dry-run, khong ghi)" if args.dry_run else (f" -> {args.outdir}" if args.outdir and write else "")))
    if failed:
        print(f"FAILED {len(failed)}:" + ("" if write else " (khong ghi gi)"), file=sys.stderr)
        for msg in failed:
            print(f"  - {msg}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
