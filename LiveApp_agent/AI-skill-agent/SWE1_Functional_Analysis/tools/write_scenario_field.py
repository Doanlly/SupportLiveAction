#!/usr/bin/env python3
"""
tools/write_scenario_field.py  (LiveApp, stdlib only)
Write, update, or patch ONE Scenario block in an SWE.1 SRS file `LD_SWE1_<Function>_SRS.md`
(format of SWE1_Requirements_Analysis/template; Scenario = `#####` heading + 3-column table).

Three modes:
  --mode update       Replace an existing Scenario's full block (heading + table + note lines)
  --mode append       Insert a new Scenario block right after a specified existing Scenario
  --mode patch-field  Replace exactly 1 field row inside an existing Scenario's table
                      (e.g. Then, Acceptance Criteria, Source reference, Dependency, Technical Feasibility)

Anchoring uses the exact Scenario ID in the `| ID | | LD_..._SC_..._nnn |` row (and the `#####`
heading above it) -- never the scenario TYPE, because every UC has its own "Main Scenario" heading.
A duplicated ID row aborts the run (exit 1) instead of silently editing the first occurrence.
`append` also refuses an ID that already exists, and `update`/`append` require the content-file's
`| ID | | ... |` row to equal --id. If the content-file STARTS with a `####` / `###` / `##` heading (new
category / new UC / new Feature + its first Scenario), `append` inserts it after the end of the anchor's
enclosing section of that level; a plain `#####` Scenario block goes right after the anchor Scenario.

Expected table format: header `| Field | Subfield | Content |`; fields without a subfield (ID, Type,
Priority, ...) keep column 2 empty and the value sits in column 3, e.g. `| ID | | SC_ID |`.

Usage (Windows):
  py -3 -I tools/write_scenario_field.py --mode update --id SC_ID --file SRS.md --content-file NEW.md
  py -3 -I tools/write_scenario_field.py --mode append --id NEW_ID --after PREV_ID --file SRS.md --content-file NEW.md
  py -3 -I tools/write_scenario_field.py --mode patch-field --id SC_ID --field "Then" --file SRS.md --content-file NEW.md
  py -3 -I tools/write_scenario_field.py --mode patch-field --id SC_ID --field "Input Data" --subfield State --file SRS.md --content-file NEW.md
  add --dry-run to see what would change without writing.

Notes:
  - The script does NOT decide content: the agent authors the new/patched text first and saves it
    to --content-file (UTF-8). Multi-line cell content must already use `<br>` (one table row = one line).
  - "update": --content-file must contain the FULL replacement block INCLUDING any
    "⚠️ Not yet confirmed (Qn): ..." lines that must remain; they are NOT preserved automatically.
  - After running, verify with a cheap `Select-String -Pattern "<ID>" -Path SRS.md` count (must be
    1 per ID row) and re-run `py -3 -I SWE1_Requirements_Analysis/tools/check_srs.py SRS.md`;
    do not re-read the whole file.
  - When a patch changes the "Source reference" or "Then", re-check the Cross-Scenario matrix and
    the coverage tool (prompts/05_resolve.md, CASCADE CHECK).

Exit codes: 0 = success, 1 = error (message on stderr)
"""

import re
import sys
import argparse
import os

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

INPUT_OUTPUT_SUBFIELDS = ["State", "Audio", "UI", "Data"]  # the LD app has no Video category


_EOL_CRLF = False  # line-ending convention of the SRS file being edited (kept on write)


def _read(path, content_file=False):
    # newline="" disables Python's universal-newline translation so the file's
    # original line-ending convention (LF or CRLF) is detected, then the text is
    # normalised to "\n" for the regex work and converted back in _write().
    # content_file=True: use utf-8-sig so a BOM written by Windows PowerShell 5.1
    # (`Set-Content -Encoding UTF8`) never leaks into a table cell.
    global _EOL_CRLF
    with open(path, "r", encoding="utf-8-sig" if content_file else "utf-8", newline="") as f:
        s = f.read()
    if not content_file:
        n_crlf = s.count("\r\n")
        _EOL_CRLF = n_crlf > (s.count("\n") - n_crlf)
    return s.replace("\r\n", "\n")


