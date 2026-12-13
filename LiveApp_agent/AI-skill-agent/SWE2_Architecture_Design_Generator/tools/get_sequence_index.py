#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/get_sequence_index.py - compact index of all sequences of a SAD (SWE.2).

Default mode `text` (DIAGRAM_MODE=text): reads the T-SEQ blocks ("#### Sequence: <SEQ_ID> ...")
and the "<!-- SEQUENCE: <SEQ_ID> -->" placeholders of the SAD and prints one JSON object, so an agent
can look up an existing sequence (e.g. to `ref [SEQ_ID]` an INIT sequence, to find which
state a sequence produces, or to see which sequences are still pending) without reading the SAD.

Usage (Windows: `py -3`; -I = isolated mode):
  py -3 -I tools/get_sequence_index.py --sad ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md
  py -3 -I tools/get_sequence_index.py --sad <SAD.md> --id LD_LiveGuardian_INIT_SQ_001
  py -3 -I tools/get_sequence_index.py --sad <SAD.md> --type MAIN --pending-only

  [DORMANT: DIAGRAM_MODE=puml] generic scan of .puml files (participants, == dividers ==, Class.method labels):
  py -3 -I tools/get_sequence_index.py --mode puml --output-dir <dir> [--sad <SAD.md>]

Output (text mode):
  {"mode":"text","sad":"...","sequences":[{
     "id", "type" (INIT|EXIT|MAIN|ALTERNATE|EDGE|EXCEPTION|UNKNOWN), "scenario", "title", "line",
     "in_sad": true, "pending": false, "matrix": true, "sad_section",
     "participants": [names], "steps": ["2. User -> SpeechRecognizer: speak ..."],   # top-level rows
     "interfaces": ["Class.method", ...],
     "provides": {"subscriptions": [...Flow collectors set up...], "emissions": [...Flow emissions...],
                  "register_callbacks": [...], "output_states": ["GuardianEngine: Cooldown active"],
                  "threads": ["Dispatchers.IO", ...]},
     "requires": {"input_states": ["GuardianEngine: Armed"], "system_state": "..."},
     "refs": ["LD_LiveGuardian_INIT_SQ_001"] }]}
Sorted: INIT, EXIT, MAIN, ALTERNATE, EDGE, EXCEPTION, UNKNOWN, then by ID.
Exit code: 0 ok, 2 usage / file error.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sad_text_lib as L  # noqa: E402

TYPE_ORDER = {'INIT': 0, 'EXIT': 1, 'MAIN': 2, 'ALTERNATE': 3, 'EDGE': 4, 'EXCEPTION': 5, 'UNKNOWN': 6}
MSG_RE = re.compile(r'^(?:suspend\s+)?([A-Za-z_]\w*)\.([A-Za-z_]\w*)\s*\((.*)\)\s*$')
REGISTER_RE = re.compile(r'^(register\w*|add\w*(?:Listener|Callback|Observer)|set\w*(?:Listener|Callback)|subscribe\w*|observe\w*)$')
FLOW_RE = re.compile(r'\b(?:Flow|SharedFlow|StateFlow|Channel|MutableStateFlow|MutableSharedFlow)<')


def _uniq(seq):
    out = []
    for x in seq:
        if x not in out:
            out.append(x)
    return out


def entry_from_block(blk, model):
    steps, interfaces, subs, emits, regs, outs, threads, refs = [], [], [], [], [], [], [], []
    for r in blk.rows:
        if len(r.cells) != 8:
            continue
        frag = r.frag.strip()
        rm = re.match(r'^ref\s*\[\s*([^\]\s]+)\s*\]', frag)
        if rm:
            refs.append(rm.group(1))
        if not r.fragment_only:
            if re.match(r'^\d+$', r.n):
                steps.append('%s. %s -> %s: %s' % (r.n, r.frm, r.to, r.msg))
            m = MSG_RE.match(r.msg.strip())
            kind = r.kind.strip()
            if m and kind in ('sync', 'async', 'create') and r.frm not in L.ACTORS and r.to not in L.ACTORS:
                key = '%s.%s' % (m.group(1), m.group(2))
                interfaces.append(key)
                entries = model.registry.get((m.group(1), m.group(2)), [])
                decl_ret = entries[0].sig['ret'] if entries else None
                # a call whose 2.4 return type is a Flow = collector/subscription set-up (sync);
                # an async row of such an interface = one emission on that Flow
                is_flow = bool(FLOW_RE.search(L.norm_type(decl_ret or ''))) or bool(FLOW_RE.search(L.norm_type(r.args)))
                if is_flow:
                    (subs if kind == 'sync' else emits).append(key)
                if REGISTER_RE.match(m.group(2)):
                    regs.append(key)
        note = r.note
        for tm in re.finditer(r'thread\s*=\s*([\w.]+)', note):
            threads.append(tm.group(1))
        i = note.find('Output:')
        if i >= 0:
            for part in note[i + len('Output:'):].split(';'):
                om = re.match(r'^\s*([A-Za-z_]\w*)\s*=\s*(.+?)\s*$', part)
                if om and om.group(1) not in ('thread', 'Trigger'):
                    outs.append('%s: %s' % (om.group(1), om.group(2)))
    return {
        'id': blk.id,
        'type': L.block_type(blk),
        'scenario': blk.scenario,
        'title': blk.title,
        'line': blk.line,
        'in_sad': True,
        'pending': False,
        'matrix': blk.scenario in model.scenario_ids,
        'sad_section': blk.section,
        'participants': blk.participant_names,
        'steps': steps,
        'interfaces': _uniq(interfaces),
        'provides': {
            'subscriptions': _uniq(subs),
            'emissions': _uniq(emits),
            'register_callbacks': _uniq(regs),
            'output_states': _uniq(outs),
            'threads': sorted(set(threads)),
        },
        'requires': {
            'input_states': ['%s: %s' % (c, s) if s else c for c, s in blk.input_states],
            'system_state': blk.system_state or '',
        },
        'refs': _uniq(refs),
    }


