#!/usr/bin/env python3
"""
tools/get_dependency_graph.py - Extract the scenario dependency graph from a SWE.1 SRS file (LiveApp / LD).

Analyzes Input Data State (required states) and Output Data State (produced states) across
all usecases, builds a dependency graph, topologically sorts usecases (preserving SRS order
within ties), and outputs a processing plan for the scenario-components-mapping skill.
Edges come from (a) a MAIN scenario's Output state equal to another UC's MAIN Input state
(key AND value must match) and (b) UC IDs named in a scenario's "Dependency" field.

Usage (Windows: `py -3`; stdlib only, no network):
    py -3 -I tools/get_dependency_graph.py --file ../../docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md
    py -3 -I tools/get_dependency_graph.py --file <SRS.md> --output ../../docs/SWE.2/_work/dependency_graph.json
    py -3 -I tools/get_dependency_graph.py --file <SRS.md> --id-prefix LD_
    py -3 -I tools/get_dependency_graph.py --file <SRS.md> --feature 3.2
    py -3 -I tools/get_dependency_graph.py --file <SRS.md> --format table
    py -3 -I tools/get_dependency_graph.py --file <SRS.md> --list-only

--id-prefix: UC/scenario ID prefix (LiveApp: "LD_"). Auto-detected from the first "ID: ..." line when omitted.
--output   : conventional location of the saved result is ../../docs/SWE.2/_work/dependency_graph.json
             (nothing is written unless --output is given).

Expected SRS layout (SWE.1, see sample/docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md):
    ## 3.2 Guardian Alert                      (## 3.1 is skipped: condition definitions)
    ### 3.2.1 <Usecase title>
    ID: LD_LiveGuardian_UC_001<br>
    Description: ...
    | Field | Sub-field | Content |  with rows  | ID | | LD_..._SC_MAIN_001 |,
    | Input Data | State | ... |, | Output Data | State | ... |, | Dependency | | ... |

Output (JSON default):
    {
      "srs_file": "../../docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md",
      "total_usecases": N,
      "total_scenarios": M,
      "cycles_detected": [...],
      "dependency_graph": {"LD_LiveGuardian_UC_002": ["LD_LiveGuardian_UC_001"], ...},  // only UCs with deps

      "usecases_srs_order": [     // UCs in original SRS order
        {                         // -> skill builds USECASE_LIST + SCENARIO_LIST_SRS_ORDER
          "usecase_id": "LD_LiveGuardian_UC_001",
          "title": "Raise alert on forbidden phrase",
          "description": "The SW shall raise an alert within 300 ms ...",
          "feature": "Guardian Alert",
          "section": "3.2",
          "scenarios": [
            {"id": "LD_LiveGuardian_UC_001_SC_MAIN_001", "type": "MAIN"},
            ...
          ]
        },
        ...
      ],

      "processing_order": [       // UCs in dependency-sorted order (minimal - no dup fields)
        {                         // -> skill builds processing queue (SCENARIO_LIST)
          "usecase_id": "LD_LiveGuardian_UC_001",
          "scenarios": [
            {"id": "LD_LiveGuardian_UC_001_SC_MAIN_001", "type": "MAIN"},
            ...
          ]
        },
        ...
      ]
    }

Exit codes: 0 = success, 1 = error (message on stderr or in JSON error field)
"""

import argparse
import heapq
import json
import os
import re
import sys
from collections import defaultdict

# Force UTF-8 output on Windows consoles / pipes
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

TYPE_ORDER = {'MAIN': 0, 'ALTERNATE': 1, 'EDGE': 2, 'EXCEPTION': 3}

# State values that indicate "no constraint" — skip when building dependency edges
_SKIP_VALUES = {'any', 'unchanged', '-', '', 'not applicable', 'n/a'}