DRY_RUN = False


def _write(path, content):
    # newline="" again: write exactly the bytes we constructed, without
    # translating "\n" to os.linesep (an LF file must stay LF, a CRLF file stays CRLF).
    if _EOL_CRLF:
        content = content.replace("\n", "\r\n")
    if DRY_RUN:
        print(f"DRY-RUN: would write {len(content)} chars to {path} (nothing written)")
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(content)


def find_scenario_block(text, scenario_id):
    """
    Return (start, end) span of the full Scenario block for `scenario_id`:
    from its ##### heading line down to (not including) the next heading of
    level ##### or shallower (####/###/##/#), or end of file.
    Raises ValueError if the scenario ID or its heading cannot be located.
    """
    escaped_id = re.escape(scenario_id)
    # re.search() chỉ trả về occurrence ĐẦU TIÊN khớp ID này trong toàn file.
    # Nếu ID bị trùng ở >1 nơi (lỗi đặt tên/copy-paste), mọi lệnh update/patch-field/--after
    # nhắm vào ID đó sẽ luôn resolve về occurrence đầu tiên -- không có cảnh báo gì.
    # => luôn grep -c "<ID>" TRƯỚC khi gọi tool để chắc ID không bị trùng (xem scenario_format_rules.md mục 10).
    # Cột 2 (Subfield) để trống, giá trị ID ở cột 3: | ID | | {id} |.
    # Số khoảng trắng đệm quanh cột trống có thể là 1 hoặc 2 tuỳ nơi tạo file -- dùng \s+
    # (thay vì đúng 1 dấu cách) để khớp cả hai, không chỉ literal " ".
    id_pat = re.compile(rf"^\|\s*ID\s*\|\s*\|\s*{escaped_id}\s*\|[ \t]*\r?$", re.MULTILINE)
    id_rows = list(id_pat.finditer(text))
    if not id_rows:
        raise ValueError(f"Scenario ID not found in file: {scenario_id}")
    if len(id_rows) > 1:
        # LiveApp hardening: refuse to guess which duplicate to edit.
        raise ValueError(f"Scenario ID appears {len(id_rows)} times in file (duplicate) -- fix the duplicate first: {scenario_id}")
    id_row = id_rows[0]

    heading_start = text.rfind("\n#####", 0, id_row.start())
    if heading_start == -1:
        raise ValueError(f"Could not locate ##### heading above ID row for: {scenario_id}")
    block_start = heading_start + 1  # skip the leading \n

    # Biên kết thúc block = heading kế tiếp ở BẤT KỲ cấp nào (# tới #####).
    # Nếu không tìm thấy heading nào sau đó (VD scenario này là scenario cuối cùng của file,
    # và file thiếu hẳn các Section sau như Non-functional Requirements) -> block sẽ kéo dài
    # tới HẾT FILE. Cẩn thận khi dùng --mode update cho scenario cuối cùng của 1 file như vậy.
    next_heading = re.search(r"\n#{1,5} ", text[id_row.end():])
    block_end = id_row.end() + next_heading.start() if next_heading else len(text)
    return block_start, block_end


def _id_rows(text, scenario_id):
    pat = re.compile(rf"^\|\s*ID\s*\|\s*\|\s*{re.escape(scenario_id)}\s*\|[ \t]*\r?$", re.MULTILINE)
    return list(pat.finditer(text))


def _check_block_id(new_content, scenario_id):
    """The content-file of update/append must carry the same ID row as --id (guards against pasting the wrong block)."""
    m = re.search(r"^\|\s*ID\s*\|\s*\|\s*([^|]*?)\s*\|[ \t]*\r?$", new_content, re.MULTILINE)
    if not m:
        raise ValueError("content-file has no '| ID | | <scenario id> |' row -- it must hold the full Scenario block")
    if m.group(1) != scenario_id:
        raise ValueError(f"content-file ID row is '{m.group(1)}' but --id is '{scenario_id}'")


