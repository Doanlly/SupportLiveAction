#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/verify_sequence.py - validate T-SEQ sequence blocks of a SAD (SWE.2).

Default mode `text` (DIAGRAM_MODE=text): parses every "#### Sequence: <SEQ_ID> ..." T-SEQ
table in the SAD and checks it against the SAD itself (sections 2.2 / 2.3 / 2.4).
Contract: rules/sad-text-format.md section 5 (T-SEQ) and section 6 (validators).
Placeholders "<!-- SEQUENCE: <SEQ_ID> -->" are reported as `pending`, not as errors.

Usage (Windows: use `py -3`; -I = isolated mode, stdlib only, no network):
  py -3 -I tools/verify_sequence.py --sad ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md --all
  py -3 -I tools/verify_sequence.py --sad <SAD.md> --seq LD_LiveGuardian_UC_001_SQ_001 --strict
  py -3 -I tools/verify_sequence.py --sad <SAD.md> --all --json

  [DORMANT: DIAGRAM_MODE=puml] minimal generic check of .puml files (arrows "A -> B : Class.method(..)"
  against the interface registry of section 2.4 of a SAD):
  py -3 -I tools/verify_sequence.py --mode puml --puml <file.puml|dir> [--sad <SAD.md>]

Checks (text mode)                                                        severity
  header exact, 8 columns, no <br> / merged cells, Kind and Fragment vocabulary   error
  alt/else/end (+loop/par/break) balance; else only inside alt/par                error
  `ref [SEQ_ID]` resolves to a sequence in the SAD (placeholder => warning)       error/warn
  dotted numbering: valid, unique, increasing, parent prefix exists               error
  Participants declared; each (except User/System/Admin) is in SAD 2.2            error
  From/To only from Participants; Kind=self => From = To                          error
  sync/async/create Message = Class.method(args) and Class.method is in 2.4       error
  From/To pair linked by a 2.3 row (actors and self rows are exempt)              error
  Args -> Return vs the 2.4 signature (types, arg count)                          warning
  From/To vs Provider/Consumer of the 2.4 row; Input/Output State notation;
  Trigger vocabulary; participants order by layer; unused participants            warning