# _TERMINAL_FIELDS removed: flush_sc() is already triggered by the next scenario ID row,
# the next UC/feature heading, or the explicit end-of-file call — no sentinel fields needed.


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def extract_scenario_type(scenario_id: str) -> str:
    for t in ('MAIN', 'ALTERNATE', 'EDGE', 'EXCEPTION'):
        if f'SC_{t}' in scenario_id:
            return t
    return 'UNKNOWN'


def split_states(cell_text: str) -> list:
    """
    Split a table cell containing state=value pairs joined by <br>.
    Strips 'AND ' prefix and filters out Any/Unchanged entries.
    """
    parts = re.split(r'<br\s*/?>', cell_text, flags=re.IGNORECASE)
    result = []
    for p in parts:
        p = re.sub(r'^AND\s+', '', p.strip(), flags=re.IGNORECASE)
        p = p.strip().strip('*').strip()
        if p and p.lower() not in _SKIP_VALUES:
            result.append(p)
    return result


def state_kv(s: str) -> tuple:
    """
    Extract (normalized_key, normalized_value) from 'Key = Value'.
    e.g. 'Guardian cooldown = Active' -> ('guardian cooldown', 'active')
    Returns ('', '') for empty/invalid input.
    """
    if not s or not s.strip():
        return ('', '')
    if '=' in s:
        k, _, v = s.partition('=')
        nk = re.sub(r'\s+', ' ', k.strip()).lower()
        nv = re.sub(r'\s+', ' ', v.strip()).lower()
        return (nk, nv)
    nk = re.sub(r'\s+', ' ', s.strip()).lower()
    return (nk, '')


def parse_dep_field(dep_text: str) -> list:
    """
    Extract UC IDs from a Dependency field value.
    Returns a deduplicated list of parent UC ID strings.

    Handles formats:
      'None'
      'LD_LiveGuardian_UC_001_SC_MAIN_001 (Guardian cooldown = Active) — description'
      'LD_Teleprompter_UC_003_SC_ALTERNATE_001 or LD_Teleprompter_UC_003_SC_ALTERNATE_002 (State) — ...'

    SC-level IDs (containing _SC_) are mapped to their parent UC ID.
    Non-UC references (e.g. NFR IDs without _UC_) are filtered out silently.
    """
    if not dep_text or dep_text.strip().lower() in ('none', '', '-', 'n/a'):
        return []
    pattern = re.compile(
        r'\b([A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)*_UC_\d+(?:_SC_[A-Z]+_\d+)?)\b'
    )
    seen, result = set(), []
    for m in pattern.finditer(dep_text):
        raw = m.group(1)
        uc_m = re.match(r'(.+?_UC_\d+)(?:_SC_|$)', raw)
        if not uc_m:
            continue
        uc_id = uc_m.group(1)
        if uc_id not in seen:
            seen.add(uc_id)
            result.append(uc_id)
    return result


def _out(msg: str):
    """Error output to stderr."""
    print(msg, file=sys.stderr)


# ---------------------------------------------------------------------------
# SRS parsing
# ---------------------------------------------------------------------------

def _finalize_scenario(uc_map: dict, uc_id: str, sc_id: str,
                        sc_input: list, sc_output: list,
                        sc_dep_ucs: list = None):
    """
    Add scenario to its UC and accumulate state lists (deduplicated).

    Two sources of dependency information are merged:
    1. Explicit deps: UC IDs extracted from the Dependency field (all scenario types).
    2. State-matching deps: inferred from Input/Output Data State (MAIN scenarios only).
       MAIN-only avoids spurious cycles from ALT/EDGE/EXC scenarios that produce states
       as side-effects (e.g. an ALT that registers a device as a sub-step).
    """
    uc = uc_map.get(uc_id)
    if not uc or not sc_id:
        return

    sc_type = extract_scenario_type(sc_id)
    uc['scenarios'].append({
        'id': sc_id,
        'type': sc_type,
        'input_states': list(sc_input),
        'output_states': list(sc_output),
    })

    # Accumulate explicit dependency UC IDs (Dependency field) — all scenario types
    for dep_uid in (sc_dep_ucs or []):
        if dep_uid != uc_id and dep_uid not in uc['explicit_dep_ucs']:
            uc['explicit_dep_ucs'].append(dep_uid)

    # Only accumulate state-matching states from MAIN scenarios
    if sc_type != 'MAIN':
        return

    existing_req = {state_kv(s) for s in uc['required_states']}
    for s in sc_input:
        kv = state_kv(s)
        if kv[0] and kv[0] not in ('any', 'unchanged') and kv not in existing_req:
            uc['required_states'].append(s)
            existing_req.add(kv)

    existing_prod = {state_kv(s) for s in uc['produced_states']}
    for s in sc_output:
        kv = state_kv(s)
        if kv[0] and kv[0] not in ('any', 'unchanged') and kv not in existing_prod:
            uc['produced_states'].append(s)
            existing_prod.add(kv)


