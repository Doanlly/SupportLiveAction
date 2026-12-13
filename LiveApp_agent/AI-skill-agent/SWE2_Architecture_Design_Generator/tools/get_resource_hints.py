#!/usr/bin/env python3
"""
tools/get_resource_hints.py — Trích gợi ý hiệu chỉnh tài nguyên từ mã nguồn Kotlin của LiveApp.

Quét `*.kt` và trích:
  • Hằng số chu kỳ: *_PERIOD_MS, *_INTERVAL_MS, CHECKPOINT_*, ... -> gợi ý CPU steady (tác vụ định kỳ)
  • Hằng số timeout/trễ: *_TIMEOUT_MS, *_COOLDOWN_MS, *_DELAY_MS, ... -> gợi ý thời gian peak
  • Hằng số kích thước: MAX_*, *_SIZE, *_CAPACITY, *_LIMIT -> gợi ý RAM bộ đệm/cache
  • Collection lớn trên heap: mutableMapOf, ArrayDeque, LruCache, ConcurrentHashMap, ...
  • Bộ đệm Flow/Channel: MutableSharedFlow(replay/extraBufferCapacity/onBufferOverflow), Channel(capacity)
  • Số luồng nền: HandlerThread, newSingleThreadContext, Executors.new*, thread { }

Hằng số hợp lệ: `const val NAME = 5_000L`, `val NAME: Int = 30` (tên VIẾT_HOA), hoặc `5.seconds` /
`200.milliseconds` / `1.minutes` (quy đổi ra ms).

Claude đọc JSON này thay cho mã thô khi viết SAD 3.4 Resource Usage. Không cần mạng.
Không có `.kt` -> status "no_source" (không phải lỗi).

Usage:
    py -3 -I tools/get_resource_hints.py --src ../../src/matcher
    py -3 -I tools/get_resource_hints.py --src ../../src/asr --src ../../src/live-engine

Output (JSON, UTF-8):
    {
      "status": "ok",
      "modules_scanned": ["matcher"],
      "total_background_threads": 1,
      "period_constants":  [{"name": "CHECKPOINT_INTERVAL_MS", "value": 5000, "unit": "ms",
                             "hint": "periodic_task", "class": "SessionCheckpointer", "file": "X.kt"}],
      "timeout_constants": [{"name": "DEDUP_COOLDOWN_MS", "value": 10000, "unit": "ms",
                             "hint": "op_timeout", "class": "GuardianEngine", "file": "X.kt"}],
      "size_constants":    [{"name": "MAX_PARTIAL_QUEUE", "value": 8, "unit": "count",
                             "hint": "buffer_or_cache", "class": "...", "file": "X.kt"}],
      "large_collections": [{"type": "mutableMapOf", "field": "cooldowns", "class": "GuardianEngine", "file": "X.kt"}],
      "flow_buffers":      [{"kind": "MutableSharedFlow", "field": "_alerts", "capacity": "16",
                             "overflow": "DROP_OLDEST", "class": "GuardianEngine", "file": "X.kt"}]
    }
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

EXCLUDE_DIRS = {"build", ".git", ".gradle", "test", "androidTest", "testFixtures", ".idea"}

_CLASS_DECL = re.compile(r"\b(?:class|object|interface)\s+(\w+)")

# const val NAME = 5_000L | val NAME: Long = 5000 | val NAME = 5.seconds   (NAME viết hoa)
_NUM_CONST = re.compile(
    r"\b(?:const\s+)?val\s+([A-Z][A-Z0-9_]+)\s*(?::\s*(?:Long|Int|Float|Double))?\s*=\s*([\d_]+)[LlFf]?\b(?!\.)"
)
_DUR_CONST = re.compile(
    r"\b(?:const\s+)?val\s+([A-Z][A-Z0-9_]+)\s*(?::\s*\w+)?\s*=\s*([\d_]+)\.(milliseconds|seconds|minutes|hours)\b"
)
_DUR_MS = {"milliseconds": 1, "seconds": 1000, "minutes": 60_000, "hours": 3_600_000}

_PERIOD_KW = ("PERIOD", "INTERVAL", "CYCLE", "POLL", "SCAN", "REPEAT", "SCHEDULE", "REFRESH", "CHECKPOINT", "TICK")
_TIMEOUT_KW = ("TIMEOUT", "DEADLINE", "EXPIRE", "WAIT", "RETRY", "DELAY", "COOLDOWN", "DEBOUNCE", "TTL", "GRACE")
_SIZE_KW = ("MAX_", "_SIZE", "_CAPACITY", "_LIMIT", "_COUNT", "BUFFER", "_ENTRIES")
_SIZE_NOISE = ("_COLOR", "_PIXEL", "_ID", "_REQUEST_CODE", "_KEY", "_VERSION", "_DP", "_SP")

_LARGE_COLLECTION = re.compile(
    r"\b(?:val|var)\s+(\w+)\s*(?::\s*[^=\n]+)?=\s*"
    r"(mutableMapOf|mutableListOf|mutableSetOf|HashMap|LinkedHashMap|ConcurrentHashMap|ArrayList|ArrayDeque|"
    r"LinkedList|CopyOnWriteArrayList|ConcurrentLinkedQueue|SparseArray|LruCache|TreeMap|HashSet)\b"
)
_SHARED_FLOW = re.compile(r"\b(?:val|var)\s+(\w+)\s*(?::\s*[^=\n]+)?=\s*MutableSharedFlow\s*(?:<[^>(]*>)?\s*\(([^)]*)\)")
_CHANNEL = re.compile(r"\b(?:val|var)\s+(\w+)\s*(?::\s*[^=\n]+)?=\s*Channel\s*(?:<[^>(]*>)?\s*\(([^)]*)\)")

_BG_THREADS = (
    re.compile(r"\bHandlerThread\s*\("),
    re.compile(r"\bnewSingleThreadContext\s*\("),
    re.compile(r"\bnewFixedThreadPoolContext\s*\("),
    re.compile(r"\bExecutors\.new\w+\s*\("),
    re.compile(r"(?<![\w.])thread\s*\("),
)


def _strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.DOTALL)
    return re.sub(r"(?<!:)//[^\n]*", "", text)


def _class_at(text: str, pos: int) -> str:
    last = "(top-level)"
    for m in _CLASS_DECL.finditer(text, 0, pos):
        last = m.group(1)
    return last


def iter_kt(src: Path):
    for f in sorted(src.rglob("*.kt")):
        if not (set(f.relative_to(src).parts[:-1]) & EXCLUDE_DIRS):
            yield f


def _is_size(name: str, value: int) -> bool:
    if value <= 0 or value > 10_000_000:
        return False
    if any(n in name for n in _SIZE_NOISE):
        return False
    return name.startswith("MAX_") or any(k in name for k in _SIZE_KW[1:])


def _classify(name: str, value: int, unit: str, cls: str, rel: str, out: dict, is_duration: bool = False):
    entry = {"name": name, "value": value, "unit": unit, "class": cls, "file": rel}
    if unit == "ms" and any(k in name for k in _TIMEOUT_KW):
        out["timeout_constants"].append({**entry, "hint": "op_timeout"})
    elif unit == "ms" and (any(k in name for k in _PERIOD_KW) or name.endswith("_MS")):
        out["period_constants"].append({**entry, "hint": "periodic_task"})
    elif unit == "count" and _is_size(name, value):
        out["size_constants"].append({**entry, "hint": "buffer_or_cache"})
    elif is_duration:  # `60.seconds` không có từ khóa: vẫn là một cửa sổ thời gian
        out["timeout_constants"].append({**entry, "hint": "duration_window"})


def _kv(args: str, key: str):
    m = re.search(rf"{key}\s*=\s*([\w.]+)", args)
    return m.group(1) if m else None


def scan_file(path: Path, out: dict):
    text = _strip_comments(path.read_text(encoding="utf-8", errors="replace"))
    rel = path.name
    seen_dur = set()

    for m in _DUR_CONST.finditer(text):
        name, val, unit = m.group(1), int(m.group(2).replace("_", "")), m.group(3)
        seen_dur.add(name)
        _classify(name, val * _DUR_MS[unit], "ms", _class_at(text, m.start()), rel, out, is_duration=True)

    for m in _NUM_CONST.finditer(text):
        name = m.group(1)
        if name in seen_dur:
            continue
        val = int(m.group(2).replace("_", ""))
        unit = "ms" if name.endswith(("_MS", "_MILLIS")) else "count"
        _classify(name, val, unit, _class_at(text, m.start()), rel, out)

    for m in _LARGE_COLLECTION.finditer(text):
        out["large_collections"].append({"type": m.group(2), "field": m.group(1),
                                         "class": _class_at(text, m.start()), "file": rel})

    for m in _SHARED_FLOW.finditer(text):
        a = m.group(2)
        cap = _kv(a, "extraBufferCapacity") or "0"
        out["flow_buffers"].append({
            "kind": "MutableSharedFlow", "field": m.group(1), "capacity": cap,
            "replay": _kv(a, "replay") or "0",
            "overflow": (_kv(a, "onBufferOverflow") or "SUSPEND").split(".")[-1],
            "class": _class_at(text, m.start()), "file": rel})
    for m in _CHANNEL.finditer(text):
        a = m.group(2).strip()
        cap = _kv(a, "capacity") or (a.split(",")[0].strip() if a and "=" not in a.split(",")[0] else "RENDEZVOUS")
        out["flow_buffers"].append({
            "kind": "Channel", "field": m.group(1), "capacity": cap.split(".")[-1],
            "overflow": (_kv(a, "onBufferOverflow") or "SUSPEND").split(".")[-1],
            "class": _class_at(text, m.start()), "file": rel})

    for pat in _BG_THREADS:
        out["_threads"] += len(pat.findall(text))


def main():
    parser = argparse.ArgumentParser(description="Trích gợi ý tài nguyên từ mã Kotlin (LiveApp)")
    parser.add_argument("--src", action="append", required=True,
                        help="Thư mục module Kotlin (lặp lại được), vd ../../src/matcher")
    args = parser.parse_args()

    out = {"period_constants": [], "timeout_constants": [], "size_constants": [],
           "large_collections": [], "flow_buffers": [], "_threads": 0}
    modules, n_files = [], 0
    for s in args.src:
        src = Path(s)
        if not src.is_dir():
            continue
        modules.append(src.name)
        for f in iter_kt(src):
            n_files += 1
            scan_file(f, out)

    if n_files == 0:
        print(json.dumps({"status": "no_source", "searched": [Path(s).as_posix() for s in args.src],
                          "message": "No .kt files found; estimate resources from the baseline table (ASSUMPTION)."},
                         indent=2, ensure_ascii=False))
        return

    threads = out.pop("_threads")
    result = {"status": "ok", "modules_scanned": modules, "total_background_threads": threads}
    result.update(out)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
