#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/write_sequence.py - write or update ONE T-SEQ block in the SAD (SWE.2).
Counterpart of tools/write_matrix.py; neither needs the whole SAD to be read.

Modes (auto-detected from the SAD):
  UPDATE - "#### Sequence: <SEQ_ID>" already exists -> the old block (and the "**Sequence ID:** <SEQ_ID>"
           line right before it) is replaced; the block ends at the next heading, a "---" line or an
           HTML comment marker.
  INSERT - "<!-- SEQUENCE: <SEQ_ID> -->" + "*To be completed.*" placeholder exists -> replaced by
           "**Sequence ID:** <SEQ_ID>" + blank line + the block.

Content file = the T-SEQ block only ("#### Sequence: <SEQ_ID> — <title>   (Scenario: <SC_ID>)",
Participants / Input States lines, 8-column table). A leading "**Sequence ID:**" line in the content
is accepted and normalised (the tool always writes exactly one such line).

Usage (Windows: `py -3`):
  py -3 -I tools/write_sequence.py --id LD_LiveGuardian_UC_001_SQ_001 \
      --file ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md --content-file input/seq_block.md [--check] [--dry-run]

  --check    run tools/verify_sequence.py logic on the written sequence afterwards (exit 1 on errors;
             the file stays written so the agent can fix it with UPDATE)
  --dry-run  show what would happen, do not write
Preserves UTF-8, BOM and LF/CRLF line endings of the SAD.
Exit codes: 0 = success, 1 = error (message on stderr).
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sad_text_lib as L  # noqa: E402


def normalize_content(seq_id, content):
    text = L.to_lf(content).strip('\n')
    lines = text.split('\n')
    while lines and (lines[0].strip() == '' or L.SEQ_ID_LINE_RE.match(lines[0].strip())):
        lines.pop(0)
    if not lines:
        raise ValueError('content file is empty after removing the Sequence ID line')
    m = L.SEQ_HEADER_RE.match(lines[0])
    if not m:
        raise ValueError('content must start with "#### Sequence: %s — <title>   (Scenario: <SC_ID>)"' % seq_id)
    if m.group('id') != seq_id:
        raise ValueError('block header ID "%s" does not match --id "%s"' % (m.group('id'), seq_id))
    body = '\n'.join(l.rstrip() for l in lines).strip('\n')
    if L.PLACEHOLDER in body or '<!--' in body:
        raise ValueError('content still contains a placeholder / HTML marker')
    if not any(l.lstrip().startswith('|') for l in lines):
        raise ValueError('content has no table (T-SEQ needs the 8-column table)')
    return '**Sequence ID:** %s\n\n%s' % (seq_id, body)


def write_sequence(path, seq_id, content, dry_run=False):
    """Returns 'UPDATE' or 'INSERT'."""
    text, eol, bom = L.read_text(path)
    new = normalize_content(seq_id, content)
    eid = re.escape(seq_id)

    # ---- UPDATE ---------------------------------------------------------
    hm = re.search(r'^####[ \t]+Sequence:[ \t]*%s(?=[\s—–-]|$)' % eid, text, re.M)
    if hm:
        start = hm.start()
        # swallow the "**Sequence ID:** <id>" line (and blank lines) right before the header
        before = text[:start].rstrip('\n')
        last_nl = before.rfind('\n')
        prev_line = before[last_nl + 1:]
        pm = L.SEQ_ID_LINE_RE.match(prev_line.strip())
        if pm and pm.group('id') == seq_id:
            start = last_nl + 1
        end = L.trim_back(text, start, L.region_end(text, L.next_line_start(text, hm.start())))
        result = text[:start] + new + text[end:]
        if not dry_run:
            L.write_text(path, result, eol, bom)
        return 'UPDATE'

    # ---- INSERT ---------------------------------------------------------
    im = re.search(r'<!--[ \t]*SEQUENCE:[ \t]*%s[ \t]*-->[ \t]*\n(?:[ \t]*\n)*[ \t]*\*To be completed\.\*[ \t]*' % eid, text)
    if im:
        result = text[:im.start()] + new + text[im.end():]
        if not dry_run:
            L.write_text(path, result, eol, bom)
        return 'INSERT'
    if re.search(r'<!--[ \t]*SEQUENCE:[ \t]*%s[ \t]*-->' % eid, text):
        raise ValueError('marker <!-- SEQUENCE: %s --> found but no "*To be completed.*" line follows it' % seq_id)

    model = L.parse_sad_text(text, path)
    known = sorted(set(model.seq_markers) | {b.id for b in model.blocks})
    raise ValueError('sequence "%s" has no placeholder (<!-- SEQUENCE: ... -->) and no existing block in the SAD. '
                     'Known sequence IDs: %s' % (seq_id, ', '.join(known) or '(none)'))


def main():
    L.force_utf8()
    ap = argparse.ArgumentParser(description='Write or update one T-SEQ block in the SAD.')
    ap.add_argument('--id', required=True, help='Sequence ID, e.g. LD_LiveGuardian_UC_001_SQ_001')
    ap.add_argument('--file', required=True, help='SAD markdown file')
    ap.add_argument('--content-file', required=True, help='file containing the T-SEQ block')
    ap.add_argument('--check', action='store_true', help='verify the sequence after writing (exit 1 on errors)')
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
        mode = write_sequence(args.file, args.id, content, args.dry_run)
    except ValueError as e:
        print('ERROR: %s' % e, file=sys.stderr)
        return 1
    print('OK: %s %s%s' % ({'UPDATE': 'Updated', 'INSERT': 'Inserted'}[mode], args.id,
                           ' (dry-run, nothing written)' if args.dry_run else ''))
    if args.check and not args.dry_run:
        import verify_sequence as V
        res, err = V.verify_text(args.file, args.id)
        if err:
            print('ERROR: %s' % err, file=sys.stderr)
            return 1
        V.print_text(res)
        return 0 if res['summary']['ok'] else 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