def detect_id_prefix(content: str) -> str:
    """
    Auto-detect the UC/scenario ID prefix from SRS content.

    Scans for the first line matching `ID: XXX_..._UC_NNN` and returns the
    leading alphabetic+underscore token up to and including the first `_`.
    Example: "LD_LiveGuardian_UC_001" -> "LD_"

    Returns empty string if no prefix can be detected (caller should use a
    generic pattern in that case).
    """
    for line in content.splitlines():
        s = line.strip()
        m = re.match(r'^ID:\s*([A-Za-z][A-Za-z0-9]*)_[A-Za-z]', s)
        if m:
            return m.group(1) + '_'
    return ''


def parse_srs(content: str, feature_filter: str = None,
              id_prefix: str = '') -> list:
    """
    Parse SRS markdown and return list of usecase dicts.

    Each usecase:
      {id, title, description, feature, section,
       scenarios: [{id, type, input_states, output_states}],
       required_states: [str],   # from Input Data State (non-Any)
       produced_states: [str]}   # from Output Data State (non-Unchanged)

    Dependency analysis uses (key, value) pairs from required/produced states.
    """
    usecases = []
    uc_map = {}

    current_feature = None
    current_feature_section = None
    pending_uc_title = None   # from ### heading, used when ID: line follows
    current_uc_id = None
    current_sc_id = None
    sc_input = []
    sc_output = []
    sc_dep_ucs = []

    def reset_sc():
        nonlocal current_sc_id, sc_input, sc_output, sc_dep_ucs
        current_sc_id = None
        sc_input = []
        sc_output = []
        sc_dep_ucs = []

    def flush_sc():
        if current_sc_id and current_uc_id:
            _finalize_scenario(uc_map, current_uc_id, current_sc_id,
                                sc_input, sc_output, sc_dep_ucs)
        reset_sc()

    # Build UC-ID regex from prefix. When prefix is empty, accept any leading
    # alphabetic token so the parser works with any project naming convention.
    if id_prefix:
        _uc_id_pat = re.escape(id_prefix) + r'[A-Za-z0-9_]+?'
    else:
        _uc_id_pat = r'[A-Za-z][A-Za-z0-9_]+?'
    _uc_id_re = re.compile(
        r'^ID:\s*(' + _uc_id_pat + r')(?:\s*<br\s*/?>|$)'
    )

    lines = content.splitlines()
    for line in lines:
        s = line.strip()
        if not s:
            continue

        # ── ## 3.X Feature heading ──────────────────────────────────────────
        m = re.match(r'^## (3\.\d+[a-z]?)\s+(.+)', s)
        if m:
            sec = m.group(1)
            flush_sc()
            current_uc_id = None
            pending_uc_title = None
            # Skip 3.1 / 3.1a (condition definitions)
            if re.match(r'^3\.1[a-z]?$', sec):
                current_feature = None
                current_feature_section = None
            else:
                current_feature_section = sec
                current_feature = m.group(2).strip()
            continue

        # ── ### 3.X.Y Usecase heading ───────────────────────────────────────
        m = re.match(r'^### (3\.\d+\.\d+)\s+(.+)', s)
        if m and current_feature:
            flush_sc()
            pending_uc_title = m.group(2).strip()
            # Do NOT reset current_uc_id here — wait for ID: line
            continue

        # ── ID: <PREFIX>..._UC_NNN<br>  (outside table — usecase ID line) ───
        m = _uc_id_re.match(s)
        if m and current_feature:
            uc_id = m.group(1).strip()
            if '_UC_' in uc_id and '_SC_' not in uc_id:
                flush_sc()
                # Apply feature filter
                if feature_filter and current_feature_section:
                    if not current_feature_section.startswith(feature_filter):
                        current_uc_id = None
                        continue

                uc = {
                    'id': uc_id,
                    'title': pending_uc_title or '',
                    'description': '',
                    'feature': current_feature,
                    'section': current_feature_section or '',
                    'scenarios': [],
                    'required_states': [],
                    'produced_states': [],
                    'explicit_dep_ucs': [],
                }
                usecases.append(uc)
                uc_map[uc_id] = uc
                current_uc_id = uc_id
                pending_uc_title = None
            continue

        # ── Description: ...  (outside table — usecase description line) ────
        m = re.match(r'^Description:\s*(.+)', s)
        if m and current_uc_id and uc_map.get(current_uc_id, {}).get('description') == '':
            uc_map[current_uc_id]['description'] = m.group(1).strip()
            continue

        # ── Table rows ──────────────────────────────────────────────────────
        if not s.startswith('|') or not current_uc_id:
            continue

        cells = [c.strip() for c in s.split('|')]
        if len(cells) < 4:
            continue

        field = cells[1]
        subfield = cells[2] if len(cells) > 2 else ''
        content_val = cells[3] if len(cells) > 3 else ''

        # Skip table separator and header rows
        if field in ('---', 'Field', ''):
            continue

        # Scenario ID row in table
        if field == 'ID' and subfield == '' and '_SC_' in content_val:
            flush_sc()
            current_sc_id = content_val.strip()
            continue

        if not current_sc_id:
            continue

        # Input Data State
        if field == 'Input Data' and subfield == 'State':
            sc_input = split_states(content_val)

        # Output Data State
        elif field == 'Output Data' and subfield == 'State':
            sc_output = split_states(content_val)

        # Dependency field — extract explicit UC-level dependencies
        elif field == 'Dependency':
            sc_dep_ucs = parse_dep_field(content_val)

    # Finalize last scenario (if file ends without terminal field)
    flush_sc()

    return usecases