def entry_from_marker(seq_id, info, model):
    return {
        'id': seq_id,
        'type': info['type'] if info['type'] != 'UNKNOWN' else L.infer_type(seq_id + ' ' + info['scenario']),
        'scenario': info['scenario'],
        'title': '',
        'line': info['line'],
        'in_sad': True,
        'pending': True,
        'matrix': info['scenario'] in model.scenario_ids,
        'sad_section': info['section'],
        'participants': [],
        'steps': [],
        'interfaces': [],
        'provides': {'subscriptions': [], 'emissions': [], 'register_callbacks': [],
                     'output_states': [], 'threads': []},
        'requires': {'input_states': [], 'system_state': ''},
        'refs': [],
    }


def build_text_index(sad_path):
    model = L.parse_sad(sad_path)
    seqs = [entry_from_block(b, model) for b in model.blocks]
    have = {s['id'] for s in seqs}
    for sid, info in model.seq_markers.items():
        if sid not in have:
            seqs.append(entry_from_marker(sid, info, model))
    seqs.sort(key=lambda s: (TYPE_ORDER.get(s['type'], 6), s['id']))
    return seqs


# ---------------------------------------------------------------------------
# [DORMANT: DIAGRAM_MODE=puml] generic .puml scan
# ---------------------------------------------------------------------------

def analyze_puml(path):
    try:
        with open(path, encoding='utf-8') as f:
            content = f.read()
    except OSError:
        return None
    idm = re.search(r'@startuml\s+(\w+)', content)
    if not idm or not re.search(r'\b(?:participant|actor|boundary|control|entity|database)\s', content):
        return None
    tm = re.search(r'^title\s+(.+)$', content, re.M)
    parts = re.findall(r'participant\s+"([^"]+)"\s+as\s+(\w+)', content)
    steps = [m.group(1).strip() for m in re.finditer(r'^==\s*(.+?)\s*==\s*$', content, re.M)
             if m.group(1).strip().lower() != 'input states']
    ifaces = []
    for cls, meth in re.findall(r'(?<![\w.])([A-Z]\w*)\.([a-zA-Z_]\w*)\s*\(', content.replace('\\n', ' ')):
        ifaces.append('%s.%s' % (cls, meth))
    return {'id': idm.group(1), 'title': tm.group(1).strip() if tm else '',
            'participants': ['%s (%s)' % p for p in parts], 'steps': steps, 'interfaces': _uniq(ifaces)}


def build_puml_index(output_dir, sad_path):
    ids_in_sad = {}
    if sad_path and os.path.isfile(sad_path):
        ids_in_sad = L.parse_sad(sad_path).seq_id_lines
    seqs = []
    if output_dir and os.path.isdir(output_dir):
        for dp, _dn, fns in os.walk(output_dir):
            for fn in sorted(fns):
                if not fn.endswith('.puml'):
                    continue
                info = analyze_puml(os.path.join(dp, fn))
                if info:
                    info.update({'type': L.infer_type(info['id'] + ' ' + info['title']),
                                 'file': os.path.normpath(os.path.join(dp, fn)).replace('\\', '/'),
                                 'in_sad': info['id'] in ids_in_sad, 'pending': False})
                    seqs.append(info)
    seqs.sort(key=lambda s: (TYPE_ORDER.get(s['type'], 6), s['id']))
    return seqs


def main():
    L.force_utf8()
    ap = argparse.ArgumentParser(description='Compact sequence index of a SAD (text mode = T-SEQ tables, default).')
    ap.add_argument('--sad', help='SAD markdown file, e.g. ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md')
    ap.add_argument('--mode', choices=['text', 'puml'], default='text')
    ap.add_argument('--id', help='only this sequence ID')
    ap.add_argument('--type', choices=sorted(TYPE_ORDER), help='only sequences of this type')
    ap.add_argument('--pending-only', action='store_true', help='only sequences that are still placeholders')
    ap.add_argument('--output-dir', help='(--mode puml) directory with .puml files')
    args = ap.parse_args()

    if args.mode == 'puml':
        seqs = build_puml_index(args.output_dir, args.sad)
    else:
        if not args.sad:
            print('ERROR: --sad <SAD.md> is required', file=sys.stderr)
            return 2
        if not os.path.isfile(args.sad):
            print('ERROR: SAD file not found: %s' % args.sad, file=sys.stderr)
            return 2
        seqs = build_text_index(args.sad)
    if args.id:
        seqs = [s for s in seqs if s['id'] == args.id]
    if args.type:
        seqs = [s for s in seqs if s['type'] == args.type]
    if args.pending_only:
        seqs = [s for s in seqs if s.get('pending')]
    print(json.dumps({'mode': args.mode, 'sad': (args.sad or '').replace('\\', '/'), 'sequences': seqs},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
