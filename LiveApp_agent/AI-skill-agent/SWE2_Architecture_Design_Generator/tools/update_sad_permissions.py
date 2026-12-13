#!/usr/bin/env python3
"""
tools/update_sad_permissions.py — Chèn/cập nhật khối "Required Permissions" vào SAD mục 2.2.1 (LiveApp).

Với mỗi MAIN component trong JSON đầu vào, tìm khối `#### 2.2.1.N <Name>` của nó trong SAD và
chèn (hoặc thay) khối **Required Permissions:** sau danh sách Responsibilities.

Hai chế độ cho mỗi component (tự nhận biết):
  UPDATE — đã có khối "Required Permissions" → thay tại chỗ
  INSERT — chưa có → thêm sau bullet Responsibilities cuối, trước dòng `---`

Usage:
    py -3 -I tools/update_sad_permissions.py \
        --file ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md \
        --permissions-file output/permissions_input.json

Input JSON (permissions-file):
    [
      {
        "component_name": "AsrEngine",
        "permissions": [
          {"name": "android.permission.RECORD_AUDIO", "type": "android",
           "purpose": "Capture speech for recognition"}
        ],
        "note": "Runtime permission: request before the first Live start."   // tùy chọn, in sau bảng
      },
      {"component_name": "GuardianEngine", "permissions": [], "na_reason": "pure domain"}  // -> N/A
    ]

  "type": "android" (quyền hệ thống/Play) | "custom" (quyền do app khai báo). "other" được coi là custom.
  "permissions": []  ->  ghi `**Required Permissions:** N/A` (kèm ` — <na_reason>` nếu có).

Output (JSON):
    {"status": "ok" | "partial", "file": "...",
     "results": [{"component": "AsrEngine", "status": "inserted" | "updated" | "not_found"}],
     "warnings": [...]}

Exit code: 0 = thành công (kể cả khi một số component không tìm thấy), 1 = lỗi nghiêm trọng.
"""

import argparse
import json
import re
import sys
from pathlib import Path

try:  # Windows console safe
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ── Permission block builder ─────────────────────────────────────────────────

TYPE_LABELS = {
    "android": "Android",
    "custom": "Custom",
    "other": "Custom",
}


def build_permissions_block(permissions: list, note: str = "", na_reason: str = "") -> str:
    """Khối Markdown `**Required Permissions:**`. Danh sách rỗng -> dòng N/A."""
    if not permissions:
        suffix = f" — {na_reason}" if na_reason else ""
        return f"**Required Permissions:** N/A{suffix}"

    lines = [
        "**Required Permissions:**",
        "",
        "| Permission | Type | Purpose |",
        "| --- | --- | --- |",
    ]
    for p in permissions:
        name = p.get("name", "").strip()
        ptype = TYPE_LABELS.get(str(p.get("type", "custom")).lower(), "Custom")
        purpose = p.get("purpose", "T.B.D")
        lines.append(f"| {name} | {ptype} | {purpose} |")

    if note:
        lines.append("")
        lines.append(note)
    return "\n".join(lines)


# ── SAD file patcher ─────────────────────────────────────────────────────────

def _find_component_block(text: str, component_name: str):
    """
    Tìm khối `#### 2.2.1.N <ComponentName>`.
      group(1) = dòng heading (kèm \\n)
      group(2) = thân khối
      group(3) = phần kết: `\\n---` , hoặc (rỗng) ngay trước heading kế tiếp, hoặc hết file
    """
    escaped = re.escape(component_name)
    pattern = re.compile(
        rf"(####[ \t]+2\.2\.1\.\d+[ \t]+{escaped}[ \t]*\n)"
        rf"(.*?)"
        rf"(\n---(?:\n|$)|(?=\n#{{2,4}}[ \t])|\Z)",
        re.DOTALL,
    )
    return pattern.search(text)


_PERM_BLOCK = re.compile(
    r"(?:(?<=\n\n)|^)\*\*Required Permissions:\*\*.*?(?=\n\n\*\*|\Z)", re.DOTALL
)
_RESP_BLOCK = re.compile(r"\*\*Responsibilities:\*\*.*?(?=\n\n\*\*|\Z)", re.DOTALL)


def _patch_body(body: str, permissions_md: str):
    """Trả (thân mới, 'updated' | 'inserted')."""
    core = body.rstrip()
    trailing = body[len(core):] or "\n"

    existing = _PERM_BLOCK.search(core)
    if existing:
        new_core = core[: existing.start()] + permissions_md + core[existing.end():]
        return new_core + trailing, "updated"

    resp = _RESP_BLOCK.search(core)
    if resp:
        new_core = core[: resp.end()] + "\n\n" + permissions_md + core[resp.end():]
    else:
        new_core = core + "\n\n" + permissions_md
    return new_core + trailing, "inserted"


def update_component_permissions(text: str, component_name: str, permissions_md: str):
    """Trả (text mới, 'updated' | 'inserted' | 'not_found')."""
    match = _find_component_block(text, component_name)
    if not match:
        return text, "not_found"
    patched, status = _patch_body(match.group(2), permissions_md)
    new_block = match.group(1) + patched + match.group(3)
    return text[: match.start()] + new_block + text[match.end():], status


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Chèn Required Permissions vào SAD mục 2.2.1")
    parser.add_argument("--file", required=True, help="Đường dẫn file SAD Markdown")
    parser.add_argument("--permissions-file", required=True,
                        help="JSON: danh sách {component_name, permissions[], note?, na_reason?}")
    args = parser.parse_args()

    sad_path = Path(args.file)
    perm_path = Path(args.permissions_file)

    if not sad_path.exists():
        print(json.dumps({"status": "error", "message": f"SAD file not found: {args.file}"}))
        sys.exit(1)
    if not perm_path.exists():
        print(json.dumps({"status": "error", "message": f"Permissions file not found: {args.permissions_file}"}))
        sys.exit(1)

    try:
        permissions_data = json.loads(perm_path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        print(json.dumps({"status": "error", "message": f"Invalid JSON in permissions file: {e}"}))
        sys.exit(1)

    raw = sad_path.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")

    results, warnings = [], []
    for entry in permissions_data:
        component_name = entry.get("component_name", "").strip()
        if not component_name:
            continue
        permissions = entry.get("permissions", [])
        for p in permissions:
            if str(p.get("type", "custom")).lower() not in TYPE_LABELS:
                warnings.append(f"{component_name}: unknown type '{p.get('type')}' for {p.get('name')} -> Custom")
        permissions_md = build_permissions_block(
            permissions, entry.get("note", ""), entry.get("na_reason", "")
        )
        text, status = update_component_permissions(text, component_name, permissions_md)
        results.append({"component": component_name, "status": status})

    out = text.replace("\n", "\r\n") if crlf else text
    sad_path.write_bytes(out.encode("utf-8"))

    not_found = [r["component"] for r in results if r["status"] == "not_found"]
    warnings += [f"Component not found in SAD: {c}" for c in not_found]
    output = {"status": "partial" if not_found else "ok", "file": args.file, "results": results}
    if warnings:
        output["warnings"] = warnings
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