# ---------------------------------------------------------------------------
# Dependency graph
# ---------------------------------------------------------------------------

def build_dependency_graph(usecases: list) -> dict:
    """
    dep_graph[B] = {A, ...}  means UC_A must be processed before UC_B.

    Dependency rule: if UC_A's Output Data State produces (key, value) X
    and UC_B's Input Data State requires the same (key, value) X,
    then UC_B depends on UC_A.

    Matching uses normalized (key, value) pairs — both key AND value must match
    to avoid spurious dependencies from shared state keys with different values.
    """
    dep_graph = {uc['id']: set() for uc in usecases}

    # Index: (key, value) → [uc_ids that produce this state]
    produced_by = defaultdict(list)
    for uc in usecases:
        for s in uc['produced_states']:
            kv = state_kv(s)
            if kv[0] and kv[1] and kv[0] not in ('any', 'unchanged'):
                produced_by[kv].append(uc['id'])

    # For each UC, find which UCs produce its required (key, value) states
    for uc in usecases:
        for s in uc['required_states']:
            kv = state_kv(s)
            if not kv[0] or kv[0] in ('any', 'unchanged'):
                continue
            for producer_id in produced_by.get(kv, []):
                if producer_id != uc['id']:
                    dep_graph[uc['id']].add(producer_id)

    # Merge explicit deps from the Dependency field (all scenario types)
    for uc in usecases:
        for dep_uid in uc.get('explicit_dep_ucs', []):
            if dep_uid in dep_graph and dep_uid != uc['id']:
                dep_graph[uc['id']].add(dep_uid)

    return dep_graph


