#!/usr/bin/env python3
"""fix_init_ref_steps.py - write the step limit into the Note of `ref [<Function>_INIT_SQ_001]` rows.

Why: a `ref` to the INIT sequence without a step limit also pulls the exit steps of INIT
(leave the screen, ViewModel = Cleared) into every scenario (review pattern SD-G3, decision A-SP-50).

Rule: the INIT sequence has "setup" top-level steps (1..k) followed by one exit step whose Note
contains "exit sequence". The ref row Note becomes "Step 1 only; <old note>" or
"Steps 1 to k only; <old note>". INIT sequences with more than one exit step (several screens in
one INIT) are NOT changed: the script reports them for manual handling.

Usage: py -3 -B -I -X utf8 fix_init_ref_steps.py <SAD.md> [--apply]
Without --apply it only reports. Idempotent (a Note that already starts with "Step" is kept).
Text only; no network; touches only the given file.
"""
import re
import sys

REF = re.compile(r'^(\|[^|]*\|\s*—\s*\|\s*—\s*\|\s*—\s*\|\s*—\s*\|\s*—\s*\|\s*)ref \[(LD_[A-Za-z0-9]+_INIT_SQ_001)\](\s*\|)(.*)$')


def init_limits(lines):
    """Return {init_id: (kind, k)} kind 'one' with k, or 'multi' / 'none'."""
    limits = {}
    i = 0
    while i < len(lines):
        m = re.match(r'^#### Sequence: (LD_[A-Za-z0-9]+_INIT_SQ_001)\b', lines[i])
        if not m:
            i += 1
            continue
        sid = m.group(1)
        i += 1
        top, exits = [], []
        while i < len(lines) and not lines[i].startswith('#'):
            row = lines[i]
            if row.startswith('|'):
                cells = [c.strip() for c in row.strip().strip('|').split('|')]
                if cells and re.fullmatch(r'\d+', cells[0]):
                    n = int(cells[0])
                    top.append(n)
                    if 'exit sequence' in row.lower():
                        exits.append(n)
            i += 1
        if len(exits) == 1:
            k = exits[0] - 1
            limits[sid] = ('one', k) if k >= 1 else ('none', 0)
        elif len(exits) == 0:
            limits[sid] = ('none', 0)
        else:
            limits[sid] = ('multi', 0)
    return limits


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = sys.argv[1]
    apply = '--apply' in sys.argv
    with open(path, encoding='utf-8', newline='') as f:
        raw = f.read()
    eol = '\r\n' if '\r\n' in raw else '\n'
    lines = raw.split(eol)
    limits = init_limits(lines)
    changed = skipped_multi = already = 0
    out = []
    for ln in lines:
        m = REF.match(ln)
        if not m:
            out.append(ln)
            continue
        sid = m.group(2)
        kind, k = limits.get(sid, ('none', 0))
        note = m.group(4).strip()
        if note.endswith('|'):
            note = note[:-1].rstrip()
        if note.startswith('Step'):
            already += 1
            out.append(ln)
            continue
        if kind != 'one':
            skipped_multi += 1
            out.append(ln)
            continue
        lim = 'Step 1 only' if k == 1 else 'Steps 1 to %d only' % k
        newnote = lim + ('; ' + note if note else '')
        out.append(m.group(1) + 'ref [' + sid + ']' + m.group(3) + ' ' + newnote + ' |')
        changed += 1
    print('%s: changed=%d already=%d skipped(multi-exit or none)=%d limits=%s'
          % (path.split('/')[-1].split('\\')[-1], changed, already, skipped_multi, limits))
    if apply and changed:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(eol.join(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
