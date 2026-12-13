#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/write_matrix.py - write or update ONE scenario-components matrix block in the SAD (SWE.2).
Counterpart of tools/write_sequence.py; neither needs the whole SAD to be read.

Modes (auto-detected):
  UPDATE - "**Scenario ID:** <ID><br>" block already exists -> replaced in place. The block ends at the next
           heading (e.g. the "Sequence (T-SEQ)" heading), a "---" line or an HTML comment marker, so a
           following "#### Sequence:" T-SEQ block is never touched.
  INSERT - "<!-- MATRIX: <ID> -->" + "*To be completed.*" placeholder exists (<ID> may be INIT) -> replaced.
           (Fallback for SADs without markers: the first marker-less "*To be completed.*" under a
           "Scenario-Components mapping" heading of the matching "<Type> Scenario" section.)
  APPEND - (--after PREV_ID) the content is inserted after the whole scenario section that contains PREV_ID.
           The content must bring its own headings (##### N.N.N.N title / ###### ... mapping / ###### ... T-SEQ).

Content = the matrix block: "**Scenario ID:** <ID><br>", "**Sequence ID:** <SEQ_ID><br>", "**Description:** ...",
blank line, markdown table. A legacy "**Sequence Diagram ID:**" label is rewritten to "**Sequence ID:**".

Usage (Windows: `py -3`):
  py -3 -I tools/write_matrix.py --id LD_LiveGuardian_UC_001_SC_MAIN_001 \
      --file ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md --content-file input/matrix.md [--dry-run]
  py -3 -I tools/write_matrix.py --id INIT --file <SAD.md> --content-file input/matrix_init.md
  py -3 -I tools/write_matrix.py --id <NEW_ID> --file <SAD.md> --content-file <f> --after <PREV_ID>

Preserves UTF-8, BOM and LF/CRLF line endings of the SAD.
Exit codes: 0 = success, 1 = error (message on stderr).
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sad_text_lib as L  # noqa: E402


def get_section_heading(scenario_id):
    for key, name in (('SC_MAIN', 'Main Scenario'), ('SC_ALTERNATE', 'Alternate Scenario'),
                      ('SC_EDGE', 'Edge Scenario'), ('SC_EXCEPTION', 'Exception Scenario')):
        if key in scenario_id:
            return name
    raise ValueError('Cannot determine the scenario type from ID "%s" (expected ..._SC_MAIN_|ALTERNATE_|EDGE_|EXCEPTION_nnn; '
                     'for INIT use the <!-- MATRIX: INIT --> marker)' % scenario_id)


def normalize_content(scenario_id, content, append=False):
    text = L.to_lf(content).strip('\n')
    text = re.sub(r'^\*\*Sequence Diagram ID:\*\*', '**Sequence ID:**', text, flags=re.M)
    if append:        # APPEND content brings its own headings (+ optional SEQUENCE marker/placeholder)
        if not any(L.SCENARIO_ID_LINE_RE.match(l.strip()) and L.SCENARIO_ID_LINE_RE.match(l.strip()).group('id') == scenario_id
                   for l in text.split('\n')):
            raise ValueError('content must contain "**Scenario ID:** %s<br>"' % scenario_id)
        return '\n'.join(l.rstrip() for l in text.split('\n')).strip('\n')
    first = next((l for l in text.split('\n') if l.strip()), '')
    m = L.SCENARIO_ID_LINE_RE.match(first.strip())
    if not m or m.group('id') != scenario_id:
        raise ValueError('content must start with "**Scenario ID:** %s<br>"' % scenario_id)
    if re.search(r'^####[ \t]+Sequence:', text, re.M) or L.PLACEHOLDER in text:
        raise ValueError('content must contain the matrix only (no "#### Sequence:" block, no placeholder)')
    if not any(l.lstrip().startswith('|') for l in text.split('\n')):
        raise ValueError('content has no matrix table')
    return '\n'.join(l.rstrip() for l in text.split('\n')).strip('\n')


def _heading_level(line):
    m = L.HEADING_RE.match(line)
    return len(m.group(1)) if m else None


def write_matrix(path, scenario_id, content, after_id=None, dry_run=False):
    """Returns 'UPDATE' | 'INSERT' | 'APPEND'."""
    text, eol, bom = L.read_text(path)
    new = normalize_content(scenario_id, content, append=bool(after_id))
    eid = re.escape(scenario_id)

    def commit(result):
        if not dry_run:
            L.write_text(path, result, eol, bom)

    # ---- UPDATE ---------------------------------------------------------
    um = re.search(r'^\*\*Scenario ID:\*\*[ \t]*%s(?:<br>)?[ \t]*$' % eid, text, re.M)
    if um:
        start = um.start()
        end = L.trim_back(text, start, L.region_end(text, L.next_line_start(text, start)))
        commit(text[:start] + new + text[end:])
        return 'UPDATE'

    # ---- APPEND ---------------------------------------------------------
    if after_id:
        pm = re.search(r'^\*\*Scenario ID:\*\*[ \t]*%s(?:<br>)?[ \t]*$' % re.escape(after_id), text, re.M)
        if not pm:
            raise ValueError('scenario not found for --after: %s' % after_id)
        lines = text.split('\n')
        pline = text.count('\n', 0, pm.start())
        # matrix heading = nearest heading above; scenario section = the heading one level up
        hi = next((i for i in range(pline, -1, -1) if L.HEADING_RE.match(lines[i])), None)
        if hi is None:
            raise ValueError('no heading above scenario %s' % after_id)
        mlevel = _heading_level(lines[hi])
        si = next((i for i in range(hi - 1, -1, -1)
                   if (_heading_level(lines[i]) or 99) < mlevel), None)
        if si is None:
            raise ValueError('cannot find the section of scenario %s' % after_id)
        slevel = _heading_level(lines[si])
        ei = next((i for i in range(hi + 1, len(lines))
                   if (_heading_level(lines[i]) or 99) <= slevel or re.match(r'^---[ \t]*$', lines[i])), len(lines))
        pos = sum(len(l) + 1 for l in lines[:ei])
        pos = L.trim_back(text, 0, pos)
        tail = text[pos:]
        commit(text[:pos] + '\n\n' + new + ('\n' if not tail.startswith('\n') else '') + tail)
        return 'APPEND'

    # ---- INSERT via marker ------------------------------------------------
    im = re.search(r'<!--[ \t]*MATRIX:[ \t]*%s[ \t]*-->[ \t]*\n(?:[ \t]*\n)*[ \t]*\*To be completed\.\*[ \t]*' % eid, text)
    if im:
        commit(text[:im.start()] + new + text[im.end():])
        return 'INSERT'
    if re.search(r'<!--[ \t]*MATRIX:[ \t]*%s[ \t]*-->' % eid, text):
        raise ValueError('marker <!-- MATRIX: %s --> found but no "*To be completed.*" line follows it' % scenario_id)

    # ---- INSERT fallback: marker-less skeleton -----------------------------
    section = get_section_heading(scenario_id)
    lines = text.split('\n')
    offs, acc = [], 0
    for l in lines:
        offs.append(acc)
        acc += len(l) + 1
    for i, l in enumerate(lines):
        if l.strip() != L.PLACEHOLDER:
            continue
        j = i - 1
        while j >= 0 and not lines[j].strip():
            j -= 1
        if j >= 0 and re.match(r'^\s*<!--', lines[j]):
            continue                                   # belongs to a marker of another scenario
        hj = next((k for k in range(i, -1, -1) if L.HEADING_RE.match(lines[k])), None)
        if hj is None or 'Scenario-Components mapping' not in lines[hj]:
            continue
        tj = next((k for k in range(hj, -1, -1) if re.match(r'^#{1,6}\s+\d+(?:\.\d+)*\s+%s\s*$' % re.escape(section), lines[k])), None)
        if tj is None:
            continue
        between = lines[tj + 1:hj]
        if any(re.match(r'^#{1,4}\s+\d+(?:\.\d+)+\s', b) for b in between):
            continue                                   # a different section sits in between
        commit(text[:offs[i]] + new + text[offs[i] + len(lines[i]):])
        return 'INSERT'
    raise ValueError('no placeholder for scenario "%s": expected "<!-- MATRIX: %s -->" followed by "*To be completed.*". '
                     'To add a scenario to an existing section use --after PREV_SCENARIO_ID.' % (scenario_id, scenario_id))


def main():
    L.force_utf8()
    ap = argparse.ArgumentParser(description='Write or update one scenario matrix block in the SAD.')
    ap.add_argument('--id', required=True, help='Scenario ID (or INIT), e.g. LD_LiveGuardian_UC_001_SC_MAIN_001')
    ap.add_argument('--file', required=True, help='SAD markdown file')
    ap.add_argument('--content-file', required=True, help='file containing the matrix block')
    ap.add_argument('--after', default=None, help='APPEND mode: insert after the scenario section of this scenario ID')
    ap.add_argument('--dry-run', action='store_true', help='do not write')
    args = ap.parse_args()

    for path, flag in ((args.file, '--file'), (args.content_file, '--content-file')):
        if not os.path.isfile(path):
            print('ERROR: %s not found: %s' % (flag, path), file=sys.stderr)
            return 1
    with open(args.content_file, 'r', encoding='utf-8-sig') as f:
        content = f.read()
    if not content.strip():
        print('ERROR: content file is empty', file=sys.stderr)
        return 1
    try:
        mode = write_matrix(args.file, args.id, content, args.after, args.dry_run)
    except ValueError as e:
        print('ERROR: %s' % e, file=sys.stderr)
        return 1
    print('OK: %s %s%s' % ({'UPDATE': 'Updated', 'INSERT': 'Inserted', 'APPEND': 'Appended'}[mode], args.id,
                           ' (dry-run, nothing written)' if args.dry_run else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