def cmd_update(args):
    text = _read(args.file)
    start, end = find_scenario_block(text, args.id)
    new_content = _read(args.content_file, content_file=True).strip()
    _check_block_id(new_content, args.id)
    # Thay THẲNG toàn bộ block cũ (start..end) bằng content-file -- không giữ lại bất cứ gì
    # của block cũ, kể cả dòng Open Q&A/Assumption Note ngay dưới table. Nếu note đó cần giữ,
    # phải tự chép nó vào content-file trước khi gọi update (xem 05_resolve.md Bước 4).
    # Chỉ nối "\n" (không phải "\n\n"): text[end:] luôn đã bắt đầu bằng đúng 1 "\n" (từ cách
    # next_heading được tìm trong find_scenario_block()) -- nối thêm "\n\n" sẽ dư 1 dòng trống.
    result = text[:start] + new_content + "\n" + text[end:]
    _write(args.file, result)
    print(f"OK update {args.id}")


def cmd_append(args):
    text = _read(args.file)
    if _id_rows(text, args.id):
        raise ValueError(f"Scenario ID already exists in file -- use --mode update instead of append: {args.id}")
    _, prev_end = find_scenario_block(text, args.after)
    new_content = _read(args.content_file, content_file=True).strip()
    _check_block_id(new_content, args.id)
    # Content that starts with a higher-level heading (a new category `####`, a new UC `###`, or a new
    # Feature `##`) must go AFTER the end of the anchor's enclosing section of that level, not right after
    # the anchor scenario (otherwise a new Feature would land inside the previous UC, before its
    # "Exception Scenario" heading). `#####` content (a plain Scenario) keeps the old behaviour.
    first_h = re.search(r"^(#{1,5}) ", new_content, re.MULTILINE)
    lvl = len(first_h.group(1)) if first_h else 5
    if lvl < 5:
        nxt = re.search(rf"\n#{{1,{lvl}}} ", text[prev_end:])
        prev_end = prev_end + nxt.start() if nxt else len(text)
    # text[:prev_end] luôn đã tự kết thúc bằng đúng 1 "\n" -- rstrip bỏ "\n" đó trước, rồi
    # tự thêm đúng "\n\n" (= 1 dòng trống), tránh dư thành 2 dòng trống.
    before = text[:prev_end].rstrip("\n")
    result = before + "\n\n" + new_content + "\n" + text[prev_end:]
    _write(args.file, result)
    print(f"OK append {args.id} after {args.after}")


