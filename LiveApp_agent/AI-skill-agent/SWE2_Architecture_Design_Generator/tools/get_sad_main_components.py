#!/usr/bin/env python3
"""
tools/get_sad_main_components.py — Liệt kê MAIN component từ mục 2.2.1 của SAD (LiveApp).

Đọc file SAD Markdown, trả JSON về mọi component dưới `### 2.2.1` (layer, type, trách nhiệm,
đã có khối "Required Permissions" hay chưa). Dùng bởi /permission-definer và các skill đọc 2.2.1.

Usage:
    py -3 -I tools/get_sad_main_components.py --file ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md

Output (JSON, UTF-8):
    {
      "status": "ok",
      "sad_file": "...",
      "components": [
        {
          "index": 6,
          "name": "AsrEngine",
          "component_id": "CMP-ASR",
          "layer": "Data",
          "type": "Kotlin interface + adapters",
          "package": "app.livedirector.asr",
          "responsibilities": ["bullet 1", "bullet 2"],
          "has_permissions": true,
          "permissions_state": "table",        // "none" | "na" | "table"
          "permission_scope": "candidate"      // "candidate" | "none" | "backend"
        }
      ],
      "skipped": [ {"name": "...", "layer": "Platform", "reason": "..."} ]
    }

Layer (cột `Layer` của bảng Item/Value; xem rules/sad-text-format.md):
    UI, Data, Core        -> MAIN, permission_scope = "candidate" (có thể gọi API Android được bảo vệ)
    Presentation, Domain  -> MAIN, permission_scope = "none"      (không gọi API quyền)
    Backend               -> MAIN, permission_scope = "backend"   (Edge Function, không có quyền Android)
    Platform, External    -> bỏ qua (đưa vào "skipped"; chúng thuộc 2.2.2 RELATED)

Exit code: 0 = ok, 1 = lỗi (không đọc được file / không có 2.2.1).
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

CANDIDATE_LAYERS = {"ui", "data", "core"}
NONE_LAYERS = {"presentation", "domain"}
BACKEND_LAYERS = {"backend"}
SKIP_LAYERS = {"platform", "external"}
SKIP_ID_PREFIX = ("PLT-", "EXT-")


def _get_table_field(block: str, field_name: str) -> str:
    """Giá trị của dòng '| Field | Value |' trong bảng Item/Value (nằm trước **Description:**)."""
    head = block.split("**Description:**", 1)[0]
    pattern = re.compile(rf"\|\s*{re.escape(field_name)}\s*\|\s*(.+?)\s*\|", re.IGNORECASE)
    m = pattern.search(head)
    return m.group(1).strip() if m else "—"


def _get_responsibilities(block: str) -> list:
    resp_match = re.search(r"\*\*Responsibilities:\*\*(.*?)(?=\n\*\*|\n---|\Z)", block, re.DOTALL)
    if not resp_match:
        return []
    return [b.strip() for b in re.findall(r"^- (.+)$", resp_match.group(1), re.MULTILINE)]


def _permissions_state(block: str) -> str:
    m = re.search(r"\*\*Required Permissions:\*\*(.*)", block)
    if not m:
        return "none"
    first = m.group(1).strip()
    if first.upper().startswith("N/A"):
        return "na"
    return "table"


def _scope(layer: str) -> str:
    key = layer.split()[0].lower() if layer and layer != "—" else ""
    if key in CANDIDATE_LAYERS:
        return "candidate"
    if key in NONE_LAYERS:
        return "none"
    if key in BACKEND_LAYERS:
        return "backend"
    return "candidate"  # layer lạ: coi như ứng viên, người dùng sẽ xác nhận ở Step 1


def extract_main_components(file_path: str):
    text = Path(file_path).read_text(encoding="utf-8").replace("\r\n", "\n")

    section_match = re.search(
        r"###\s+2\.2\.1[^\n]*\n(.*?)(?=\n###\s+2\.2\.2|\n##\s+2\.3|\Z)",
        text, re.DOTALL | re.IGNORECASE,
    )
    if not section_match:
        return [], []

    section_text = section_match.group(1)
    comp_pattern = re.compile(
        r"####\s+2\.2\.1\.(\d+)\s+(.+?)\n(.*?)(?=\n####\s+2\.2\.1\.|\n###\s|\n##\s|\Z)", re.DOTALL
    )

    components, skipped = [], []
    for m in comp_pattern.finditer(section_text):
        index = int(m.group(1))
        name = m.group(2).strip()
        block = m.group(3)

        layer = _get_table_field(block, "Layer")
        comp_id = _get_table_field(block, "Component ID")
        layer_key = layer.split()[0].lower() if layer and layer != "—" else ""

        if layer_key in SKIP_LAYERS or comp_id.startswith(SKIP_ID_PREFIX):
            skipped.append({"name": name, "layer": layer, "reason": "Platform/External thuộc 2.2.2 RELATED"})
            continue

        state = _permissions_state(block)
        components.append({
            "index": index,
            "name": name,
            "component_id": comp_id,
            "layer": layer,
            "type": _get_table_field(block, "Type"),
            "package": _get_table_field(block, "Package"),
            "responsibilities": _get_responsibilities(block),
            "has_permissions": state != "none",
            "permissions_state": state,
            "permission_scope": _scope(layer),
        })
    return components, skipped


def main():
    parser = argparse.ArgumentParser(description="Liệt kê MAIN component từ SAD mục 2.2.1")
    parser.add_argument("--file", required=True, help="Đường dẫn file SAD Markdown")
    args = parser.parse_args()

    if not Path(args.file).exists():
        print(json.dumps({"status": "error", "message": f"File not found: {args.file}"}))
        sys.exit(1)

    try:
        components, skipped = extract_main_components(args.file)
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"status": "error", "message": str(e)}))
        sys.exit(1)

    if not components:
        print(json.dumps({
            "status": "error", "sad_file": args.file,
            "message": "Section 2.2.1 not found or contains no components",
        }))
        sys.exit(1)

    print(json.dumps({
        "status": "ok", "sad_file": args.file, "components": components, "skipped": skipped,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