# ---------------------------------------------------------------------------
# Topological sort (Kahn's + min-heap for SRS-order stability)
# ---------------------------------------------------------------------------

def topological_sort(usecases: list, dep_graph: dict) -> list:
    """
    Returns list of UC IDs in dependency-sorted order.
    Within the same topological level, preserves original SRS order.
    Cycles are broken by appending remaining nodes in SRS order.
    """
    uc_ids = [uc['id'] for uc in usecases]
    srs_pos = {uid: i for i, uid in enumerate(uc_ids)}
    valid_ids = set(uc_ids)

    # Build adjacency list: adj[A] = [B, C] means B and C depend on A
    in_degree = {uid: 0 for uid in uc_ids}
    adj = defaultdict(list)
    for uid, prereqs in dep_graph.items():
        if uid not in valid_ids:
            continue
        for prereq in prereqs:
            if prereq in valid_ids:
                adj[prereq].append(uid)
                in_degree[uid] += 1

    # Min-heap of (srs_position, uc_id) for tie-breaking
    heap = []
    for uid in uc_ids:
        if in_degree.get(uid, 0) == 0:
            heapq.heappush(heap, (srs_pos[uid], uid))

    result = []
    processed = set()
    while heap:
        _, uid = heapq.heappop(heap)
        if uid in processed:
            continue
        result.append(uid)
        processed.add(uid)
        for neighbor in adj[uid]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0 and neighbor not in processed:
                heapq.heappush(heap, (srs_pos.get(neighbor, 9999), neighbor))

    # Append remaining (cyclic or otherwise unprocessed) in SRS order
    for uid in uc_ids:
        if uid not in processed:
            result.append(uid)
            processed.add(uid)

    return result


# ---------------------------------------------------------------------------
# Cycle detection
# ---------------------------------------------------------------------------

def detect_cycles(dep_graph: dict, valid_ids: set) -> list:
    """
    Returns list of cycle paths (each path is a list of UC IDs forming the cycle).
    Uses DFS with coloring (white=0, gray=1, black=2).
    """
    cycles = []
    color = {uid: 0 for uid in valid_ids}

    def dfs(uid, path):
        color[uid] = 1
        path.append(uid)
        for prereq in dep_graph.get(uid, set()):
            if prereq not in valid_ids:
                continue
            if color.get(prereq) == 1:
                # Found back-edge: cycle
                idx = path.index(prereq) if prereq in path else 0
                cycles.append(path[idx:] + [prereq])
            elif color.get(prereq, 0) == 0:
                dfs(prereq, path)
        path.pop()
        color[uid] = 2

    for uid in list(valid_ids):
        if color.get(uid, 0) == 0:
            dfs(uid, [])

    return cycles


# ---------------------------------------------------------------------------
# Build structured output
# ---------------------------------------------------------------------------

def build_srs_order(usecases: list) -> list:
    """
    Build the usecases_srs_order list — UCs in original SRS order with full metadata.

    Used by scenario-components-mapping skill to build:
    - USECASE_LIST  (id, title, description, feature, section)
    - SCENARIO_LIST_SRS_ORDER  (all scenarios in SRS order, MAIN→ALT→EDGE→EXC within each UC)

    Scenarios within each UC are sorted MAIN → ALTERNATE → EDGE → EXCEPTION so that
    the MAIN scenario always appears first (reference baseline) regardless of SRS order.
    """
    result = []
    for uc in usecases:
        sorted_scs = sorted(
            uc['scenarios'],
            key=lambda s: TYPE_ORDER.get(s['type'], 9)
        )
        result.append({
            'usecase_id': uc['id'],
            'title': uc['title'],
            'description': uc['description'],
            'feature': uc['feature'],
            'section': uc['section'],
            'scenarios': [
                {'id': s['id'], 'type': s['type']}
                for s in sorted_scs
            ],
        })
    return result