def cmd_patch_field(args):
    text = _read(args.file)
    start, end = find_scenario_block(text, args.id)
    block = text[start:end]
    new_value = _read(args.content_file, content_file=True).strip()
    field = args.field

    if field in ("Given", "When", "Then"):
        label = {
            "Given": r"^\|\s*Description\s*\|\s*Given\s*\|.*$",
            "When": r"^\|\s*\|\s*When\s*\|.*$",
            "Then": r"^\|\s*\|\s*Then\s*\|.*$",
        }[field]
        pattern = re.compile(label, re.MULTILINE)
        matches = list(pattern.finditer(block))
        search_block = block
        base_offset = 0

    elif field in ("Input Data", "Output Data"):
        if not args.subfield or args.subfield not in INPUT_OUTPUT_SUBFIELDS:
            raise ValueError(
                f'--subfield required (one of {INPUT_OUTPUT_SUBFIELDS}) when --field is "{field}"'
            )
        # Input Data và Output Data đều có subfield tên giống nhau (State/Audio/UI/Data).
        # Phải giới hạn vùng tìm kiếm về ĐÚNG group (chỉ từ dòng "State" của field này đến
        # trước dòng top-level tiếp theo), nếu không "Audio" của Input Data có thể bị nhầm
        # với "Audio" của Output Data trong cùng scenario.
        group_start_m = re.search(rf"^\|\s*{re.escape(field)}\s*\|\s*State\s*\|.*$", block, re.MULTILINE)
        if not group_start_m:
            raise ValueError(f'"{field}" group (State row) not found in scenario {args.id}')
        after_start = block[group_start_m.end():]
        # Dò điểm kết thúc group: dòng đầu tiên có cột 1 KHÔNG rỗng sau group_start
        # (vì các dòng subfield tiếp theo trong cùng group luôn để cột 1 trống, mô phỏng merged cell).
        next_group_m = re.search(r"^\|\s*[^|\s][^|]*\|", after_start, re.MULTILINE)
        group_end = group_start_m.end() + (next_group_m.start() if next_group_m else len(after_start))
        search_block = block[group_start_m.start():group_end]
        base_offset = group_start_m.start()

        if args.subfield == "State":
            pattern = re.compile(rf"^\|\s*{re.escape(field)}\s*\|\s*State\s*\|.*$", re.MULTILINE)
        else:
            pattern = re.compile(rf"^\|\s*\|\s*{re.escape(args.subfield)}\s*\|.*$", re.MULTILINE)
        matches = list(pattern.finditer(search_block))

    else:
        pattern = re.compile(rf"^\| {re.escape(field)} \|.*$", re.MULTILINE)
        matches = list(pattern.finditer(block))
        search_block = block
        base_offset = 0

    if not matches:
        suffix = f' / subfield "{args.subfield}"' if args.subfield else ""
        raise ValueError(f'Field "{field}"{suffix} not found in scenario {args.id}')
    if len(matches) > 1:
        # An toàn hơn là sai: nếu field/subfield này khớp nhiều hơn 1 dòng trong CHÍNH scenario
        # đang sửa (không nên xảy ra với format chuẩn) -> dừng lại, không đoán dòng nào đúng.
        raise ValueError(f'Field "{field}" matched {len(matches)} rows in scenario {args.id} -- ambiguous, refine')

    m = matches[0]
    abs_start = start + base_offset + m.start()
    abs_end = start + base_offset + m.end()

    row_text = text[abs_start:abs_end]
    # Format chuẩn hiện tại: nội dung cần thay LUÔN ở cột 3 (cột cuối) -- cột 2 giữ nguyên,
    # dù đó là subfield label thật (Given/When/Then/State/Audio/UI/Data) hay để trống
    # (Type/Status/Priority/... không có subfield).
    prefix_m = re.match(r"^(\|[^|]*\|[^|]*\|)", row_text)
    prefix = prefix_m.group(1) if prefix_m else "|"
    if "\n" in new_value or "\r" in new_value:
        raise ValueError("content-file for patch-field must be ONE line (use <br> for line breaks inside the cell)")
    # `.*$` above also swallows a trailing "\r" of CRLF files: keep it so the line ending is not changed.
    eol = "\r" if row_text.endswith("\r") else ""
    new_row = f"{prefix} {new_value} |{eol}"

    result = text[:abs_start] + new_row + text[abs_end:]
    _write(args.file, result)
    suffix = f" / {args.subfield}" if args.subfield else ""
    print(f"OK patch-field {args.id} :: {field}{suffix}")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--mode", required=True, choices=["update", "append", "patch-field"])
    parser.add_argument("--id", required=True, help="Scenario ID being written/patched")
    parser.add_argument("--after", default=None, help="APPEND mode: existing Scenario ID to insert after")
    parser.add_argument("--field", default=None, help='PATCH-FIELD mode: e.g. "Given", "Acceptance Criteria"')
    parser.add_argument(
        "--subfield", default=None,
        help="PATCH-FIELD mode: for Input/Output Data, one of State/Audio/UI/Data",
    )
    parser.add_argument("--file", required=True, help="Path to SRS output .md file")
    parser.add_argument("--content-file", required=True, help="File containing the new content")
    parser.add_argument("--dry-run", action="store_true", help="Validate and report, but do not write the SRS file")
    args = parser.parse_args()
    global DRY_RUN
    DRY_RUN = args.dry_run

    for path, flag in [(args.file, "--file"), (args.content_file, "--content-file")]:
        if not os.path.exists(path):
            print(f"ERROR: {flag} not found: {path}", file=sys.stderr)
            sys.exit(1)

    if args.mode == "append" and not args.after:
        print("ERROR: --after is required for --mode append", file=sys.stderr)
        sys.exit(1)
    if args.mode == "patch-field" and not args.field:
        print("ERROR: --field is required for --mode patch-field", file=sys.stderr)
        sys.exit(1)

    try:
        {"update": cmd_update, "append": cmd_append, "patch-field": cmd_patch_field}[args.mode](args)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR (unexpected): {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
