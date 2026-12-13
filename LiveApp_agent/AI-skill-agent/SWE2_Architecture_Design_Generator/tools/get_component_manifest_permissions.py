#!/usr/bin/env python3
"""
tools/get_component_manifest_permissions.py — Đọc quyền từ AndroidManifest.xml của dự án LiveApp.

Bằng chứng (evidence) cho /permission-definer: quét `AndroidManifest.xml`, trả JSON gọn về
quyền khai báo, dịch vụ (kèm foregroundServiceType), uses-feature, quyền tự định nghĩa,
và cảnh báo nhất quán. KHÔNG cần mạng. Chưa có mã nguồn -> status "no_source" (không phải lỗi).

Usage:
    py -3 -I tools/get_component_manifest_permissions.py                       # quét ../../src
    py -3 -I tools/get_component_manifest_permissions.py --manifest ../../src
    py -3 -I tools/get_component_manifest_permissions.py --manifest path/to/AndroidManifest.xml

  --manifest  file hoặc thư mục (lặp lại được). Thư mục: tìm đệ quy AndroidManifest.xml,
              bỏ qua build/, .git/, .gradle/, test/, androidTest/.

Output (JSON, UTF-8):
    {
      "status": "ok",                       // "ok" | "no_source" | "error"
      "manifests_found": ["../../src/app/src/main/AndroidManifest.xml"],
      "manifests": [
        {
          "file": "...", "module": "app", "package": "app.livedirector",
          "uses_permission": [{"name": "android.permission.RECORD_AUDIO", "type": "android",
                               "runtime": true, "max_sdk_version": null, "sdk23_only": false}],
          "declares_permission": [{"name": "...", "protection_level": "signature"}],
          "services": [{"name": ".live.LiveSessionService", "foreground_service_type": "microphone",
                        "exported": "false", "permission": null}],
          "receivers": [{"name": "...", "exported": "false"}],
          "uses_feature": [{"name": "android.hardware.microphone", "required": "false"}]
        }
      ],
      "uses_permission": [{"name": "...", "type": "android", "runtime": true, "modules": ["app"]}],
      "declares_permission": [...],
      "foreground_service_types": ["microphone"],
      "warnings": ["microphone foreground service without FOREGROUND_SERVICE_MICROPHONE"]
    }

Phân loại `type`: "android" = android.permission.* / com.android.vending.* ;
                  "custom"  = quyền do app khai báo hoặc tên khác.
`runtime` = true với các quyền "dangerous"/runtime đã biết (RECORD_AUDIO, POST_NOTIFICATIONS,
BLUETOOTH_CONNECT, CAMERA, vị trí, ...).

Exit code: 0 = ok hoặc no_source, 1 = lỗi tham số/đọc.
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

try:  # Windows console safe
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ANDROID_NS = "http://schemas.android.com/apk/res/android"
DEFAULT_SRC = Path("../../src")
EXCLUDE_DIRS = {"build", ".git", ".gradle", "test", "tests", "androidTest", "node_modules", ".idea"}

RUNTIME_PERMISSIONS = {
    "android.permission.RECORD_AUDIO",
    "android.permission.POST_NOTIFICATIONS",
    "android.permission.BLUETOOTH_CONNECT",
    "android.permission.BLUETOOTH_SCAN",
    "android.permission.CAMERA",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.READ_MEDIA_AUDIO",
    "android.permission.READ_MEDIA_VIDEO",
    "android.permission.READ_MEDIA_IMAGES",
    "android.permission.READ_EXTERNAL_STORAGE",
    "android.permission.READ_PHONE_STATE",
    "android.permission.READ_CONTACTS",
}


def _a(el, name):
    """Giá trị thuộc tính android:<name> (hoặc None)."""
    return el.get(f"{{{ANDROID_NS}}}{name}")


def _classify(name: str, declared: set) -> str:
    if name in declared:
        return "custom"
    if name.startswith("android.permission.") or name.startswith("com.android.vending."):
        return "android"
    return "custom"


def find_manifests(paths):
    found, missing = [], []
    for p in paths:
        p = Path(p)
        if not p.exists():
            missing.append(p.as_posix())
            continue
        if p.is_file():
            found.append(p)
            continue
        for f in sorted(p.rglob("AndroidManifest.xml")):
            if not (set(f.relative_to(p).parts[:-1]) & EXCLUDE_DIRS):
                found.append(f)
    return found, missing


def _module_name(manifest: Path) -> str:
    parts = manifest.parts
    if "src" in parts:
        i = len(parts) - 1 - parts[::-1].index("src")
        if i > 0:
            return parts[i - 1]
    return manifest.parent.name


def parse_manifest(path: Path, warnings: list) -> dict:
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        warnings.append(f"{path.as_posix()}: XML parse error: {e}")
        return {}

    declares = []
    for el in root.findall("permission"):
        declares.append({"name": _a(el, "name"), "protection_level": _a(el, "protectionLevel")})
    declared_names = {d["name"] for d in declares if d["name"]}

    uses = []
    for tag in ("uses-permission", "uses-permission-sdk-23"):
        for el in root.findall(tag):
            n = _a(el, "name")
            if not n:
                continue
            uses.append({
                "name": n,
                "type": _classify(n, declared_names),
                "runtime": n in RUNTIME_PERMISSIONS,
                "max_sdk_version": _a(el, "maxSdkVersion"),
                "sdk23_only": tag == "uses-permission-sdk-23",
            })

    features = [{"name": _a(el, "name") or _a(el, "glEsVersion"), "required": _a(el, "required")}
                for el in root.findall("uses-feature")]

    services, receivers = [], []
    app = root.find("application")
    if app is not None:
        for el in app.findall("service"):
            services.append({
                "name": _a(el, "name"),
                "foreground_service_type": _a(el, "foregroundServiceType"),
                "exported": _a(el, "exported"),
                "permission": _a(el, "permission"),
            })
        for el in app.findall("receiver"):
            receivers.append({"name": _a(el, "name"), "exported": _a(el, "exported")})

    return {
        "file": path.as_posix(),
        "module": _module_name(path),
        "package": root.get("package"),
        "uses_permission": uses,
        "declares_permission": declares,
        "services": services,
        "receivers": receivers,
        "uses_feature": features,
    }


def consistency_warnings(manifests: list) -> list:
    warns = []
    for m in manifests:
        names = {u["name"] for u in m["uses_permission"]}
        for s in m["services"]:
            fgt = s.get("foreground_service_type") or ""
            if not fgt:
                continue
            label = f"{m['module']}:{s['name']}"
            if "android.permission.FOREGROUND_SERVICE" not in names:
                warns.append(f"{label}: foreground service without FOREGROUND_SERVICE")
            if "microphone" in fgt:
                if "android.permission.FOREGROUND_SERVICE_MICROPHONE" not in names:
                    warns.append(f"{label}: microphone foreground service without FOREGROUND_SERVICE_MICROPHONE (required when targetSdk >= 34)")
                if "android.permission.RECORD_AUDIO" not in names:
                    warns.append(f"{label}: microphone foreground service without RECORD_AUDIO")
        for u in m["uses_permission"]:
            if u["name"] in ("android.permission.SYSTEM_ALERT_WINDOW", "android.permission.CAMERA",
                             "android.permission.BIND_ACCESSIBILITY_SERVICE"):
                warns.append(f"{m['module']}: {u['name']} is outside the LiveApp scope (see permission-definer 'Không thêm')")
    return warns


def main():
    parser = argparse.ArgumentParser(description="Đọc quyền từ AndroidManifest.xml (LiveApp)")
    parser.add_argument("--manifest", action="append",
                        help="File AndroidManifest.xml hoặc thư mục (mặc định ../../src); lặp lại được")
    args = parser.parse_args()
    paths = args.manifest or [DEFAULT_SRC.as_posix()]

    files, missing = find_manifests(paths)
    if not files:
        print(json.dumps({
            "status": "no_source",
            "searched": [Path(p).as_posix() for p in paths],
            "missing": missing,
            "message": "No AndroidManifest.xml found; derive permissions from responsibilities (ASSUMPTION).",
        }, indent=2, ensure_ascii=False))
        return

    warnings = []
    manifests = [m for m in (parse_manifest(f, warnings) for f in files) if m]
    if not manifests:
        print(json.dumps({"status": "error", "message": "All manifests failed to parse", "warnings": warnings}))
        sys.exit(1)

    merged, declared = {}, {}
    fg_types = set()
    for m in manifests:
        for u in m["uses_permission"]:
            e = merged.setdefault(u["name"], {"name": u["name"], "type": u["type"],
                                              "runtime": u["runtime"], "modules": []})
            if m["module"] not in e["modules"]:
                e["modules"].append(m["module"])
        for d in m["declares_permission"]:
            if d["name"]:
                declared[d["name"]] = d
        for s in m["services"]:
            for t in (s.get("foreground_service_type") or "").split("|"):
                if t:
                    fg_types.add(t)

    warnings += consistency_warnings(manifests)
    print(json.dumps({
        "status": "ok",
        "manifests_found": [f.as_posix() for f in files],
        "manifests": manifests,
        "uses_permission": sorted(merged.values(), key=lambda x: x["name"]),
        "declares_permission": sorted(declared.values(), key=lambda x: x["name"]),
        "foreground_service_types": sorted(fg_types),
        "warnings": warnings,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