def build_processing_order(usecases: list, sorted_ids: list) -> list:
    """
    Build the processing_order list from topologically sorted UC IDs.

    Minimal structure — only what the skill needs to build SCENARIO_LIST:
      [{usecase_id, scenarios: [{id, type}]}]

    title/description/feature/section are omitted (already in usecases_srs_order).
    depends_on is omitted (already in dependency_graph).
    Scenario order/reference fields are omitted (derivable from type ordering).
    Within each UC, scenarios are ordered: MAIN → ALTERNATE → EDGE → EXCEPTION.
    """
    uc_map = {uc['id']: uc for uc in usecases}
    processing_order = []

    for uid in sorted_ids:
        uc = uc_map.get(uid)
        if not uc:
            continue

        sorted_scs = sorted(
            uc['scenarios'],
            key=lambda s: TYPE_ORDER.get(s['type'], 9)
        )

        processing_order.append({
            'usecase_id': uid,
            'scenarios': [{'id': s['id'], 'type': s['type']} for s in sorted_scs],
        })

    return processing_order


# ---------------------------------------------------------------------------
# Human-readable table output
# ---------------------------------------------------------------------------

def format_table(processing_order: list, dep_graph_json: dict,
                 total_scenarios: int, cycles: list) -> str:
    col_id = 58
    col_type = 10
    sc_counter = 0

    lines = [
        'Processing Plan (dependency-ordered):',
        '━' * 90,
        f' {"#":>3}  {"Scenario ID":<{col_id}}  {"Type":<{col_type}}  Dependency',
        '─' * 3 + '  ' + '─' * col_id + '  ' + '─' * col_type + '  ' + '─' * 35,
    ]

    for entry in processing_order:
        uid = entry['usecase_id']
        deps = dep_graph_json.get(uid, [])
        for sc in entry['scenarios']:
            sc_counter += 1
            if sc['type'] == 'MAIN':
                if deps:
                    dep_note = 'requires: ' + ', '.join(deps[:2])
                    if len(deps) > 2:
                        dep_note += f' (+{len(deps) - 2} more)'
                else:
                    dep_note = '— (no dependency)'
            else:
                dep_note = '← MAIN (same UC)'

            lines.append(
                f' {sc_counter:>3}  {sc["id"]:<{col_id}}  {sc["type"]:<{col_type}}  {dep_note}'
            )

    # Dependency notes
    dep_notes = []
    for entry in processing_order:
        uid = entry['usecase_id']
        deps = dep_graph_json.get(uid, [])
        if deps:
            dep_notes.append(f'  • {uid}: depends on → {", ".join(deps)}')
    if dep_notes:
        lines += ['', 'Dependency notes:']
        lines += dep_notes

    # Cycle warnings
    if cycles:
        lines += ['', f'⚠ {len(cycles)} cycle(s) detected — broken at most-general UC:']
        for c in cycles:
            lines.append(f'  cycle: {" → ".join(c)}')

    lines.append(
        f'\nTotal: {total_scenarios} scenarios across {len(processing_order)} usecases'
    )
    return '\n'.join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description='Extract scenario dependency graph from SWE.1 SRS file.'
    )
    parser.add_argument('--file', required=True,
                        help='Path to SRS .md file')
    parser.add_argument('--id-prefix', default=None,
                        help='UC/scenario ID prefix (LiveApp: "LD_"). '
                             'Auto-detected from file content when omitted.')
    parser.add_argument('--feature', default=None,
                        help='Filter to one feature section (e.g. "3.2")')
    parser.add_argument('--format', choices=['json', 'table'], default='json',
                        help='Output format: json (default) or table (human-readable)')
    parser.add_argument('--output', default=None,
                        help='Save JSON result to this file path (in addition to stdout); '
                             'convention: ../../docs/SWE.2/_work/dependency_graph.json')
    parser.add_argument('--list-only', action='store_true',
                        help='List UCs and scenario IDs without dependency analysis')
    args = parser.parse_args()

    # ── Read file ────────────────────────────────────────────────────────────
    try:
        with open(args.file, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(json.dumps({'error': f'File not found: {args.file}'}), flush=True)
        sys.exit(1)
    except Exception as e:
        print(json.dumps({'error': str(e)}), flush=True)
        sys.exit(1)

    # ── Resolve ID prefix ────────────────────────────────────────────────────
    id_prefix = args.id_prefix or detect_id_prefix(content)
    print(f'[get_dependency_graph] Using ID prefix: {id_prefix!r}', file=sys.stderr)

    # ── Parse SRS ────────────────────────────────────────────────────────────
    usecases = parse_srs(content, args.feature, id_prefix=id_prefix)

    if not usecases:
        print(json.dumps({
            'error': 'No usecases found. '
                     'Check that the file contains SRS content in expected format '
                     f'(## 3.X sections with ID: {id_prefix or "<PREFIX>"}..._UC_NNN lines).'
        }), flush=True)
        sys.exit(1)

    total_sc = sum(len(uc['scenarios']) for uc in usecases)

    # ── List-only mode ───────────────────────────────────────────────────────
    if args.list_only:
        out = {
            'total_usecases': len(usecases),
            'total_scenarios': total_sc,
            'usecases': [
                {
                    'id': uc['id'],
                    'title': uc['title'],
                    'feature': uc['feature'],
                    'section': uc['section'],
                    'scenario_count': len(uc['scenarios']),
                    'scenario_ids': [s['id'] for s in uc['scenarios']],
                }
                for uc in usecases
            ],
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    # ── Dependency analysis ──────────────────────────────────────────────────
    dep_graph = build_dependency_graph(usecases)
    valid_ids = {uc['id'] for uc in usecases}
    cycles = detect_cycles(dep_graph, valid_ids)
    sorted_ids = topological_sort(usecases, dep_graph)
    srs_order = build_srs_order(usecases)
    processing_order = build_processing_order(usecases, sorted_ids)

    # Serialize sets to sorted lists (only UCs that have dependencies)
    dep_graph_json = {k: sorted(v) for k, v in dep_graph.items() if v}

    # ── Build JSON result ─────────────────────────────────────────────────────
    result = {
        'srs_file': args.file,
        'total_usecases': len(usecases),
        'total_scenarios': total_sc,
        'cycles_detected': [list(c) for c in cycles],
        # Only UCs with cross-UC deps — skill stores as DEPENDENCY_GRAPH
        'dependency_graph': dep_graph_json,
        # UCs in original SRS order — skill builds USECASE_LIST + SCENARIO_LIST_SRS_ORDER
        'usecases_srs_order': srs_order,
        # UCs in dependency-sorted order — skill builds processing queue (SCENARIO_LIST)
        # Minimal: {usecase_id, scenarios:[{id,type}]} — no dup fields from usecases_srs_order
        'processing_order': processing_order,
    }
    result_json = json.dumps(result, ensure_ascii=False, indent=2)

    # ── Save JSON to file (--output) ──────────────────────────────────────────
    if args.output:
        if os.path.dirname(args.output):
            os.makedirs(os.path.dirname(args.output), exist_ok=True)
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(result_json)
        # Print summary to stderr so stdout stays clean for piping
        print(f'[get_dependency_graph] Saved to {args.output}  '
              f'({len(usecases)} UCs, {total_sc} scenarios, '
              f'{len(dep_graph_json)} cross-UC deps, '
              f'{len(cycles)} cycles)',
              file=sys.stderr)

    # ── Table output ─────────────────────────────────────────────────────────
    if args.format == 'table':
        print(format_table(processing_order, dep_graph_json, total_sc, cycles))
        return

    # ── JSON output ──────────────────────────────────────────────────────────
    print(result_json)


if __name__ == '__main__':
    main()