Exit code: 0 = no errors (with --strict: no errors and no warnings), 1 = errors, 2 = usage/IO error.
"""
import argparse
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sad_text_lib as L  # noqa: E402

KINDS = {'sync', 'async', 'return', 'self', 'create', 'destroy'}
TRIGGERS = {'Touch', 'MediaKey', 'Voice', 'System', 'Mixed'}
NUM_RE = re.compile(r'^\d+(?:\.\d+)*$')
MSG_RE = re.compile(r'^(?:suspend\s+)?([A-Za-z_]\w*)\.([A-Za-z_]\w*)\s*\((.*)\)\s*$')
SEQ_ID_FORMAT_RE = re.compile(r'^[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*_SQ_\d{3}$')
LAYER_ORDER = [('ui', 1), ('presentation', 2), ('domain', 3), ('data', 4),
               ('platform', 5), ('backend', 6), ('external', 7)]


class Report(object):
    def __init__(self):
        self.errors = []      # (line, row, message)
        self.warnings = []

    def error(self, line, row, msg):
        self.errors.append((line, row, msg))

    def warn(self, line, row, msg):
        self.warnings.append((line, row, msg))


def layer_rank(layer):
    low = (layer or '').lower()
    for key, rank in LAYER_ORDER:
        if low.startswith(key):
            return rank
    return None


def num_tuple(n):
    return tuple(int(x) for x in n.split('.'))


# ---------------------------------------------------------------------------
# Single sequence
# ---------------------------------------------------------------------------

def check_block(blk, model, block_ids, pending_ids, rep, ref_edges):
    names = set(blk.participant_names)
    comps = model.components
    pairs = model.rel_pairs or model.rel_pairs_21

    # ---- header ---------------------------------------------------------
    if not L.SEQ_HEADER_RE.match(blk.header_text):
        rep.error(blk.line, '', 'bad "#### Sequence:" header')
    if not SEQ_ID_FORMAT_RE.match(blk.id):
        rep.warn(blk.line, '', 'Sequence ID "%s" does not follow <Usecase ID>_SQ_nnn' % blk.id)
    if not blk.title:
        rep.warn(blk.line, '', 'header has no title after the dash')
    if not blk.scenario:
        rep.warn(blk.line, '', 'header has no "(Scenario: <SC_ID>)"')
    elif blk.scenario not in model.scenario_ids and blk.scenario not in model.matrix_markers:
        rep.warn(blk.line, '', 'Scenario "%s" has no "**Scenario ID:**" matrix in the SAD' % blk.scenario)
    if blk.seq_id_value is None:
        rep.warn(blk.line, '', 'no "**Sequence ID:** %s" line directly before the block' % blk.id)
    elif blk.seq_id_value != blk.id:
        rep.error(blk.seq_id_line, '', '"**Sequence ID:** %s" does not match block ID %s' % (blk.seq_id_value, blk.id))

    # ---- participants ---------------------------------------------------
    if blk.participants_line is None or not blk.participants:
        rep.error(blk.line, '', 'missing "Participants: P1=... · P2=..." line')
    seen = set()
    for _pid, name in blk.participants:
        if name in seen:
            rep.error(blk.participants_line, '', 'participant "%s" declared twice' % name)
        seen.add(name)
        if name not in L.ACTORS and name not in comps:
            close = difflib.get_close_matches(name, list(comps), n=1)
            rep.error(blk.participants_line, '',
                      'participant "%s" is not a component of SAD 2.2 (MAIN or RELATED)%s'
                      % (name, ' - did you mean "%s"?' % close[0] if close else ''))
    ranks = []
    for _pid, name in blk.participants:
        if name in L.ACTORS:
            ranks.append((0, name))
        elif name in comps and layer_rank(comps[name]['layer']) is not None:
            ranks.append((layer_rank(comps[name]['layer']), name))
    for (r1, n1), (r2, n2) in zip(ranks, ranks[1:]):
        if r2 < r1:
            rep.warn(blk.participants_line, '',
                     'Participants order: "%s" (layer rank %d) should come before "%s" '
                     '(User/System > UI > Presentation > Domain > Data > Platform > Backend > External)'
                     % (n2, r2, n1))
            break
    for comp, _state in blk.input_states:
        if comp not in comps and comp not in names and comp not in L.ACTORS:
            rep.warn(blk.line, '', 'Input States: "%s" is not a component of the SAD' % comp)

    # ---- table header ---------------------------------------------------
    if blk.table_header is None:
        rep.error(blk.line, '', 'no table found (expected the 8-column T-SEQ table)')
        return
    hdr = [' '.join(c.split()) for c in blk.table_header]
    if hdr != L.SEQ_HEADER_COLS:
        alt = [c.replace('->', '→') for c in hdr]
        if alt == L.SEQ_HEADER_COLS:
            rep.warn(blk.table_header_line, '', 'header uses "->" instead of "→" in "Args → Return"')
        else:
            rep.error(blk.table_header_line, '',
                      'table header must be exactly: | %s |' % ' | '.join(L.SEQ_HEADER_COLS))
    if not blk.has_separator:
        rep.error(blk.table_header_line, '', 'missing the |---|---|... separator row after the header')
    if not blk.rows:
        rep.error(blk.line, '', 'T-SEQ table has no rows')

    # ---- rows -----------------------------------------------------------
    by_num = {}
    prev = None
    stack = []                                   # (kind, num_str, line)
    used = set()
    trigger_seen = False
    all_rows = [r for r in blk.rows]
    for r in all_rows:
        row = r.n
        if len(r.cells) != 8:
            rep.error(r.line, row, 'row has %d cells, expected 8 (no merged cells, no "|" inside cells)' % len(r.cells))
            continue
        if any('<br' in c.lower() for c in r.cells):
            rep.error(r.line, row, '<br> is not allowed in T-SEQ cells (one message per row)')

        # numbering
        tup = None
        if not NUM_RE.match(row):
            rep.error(r.line, row, '"#" must be a dotted number (1, 1.1, 2 ...), got "%s"' % row)
        else:
            tup = num_tuple(row)
            if tup in by_num:
                rep.error(r.line, row, 'duplicate row number %s' % row)
            if prev is not None and tup <= prev:
                rep.error(r.line, row, 'row number %s must be greater than the previous row (%s)'
                          % (row, '.'.join(map(str, prev))))
            if len(tup) > 1 and tup[:-1] not in by_num:
                rep.error(r.line, row, 'parent row %s does not exist before row %s'
                          % ('.'.join(map(str, tup[:-1])), row))
            prev = tup
            by_num[tup] = r

        # fragment syntax
        frag = r.frag.strip()
        frag_kind, frag_cond = None, None
        if not L.is_dash(frag):
            fm = re.match(r'^(alt|loop|break|else)\b\s*(?:\[(.*)\])?\s*$', frag)
            if fm:
                frag_kind, frag_cond = fm.group(1), (fm.group(2) or '').strip()
                if frag_kind in ('alt', 'loop', 'break') and not frag_cond:
                    rep.error(r.line, row, '"%s" needs a condition: %s [cond]' % (frag_kind, frag_kind))
            elif frag in ('par', 'end'):
                frag_kind = frag
            else:
                rm = re.match(r'^ref\s*\[\s*([^\]\s]+)\s*\]\s*$', frag)
                if rm:
                    frag_kind, frag_cond = 'ref', rm.group(1)
                elif frag.startswith('opt'):
                    rep.error(r.line, row, '"opt" is not used - write "alt [cond]" ... "end" (also for a single branch)')
                else:
                    rep.error(r.line, row, 'Fragment must be alt [c] | else [c] | loop [c] | par | break [c] | end | ref [ID], got "%s"' % frag)

        # fragment-only row
        if r.fragment_only:
            if frag_kind is None:
                rep.error(r.line, row, 'row has neither a message nor a fragment')
            if not L.is_dash(r.args) or not L.is_dash(r.kind):
                rep.error(r.line, row, 'fragment-only rows must have "—" in Args and Kind')
        else:
            if frag_kind in ('else', 'end', 'ref'):
                rep.error(r.line, row, '"%s" must be on its own row (From/To/Message/Args/Kind = —)' % frag_kind)
            check_message(r, blk, model, names, comps, pairs, rep, used)
            note = r.note
            if 'Trigger:' in note:
                trigger_seen = True
                mt = re.search(r'Trigger:\s*([A-Za-z]+)', note)
                if not mt or mt.group(1) not in TRIGGERS:
                    rep.warn(r.line, row, 'Trigger must be one of %s' % ' | '.join(sorted(TRIGGERS)))
            check_output_states(r, model, names, rep)
            if tup is not None:
                check_parent_exec(r, tup, by_num, rep)

        if r.fragment_only and 'Trigger:' in r.note:
            trigger_seen = True

        # numbering relative to the open fragment
        if tup is not None and stack:
            top = stack[-1]
            top_t = num_tuple(top[1]) if NUM_RE.match(top[1]) else None
            if top_t is not None and not (len(tup) > len(top_t) and tup[:len(top_t)] == top_t):
                rep.warn(r.line, row, 'row inside the fragment opened at row %s should be numbered %s.x' % (top[1], top[1]))

        # fragment stack
        if frag_kind in ('alt', 'loop', 'par', 'break'):
            stack.append((frag_kind, row, r.line))
        elif frag_kind == 'else':
            if not stack or stack[-1][0] not in ('alt', 'par'):
                rep.error(r.line, row, '"else" is only allowed inside alt/par')
        elif frag_kind == 'end':
            if not stack:
                rep.error(r.line, row, '"end" without an open alt/loop/par/break')
            else:
                stack.pop()
        elif frag_kind == 'ref':
            target = frag_cond
            ref_edges.setdefault(blk.id, set()).add(target)
            if target == blk.id:
                rep.error(r.line, row, 'ref [%s] refers to the sequence itself' % target)
            elif target in block_ids:
                pass
            elif target in pending_ids:
                rep.warn(r.line, row, 'ref [%s] points to a sequence that is still a placeholder (pending)' % target)
            else:
                close = difflib.get_close_matches(target, list(block_ids | pending_ids), n=1)
                rep.error(r.line, row, 'ref [%s] does not match any sequence in the SAD%s'
                          % (target, ' - did you mean %s?' % close[0] if close else ''))

    for kind, num, line in stack:
        rep.error(line, num, 'unclosed "%s" fragment opened at row %s (missing "end")' % (kind, num))
    if blk.rows and not trigger_seen:
        rep.warn(blk.line, '', 'no "Trigger: Touch|MediaKey|Voice|System|Mixed" in any Note (rule 9)')
    for _pid, name in blk.participants:
        if name not in used:
            rep.warn(blk.participants_line, '', 'participant "%s" is declared but never used in From/To' % name)


def check_message(r, blk, model, names, comps, pairs, rep, used):
    row = r.n
    frm, to = r.frm.strip(), r.to.strip()
    ok_ends = True
    for label, val in (('From', frm), ('To', to)):
        if val not in names:
            rep.error(r.line, row, '%s "%s" is not in Participants' % (label, val))
            ok_ends = False
        else:
            used.add(val)
    kind = r.kind.strip()
    if kind not in KINDS:
        rep.error(r.line, row, 'Kind must be sync | async | return | self | create | destroy, got "%s"' % kind)
        return
    if kind == 'self' and frm != to:
        rep.error(r.line, row, 'Kind=self requires From = To')
    if kind in ('sync', 'async', 'create') and frm == to:
        rep.warn(r.line, row, 'From = To with Kind=%s: use Kind=self for internal work' % kind)
    if kind == 'self' and '(internal)' not in r.msg:
        rep.warn(r.line, row, 'self rows should end the Message with "(internal)"')
    if not ok_ends:
        return

    actor_row = frm in L.ACTORS or to in L.ACTORS
    msg = r.msg.strip()

    # relationship (2.3)
    if kind != 'self' and frm != to and not actor_row and frm in comps and to in comps:
        if frozenset((frm, to)) not in pairs:
            rep.error(r.line, row, 'no relationship between %s and %s in SAD 2.3 (add a row or fix From/To)' % (frm, to))

    if kind == 'return':
        return

    # interface (2.4)
    m = MSG_RE.match(msg)
    if kind in ('sync', 'async', 'create'):
        if not m:
            if not actor_row:
                rep.error(r.line, row, 'Message must be ClassName.methodName(args) for a component-to-component %s, got "%s"' % (kind, msg))
            return
        cls, meth, argtxt = m.group(1), m.group(2), m.group(3)
        entries = model.registry.get((cls, meth))
        if not entries:
            if actor_row:
                rep.warn(r.line, row, '%s.%s looks like an interface but is not in SAD 2.4' % (cls, meth))
                return
            keys = ['%s.%s' % k for k in model.registry]
            close = difflib.get_close_matches('%s.%s' % (cls, meth), keys, n=1)
            rep.error(r.line, row, 'interface %s.%s is not defined in SAD 2.4%s'
                      % (cls, meth, ' - did you mean %s?' % close[0] if close else ' (add it with Origin ANDROID/DESIGNED, and log the ASSUMPTION)'))
            return
        margs = L.split_top(argtxt)
        entry = next((e for e in entries if len(e.sig['params']) == len(margs)), entries[0])
        sig = entry.sig
        if len(margs) != len(sig['params']):
            rep.warn(r.line, row, '%s.%s called with %d argument(s), 2.4 row %s declares %d'
                     % (cls, meth, len(margs), entry.no, len(sig['params'])))
        # provider / consumer
        if not actor_row and entry.provider and entry.consumer:
            fwd = frm in entry.provider and to in entry.consumer
            rev = frm in entry.consumer and to in entry.provider
            if not (fwd or rev):
                rep.warn(r.line, row, 'From/To (%s, %s) do not match Provider (%s) / Consumer (%s) of 2.4 row %s'
                         % (frm, to, ', '.join(entry.provider), ', '.join(entry.consumer), entry.no))
        # Args -> Return
        args_cell = r.args.strip()
        if L.is_dash(args_cell):
            left, right = '', ''
        else:
            parts = re.split(r'→|->', args_cell, maxsplit=1)
            if len(parts) != 2:
                rep.warn(r.line, row, 'Args → Return must read "<arg types> → <return type>" (use "—" for none)')
                left, right = '', ''
            else:
                left, right = parts[0].strip(), parts[1].strip()
        left_types = [] if L.is_dash(left) else L.split_top(left)
        decl_types = [t for _n, t in sig['params']]
        if not L.is_dash(args_cell):
            if [L.norm_type(t) for t in left_types] != [L.norm_type(t) for t in decl_types]:
                rep.warn(r.line, row, 'argument types "%s" differ from 2.4 row %s (%s)'
                         % (', '.join(left_types) or '—', entry.no, ', '.join(decl_types) or '—'))
        elif decl_types:
            rep.warn(r.line, row, 'Args → Return is "—" but 2.4 row %s has parameters (%s)' % (entry.no, ', '.join(decl_types)))
        decl_ret = sig['ret']
        if decl_ret and not L.is_dash(right):
            nr, nd = L.norm_type(right), L.norm_type(decl_ret)
            if nr != nd and nr not in [L.norm_type(x) for x in L.inner_types(decl_ret)]:
                rep.warn(r.line, row, 'return type "%s" differs from 2.4 row %s (%s)' % (right, entry.no, decl_ret))
        elif decl_ret and L.is_dash(right) and L.norm_type(decl_ret) not in ('Unit', 'Nothing') and not L.is_dash(args_cell):
            rep.warn(r.line, row, 'return type missing; 2.4 row %s returns %s' % (entry.no, decl_ret))


def check_output_states(r, model, names, rep):
    note = r.note
    idx = note.find('Output:')
    if idx < 0:
        return
    for part in note[idx + len('Output:'):].split(';'):
        part = part.strip()
        m = re.match(r'^([A-Za-z_]\w*)\s*=\s*(.+)$', part)
        if not m:
            continue                                  # plain note text
        name = m.group(1)
        if name in ('thread', 'Trigger'):
            continue
        if name not in model.components and name not in names:
            rep.warn(r.line, r.n, 'Output state names "%s", which is not a component of the SAD' % name)


def check_parent_exec(r, tup, by_num, rep):
    """Row N.M should be sent by the component executing row N (the callee of N)."""
    if len(tup) < 2:
        return
    p = tup[:-1]
    while p:
        par = by_num.get(p)
        if par is None:
            return
        if not par.fragment_only:
            if par.kind.strip() in ('return', 'destroy'):
                return
            if par.to.strip() != r.frm.strip():
                rep.warn(r.line, r.n, 'From "%s" differs from the callee of parent row %s ("%s")'
                         % (r.frm.strip(), '.'.join(map(str, p)), par.to.strip()))
            return
        p = p[:-1]


# ---------------------------------------------------------------------------
# Whole SAD
# ---------------------------------------------------------------------------

def verify_text(sad_path, seq_id=None, strict=False):
    model = L.parse_sad(sad_path)
    block_ids = set()
    dup = []
    for b in model.blocks:
        if b.id in block_ids:
            dup.append(b)
        block_ids.add(b.id)
    pending_ids = {i for i in model.seq_markers if i not in block_ids}

    sad_rep = Report()
    for ln, msg in model.errors:
        sad_rep.error(ln, '', msg)
    if not model.registry:
        sad_rep.warn(0, '', 'SAD section 2.4 has no parsable interface rows - every component message will be reported')
    if not model.rel_pairs:
        sad_rep.warn(0, '', 'SAD section 2.3 has no relationship rows' +
                     (' (falling back to the 2.1 relationships table)' if model.rel_pairs_21 else ''))

    results, ref_edges = [], {}
    for b in model.blocks:
        if seq_id and b.id != seq_id:
            continue
        rep = Report()
        if b in dup:
            rep.error(b.line, '', 'duplicate sequence block "%s"' % b.id)
        check_block(b, model, block_ids, pending_ids, rep, ref_edges)
        results.append((b, rep))

    # ref cycles
    def reach(start):
        seen, todo = set(), list(ref_edges.get(start, ()))
        while todo:
            x = todo.pop()
            if x in seen:
                continue
            seen.add(x)
            todo.extend(ref_edges.get(x, ()))
        return seen
    for b, rep in results:
        if b.id in reach(b.id) and not any('itself' in m for _l, _r, m in rep.errors):
            rep.error(b.line, '', 'cyclic ref chain through %s' % b.id)

    pend = [{'id': i, 'line': info['line']} for i, info in sorted(model.seq_markers.items())
            if i not in block_ids and (not seq_id or i == seq_id)]
    if seq_id and seq_id not in block_ids and seq_id not in model.seq_markers:
        return None, 'sequence "%s" not found in %s' % (seq_id, sad_path)
    if seq_id and seq_id in pending_ids:
        sad_rep.error(model.seq_markers[seq_id]['line'], '', 'sequence %s is still a placeholder (not written yet)' % seq_id)

    out = {'sad': sad_path.replace('\\', '/'), 'mode': 'text', 'strict': strict, 'sad_level': pack(sad_rep),
           'sequences': [], 'pending': pend}
    n_err = len(sad_rep.errors)
    n_warn = len(sad_rep.warnings)
    for b, rep in results:
        d = pack(rep)
        d.update({'id': b.id, 'line': b.line, 'rows': len(b.rows)})
        out['sequences'].append(d)
        n_err += len(rep.errors)
        n_warn += len(rep.warnings)
    ok = n_err == 0 and (not strict or n_warn == 0)
    out['summary'] = {'sequences': len(results), 'pending': len(pend), 'errors': n_err,
                      'warnings': n_warn, 'ok': ok}
    return out, None


def pack(rep):
    f = lambda t: [{'line': ln, 'row': row, 'message': msg} for ln, row, msg in t]
    return {'errors': f(rep.errors), 'warnings': f(rep.warnings)}


def print_text(res):
    def emit(level, items, prefix=''):
        for it in items:
            where = 'L%d' % it['line'] if it['line'] else 'SAD'
            row = ' row %s' % it['row'] if it['row'] else ''
            print('  %s %s%s: %s%s' % (level, where, row, prefix, it['message']))
    sl = res['sad_level']
    if sl['errors'] or sl['warnings']:
        print('SAD-level findings:')
        emit('ERROR', sl['errors'])
        emit('WARN ', sl['warnings'])
    for s in res['sequences']:
        state = 'OK' if not s['errors'] and (not res['strict'] or not s['warnings']) else 'FAIL'
        print('%s  %s  (%d rows, %d errors, %d warnings)' % (state, s['id'], s['rows'], len(s['errors']), len(s['warnings'])))
        emit('ERROR', s['errors'])
        emit('WARN ', s['warnings'])
    for p in res['pending']:
        print('PENDING  %s  (placeholder at L%d, not verified)' % (p['id'], p['line']))
    sm = res['summary']
    print('SUMMARY: %d sequence(s) checked, %d pending, %d error(s), %d warning(s)%s -> %s'
          % (sm['sequences'], sm['pending'], sm['errors'], sm['warnings'],
             ' [strict]' if res['strict'] else '', 'PASS' if sm['ok'] else 'FAIL'))


# ---------------------------------------------------------------------------
# [DORMANT: DIAGRAM_MODE=puml] minimal generic .puml check
# ---------------------------------------------------------------------------

_PUML_ARROW_RE = re.compile(r'^\s*("[^"]+"|[\w.]+)\s*(-{1,2}>>?|<<?-{1,2})[+*!-]*\s*("[^"]+"|[\w.]+)[+*!-]*\s*(?::\s*(.*))?$')
_PUML_DECL_RE = re.compile(r'^\s*(?:participant|actor|boundary|control|entity|database|collections|queue)\s+(?:"([^"]+)"\s+as\s+(\w+)|(\w+))', re.I)
_PUML_OPEN = ('alt', 'loop', 'par', 'opt', 'break', 'group', 'critical')


def verify_puml(path_or_dir, sad_path, strict):
    files = []
    if os.path.isdir(path_or_dir):
        for dp, _dn, fn in os.walk(path_or_dir):
            files += [os.path.join(dp, f) for f in sorted(fn) if f.endswith('.puml')]
    elif os.path.isfile(path_or_dir):
        files = [path_or_dir]
    registry = {}
    if sad_path:
        registry = L.parse_sad(sad_path).registry
    n_err = n_warn = 0
    for fp in files:
        with open(fp, encoding='utf-8') as f:
            lines = f.read().splitlines()
        declared, stack, errs, warns = set(), [], [], []
        for i, line in enumerate(lines, 1):
            s = line.strip()
            dm = _PUML_DECL_RE.match(s)
            if dm:
                declared.add(dm.group(2) or dm.group(3))
                declared.add(dm.group(1) or dm.group(3))
                continue
            kw = s.split(None, 1)[0].lower() if s else ''
            if kw in _PUML_OPEN:
                stack.append((kw, i))
                continue
            if kw in ('else', 'also'):
                if not stack:
                    errs.append((i, '"%s" outside a fragment' % kw))
                continue
            if kw == 'end' and not s.lower().startswith('end note') and not s.lower().startswith('end box'):
                if not stack:
                    errs.append((i, '"end" without an open fragment'))
                else:
                    stack.pop()
                continue
            am = _PUML_ARROW_RE.match(line)
            if not am:
                continue
            a, arrow, b, label = am.group(1).strip('"'), am.group(2), am.group(3).strip('"'), am.group(4) or ''
            for who in (a, b):
                if declared and who not in declared:
                    errs.append((i, 'participant "%s" is not declared' % who))
            if registry:
                for cls, meth in re.findall(r'(?<![\w.])([A-Z]\w*)\.([a-zA-Z_]\w*)\s*\(', label.replace('\\n', ' ')):
                    if (cls, meth) not in registry:
                        errs.append((i, 'interface %s.%s is not in SAD 2.4' % (cls, meth)))
        for kw, ln in stack:
            errs.append((ln, 'unclosed "%s"' % kw))
        status = 'OK' if not errs and (not strict or not warns) else 'FAIL'
        print('%s  %s  (%d errors, %d warnings)' % (status, fp, len(errs), len(warns)))
        for ln, m in errs:
            print('  ERROR L%d: %s' % (ln, m))
        n_err += len(errs)
        n_warn += len(warns)
    print('SUMMARY: %d puml file(s), %d error(s), %d warning(s)' % (len(files), n_err, n_warn))
    return 0 if n_err == 0 and (not strict or n_warn == 0) else 1


def main():
    L.force_utf8()
    ap = argparse.ArgumentParser(
        description='Validate T-SEQ sequence blocks of a SAD (text mode, default) against SAD sections 2.2/2.3/2.4.')
    ap.add_argument('--sad', help='SAD markdown file, e.g. ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md')
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--seq', help='verify only this sequence ID, e.g. LD_LiveGuardian_UC_001_SQ_001')
    g.add_argument('--all', action='store_true', help='verify every sequence (default)')
    ap.add_argument('--strict', action='store_true', help='treat warnings as errors')
    ap.add_argument('--json', action='store_true', help='machine-readable output')
    ap.add_argument('--mode', choices=['text', 'puml'], default='text',
                    help='text = T-SEQ tables (default); puml = [DORMANT] generic .puml scan')
    ap.add_argument('--puml', help='(--mode puml) .puml file or directory')
    args = ap.parse_args()

    if args.mode == 'puml':
        if not args.puml:
            print('ERROR: --mode puml needs --puml <file|dir>', file=sys.stderr)
            return 2
        return verify_puml(args.puml, args.sad, args.strict)

    if not args.sad:
        print('ERROR: --sad <SAD.md> is required', file=sys.stderr)
        return 2
    if not os.path.isfile(args.sad):
        print('ERROR: SAD file not found: %s' % args.sad, file=sys.stderr)
        return 2
    res, err = verify_text(args.sad, args.seq, args.strict)
    if err:
        print('ERROR: %s' % err, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print_text(res)
    return 0 if res['summary']['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
