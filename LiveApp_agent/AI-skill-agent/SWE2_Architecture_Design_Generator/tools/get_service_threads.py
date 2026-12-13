#!/usr/bin/env python3
"""
tools/get_service_threads.py — Trích mô hình luồng (thread model) từ mã nguồn Kotlin của LiveApp.

Quét file `*.kt` trong các thư mục --src và trích:
  • Dispatcher/coroutine: Dispatchers.Main/Default/IO/Unconfined (withContext, flowOn, launch,
    CoroutineScope(...)), `limitedParallelism(n)` (luồng "confined"), scope (viewModelScope,
    lifecycleScope, CoroutineScope(, MainScope(), GlobalScope)
  • Luồng riêng: HandlerThread, newSingleThreadContext / newFixedThreadPoolContext,
    kotlin.concurrent.thread { }, Thread(...)
  • Executor: Executors.new*, ExecutorService, ScheduledExecutorService, .asCoroutineDispatcher()
  • Service (kèm foregroundServiceType): lớp kế thừa Service/LifecycleService/MediaSessionService
  • Callback framework: RecognitionListener, OnAudioFocusChangeListener, NetworkCallback,
    MediaSession.Callback, PurchasesUpdatedListener, BroadcastReceiver

Claude đọc JSON này thay cho mã thô (tiết kiệm token) khi viết SAD 3.3 Concurrency Model.
Không cần mạng. Không có `.kt` -> status "no_source" (không phải lỗi).

Usage:
    py -3 -I tools/get_service_threads.py --src ../../src/matcher
    py -3 -I tools/get_service_threads.py --src ../../src/asr --src ../../src/live-engine

Output (JSON, UTF-8):
    {
      "status": "ok",                       // "ok" | "no_source"
      "modules_scanned": ["asr"],
      "thread_count": 2,                    // threads + executors + confined (limitedParallelism) contexts
      "threads": [                          // luồng riêng
        {"name": "audio-capture", "type": "HandlerThread", "owner_class": "AudioCapture",
         "file": "AudioCapture.kt", "line": 21}
      ],
      "confined_contexts": [                // Dispatchers.X.limitedParallelism(n) — dùng cho Matcher thread
        {"base": "Default", "parallelism": 1, "owner_class": "GuardianEngine", "file": "...", "line": 12}
      ],
      "dispatchers": [                      // gộp theo (class, dispatcher)
        {"class": "DictionaryStore", "dispatcher": "IO", "uses": ["withContext", "flowOn"], "file": "...", "count": 3}
      ],
      "scopes": [{"kind": "viewModelScope", "owner_class": "LiveViewModel", "file": "...", "line": 40}],
      "service_stubs": [{"class": "LiveSessionService", "base": "LifecycleService",
                         "foreground_type": "microphone", "file": "...", "line": 8}],
      "callback_stubs": [{"class": "SpeechRecognizerAdapter", "interface": "RecognitionListener",
                          "note": "callback delivered on Main", "file": "...", "line": 30}],
      "executors": [{"type": "Executors.newSingleThreadExecutor", "owner_class": "...", "file": "...", "line": 5}],
      "warnings": ["GlobalScope used in X (leaks beyond lifecycle)"]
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
_STRING_CONST = re.compile(r'\bconst\s+val\s+(\w+)\s*(?::\s*String)?\s*=\s*"([^"]+)"')

_HT_LITERAL = re.compile(r'\bHandlerThread\s*\(\s*"([^"]+)"')
_HT_CONST = re.compile(r"\bHandlerThread\s*\(\s*([A-Z][A-Z0-9_]+)\s*[,)]")
_CTX_SINGLE = re.compile(r'\bnewSingleThreadContext\s*\(\s*"([^"]+)"')
_CTX_FIXED = re.compile(r'\bnewFixedThreadPoolContext\s*\(\s*(\d+)\s*,\s*"([^"]+)"')
_THREAD_FN = re.compile(r'\bthread\s*\((?:[^)]*?name\s*=\s*"([^"]+)")?')
_THREAD_CLS = re.compile(r"\bThread\s*[({]")
_EXECUTOR = re.compile(r"\b(Executors\.new\w+|ScheduledExecutorService|ThreadPoolExecutor|ExecutorService)\b")
_LIMITED = re.compile(r"Dispatchers\.(Main|Default|IO|Unconfined)\s*\.limitedParallelism\s*\(\s*(\d+)")
_DISPATCHER_USE = re.compile(
    r"(withContext|flowOn|launch|async|CoroutineScope|produceIn|runBlocking)\s*\(\s*(?:\w+\s*\+\s*)?"
    r"Dispatchers\.(Main(?:\.immediate)?|Default|IO|Unconfined)"
)
_SCOPE = re.compile(r"\b(viewModelScope|lifecycleScope|GlobalScope|MainScope\s*\(|CoroutineScope\s*\()")
_SERVICE_DECL = re.compile(
    r"class\s+(\w+)\b[^{=]*?:\s*[^{]*?\b(Service|LifecycleService|MediaSessionService|JobService)\s*\("
)
_FG_TYPE = re.compile(r"FOREGROUND_SERVICE_TYPE_([A-Z_]+)")
_CALLBACKS = {
    "RecognitionListener": "callback delivered on Main (SpeechRecognizer is main-thread bound)",
    "OnAudioFocusChangeListener": "callback delivered on the Looper it was registered with (default Main)",
    "NetworkCallback": "callback delivered on a ConnectivityManager thread; hop before touching state",
    "MediaSession.Callback": "callback delivered on Main unless a Handler is supplied",
    "PurchasesUpdatedListener": "callback delivered on Main; hop to IO before verifying",
    "BroadcastReceiver": "onReceive runs on Main",
}


def _strip_comments(text: str) -> str:
    """Bỏ comment và dòng import/package (giữ nguyên số dòng)."""
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.DOTALL)
    text = re.sub(r"(?<!:)//[^\n]*", "", text)
    return re.sub(r"^[ \t]*(?:import|package)\b[^\n]*", "", text, flags=re.MULTILINE)


def _line(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def _class_at(text: str, pos: int) -> str:
    last = "(top-level)"
    for m in _CLASS_DECL.finditer(text, 0, pos):
        last = m.group(1)
    return last


def iter_kt(src: Path):
    for f in sorted(src.rglob("*.kt")):
        if not (set(f.relative_to(src).parts[:-1]) & EXCLUDE_DIRS):
            yield f


def scan_file(path: Path, rel: str, out: dict, consts: dict):
    text = _strip_comments(path.read_text(encoding="utf-8", errors="replace"))
    consts.update({m.group(1): m.group(2) for m in _STRING_CONST.finditer(text)})

    def owner(pos):
        return _class_at(text, pos)

    for m in _HT_LITERAL.finditer(text):
        out["threads"].append({"name": m.group(1), "type": "HandlerThread", "owner_class": owner(m.start()),
                               "file": rel, "line": _line(text, m.start())})
    for m in _HT_CONST.finditer(text):
        out["threads"].append({"name": consts.get(m.group(1), m.group(1)), "type": "HandlerThread",
                               "owner_class": owner(m.start()), "file": rel, "line": _line(text, m.start())})
    for m in _CTX_SINGLE.finditer(text):
        out["threads"].append({"name": m.group(1), "type": "newSingleThreadContext", "owner_class": owner(m.start()),
                               "file": rel, "line": _line(text, m.start())})
    for m in _CTX_FIXED.finditer(text):
        out["threads"].append({"name": m.group(2), "type": f"newFixedThreadPoolContext({m.group(1)})",
                               "owner_class": owner(m.start()), "file": rel, "line": _line(text, m.start())})
    for m in _THREAD_FN.finditer(text):
        out["threads"].append({"name": m.group(1) or "(unnamed)", "type": "kotlin.concurrent.thread",
                               "owner_class": owner(m.start()), "file": rel, "line": _line(text, m.start())})
    for m in _THREAD_CLS.finditer(text):
        if text[max(0, m.start() - 1):m.start()] == ".":
            continue
        out["threads"].append({"name": "(unnamed)", "type": "Thread", "owner_class": owner(m.start()),
                               "file": rel, "line": _line(text, m.start())})
    for m in _EXECUTOR.finditer(text):
        out["executors"].append({"type": m.group(1), "owner_class": owner(m.start()),
                                 "file": rel, "line": _line(text, m.start())})
    for m in _LIMITED.finditer(text):
        out["confined_contexts"].append({"base": m.group(1), "parallelism": int(m.group(2)),
                                         "owner_class": owner(m.start()), "file": rel, "line": _line(text, m.start())})

    agg = {}
    for m in _DISPATCHER_USE.finditer(text):
        key = (owner(m.start()), m.group(2).replace(".immediate", ""))
        e = agg.setdefault(key, {"class": key[0], "dispatcher": key[1], "uses": [], "file": rel, "count": 0})
        if m.group(1) not in e["uses"]:
            e["uses"].append(m.group(1))
        e["count"] += 1
    out["dispatchers"].extend(agg.values())

    for m in _SCOPE.finditer(text):
        kind = m.group(1).rstrip(" (") + ("(" if m.group(1).endswith("(") else "")
        out["scopes"].append({"kind": kind, "owner_class": owner(m.start()), "file": rel,
                              "line": _line(text, m.start())})
        if m.group(1) == "GlobalScope":
            out["warnings"].append(f"GlobalScope used in {owner(m.start())} ({rel}) — outlives its lifecycle")

    for m in _SERVICE_DECL.finditer(text):
        types = sorted(set(t.lower() for t in _FG_TYPE.findall(text)))
        out["service_stubs"].append({"class": m.group(1), "base": m.group(2),
                                     "foreground_type": "|".join(types) if types else None,
                                     "file": rel, "line": _line(text, m.start())})

    seen_cb = set()
    for iface, note in _CALLBACKS.items():
        pat = re.compile(
            rf"\bclass\s+(\w+)\b[^{{]*?:[^{{]*?\b{re.escape(iface)}\b|\bobject\s*:\s*[^{{]*?\b{re.escape(iface)}\b"
        )
        for m in pat.finditer(text):
            cls = m.group(1) or owner(m.start())
            if (cls, iface) in seen_cb:
                continue
            seen_cb.add((cls, iface))
            out["callback_stubs"].append({"class": cls, "interface": iface, "note": note,
                                          "file": rel, "line": _line(text, m.start())})


def main():
    parser = argparse.ArgumentParser(description="Trích mô hình luồng từ mã Kotlin (LiveApp)")
    parser.add_argument("--src", action="append", required=True,
                        help="Thư mục module Kotlin (lặp lại được), vd ../../src/matcher")
    args = parser.parse_args()

    out = {"threads": [], "confined_contexts": [], "dispatchers": [], "scopes": [],
           "service_stubs": [], "callback_stubs": [], "executors": [], "warnings": []}
    modules, consts, n_files = [], {}, 0
    for s in args.src:
        src = Path(s)
        if not src.is_dir():
            continue
        modules.append(src.name)
        for f in iter_kt(src):
            n_files += 1
            scan_file(f, f.name, out, consts)

    if n_files == 0:
        print(json.dumps({"status": "no_source", "searched": [Path(s).as_posix() for s in args.src],
                          "message": "No .kt files found; derive the thread model from SAD 2.3/3.1 (ASSUMPTION)."},
                         indent=2, ensure_ascii=False))
        return

    result = {"status": "ok", "modules_scanned": modules,
              "thread_count": len(out["threads"]) + len(out["executors"]) + len(out["confined_contexts"])}
    result.update(out)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
