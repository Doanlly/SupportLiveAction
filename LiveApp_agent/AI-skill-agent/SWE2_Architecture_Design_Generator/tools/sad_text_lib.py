# -*- coding: utf-8 -*-
"""
tools/sad_text_lib.py - shared helpers for the SWE.2 text-mode SAD tools.

Used by verify_sequence.py, get_sequence_index.py, write_sequence.py, write_matrix.py.
Python 3 standard library only, no network.  Not meant to be run directly.

Contract implemented here: rules/sad-text-format.md
  * T-SEQ block  : "#### Sequence: <SEQ_ID> - <title>   (Scenario: <SC_ID>)" + Participants/
                   Input States lines + an 8-column markdown table
  * SAD sections : 2.1 T-CMP tables, 2.2 MAIN/RELATED components, 2.3 relationships,
                   2.4 interface registry (Kotlin signatures), 3.1 scenario realization
  * Skeleton     : "<!-- MATRIX: <SCENARIO_ID> -->" / "<!-- SEQUENCE: <SEQ_ID> -->"
                   followed by "*To be completed.*"
"""
import os
import re
import sys

ACTORS = {'User', 'System', 'Admin'}
DASHES = ('—', '–', '-', '')          # "empty" markers used in T-SEQ cells
SEQ_HEADER_COLS = ['#', 'From', 'To', 'Message (Interface.method)',
                   'Args → Return', 'Kind', 'Fragment', 'Note']

HEADING_RE = re.compile(r'^(#{1,6})\s+(.*\S)\s*$')
NUM_HEADING_RE = re.compile(r'^(#{1,6})\s+(\d+(?:\.\d+)*)\s+(.*\S)\s*$')
SEQ_HEADER_RE = re.compile(r'^####\s+Sequence:\s*(?P<id>[^\s—–]+)\s*(?P<rest>.*?)\s*$')
SCENARIO_TAG_RE = re.compile(r'\(\s*Scenario:\s*(?P<sc>[^)]*?)\s*\)\s*$')
SEQ_ID_LINE_RE = re.compile(r'^\*\*Sequence(?: Diagram)? ID:\*\*\s*(?P<id>\S+?)(?:<br>)?\s*$')
SCENARIO_ID_LINE_RE = re.compile(r'^\*\*Scenario ID:\*\*\s*(?P<id>\S+?)(?:<br>)?\s*$')
SEQ_MARKER_RE = re.compile(r'^\s*<!--\s*SEQUENCE:\s*(?P<id>\S+)\s*-->\s*$')
MATRIX_MARKER_RE = re.compile(r'^\s*<!--\s*MATRIX:\s*(?P<id>\S+)\s*-->\s*$')
PLACEHOLDER = '*To be completed.*'
SEP_CELL_RE = re.compile(r'^:?-{3,}:?$')


# ---------------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------------

def force_utf8():
    """Make stdout/stderr UTF-8 (Windows consoles default to a legacy code page)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass


def read_text(path):
    """Return (text with LF newlines, eol, has_bom)."""
    with open(path, 'rb') as f:
        raw = f.read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    text = raw.decode('utf-8-sig')
    eol = '\r\n' if '\r\n' in text else '\n'
    return text.replace('\r\n', '\n'), eol, bom


def write_text(path, text, eol='\n', bom=False):
    """Write LF-normalized text back with the original EOL / BOM (atomic replace)."""
    data = text.replace('\n', eol) if eol != '\n' else text
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        if bom:
            f.write(b'\xef\xbb\xbf')
        f.write(data.encode('utf-8'))
    # Windows can briefly lock the target or the temp file (indexer / antivirus): retry the replace a few times.
    import time
    for attempt in range(10):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 9:
                raise
            time.sleep(0.3 * (attempt + 1))


def to_lf(text):
    return text.replace('\r\n', '\n').replace('\r', '\n')


# ---------------------------------------------------------------------------
# Block replacement helpers (write_matrix.py / write_sequence.py)
# ---------------------------------------------------------------------------

# A generated block ends at the next heading, a '---' separator line or an HTML comment marker.
TERMINATOR_RE = re.compile(r'^(?:#{1,6}[ \t]|---[ \t]*$|<!--)', re.M)


def region_end(text, pos):
    """Start index of the first terminator line at/after `pos` (a line start), else len(text)."""
    m = TERMINATOR_RE.search(text, pos)
    return m.start() if m else len(text)


def trim_back(text, start, end):
    """Move `end` backwards over trailing blanks/newlines (never before `start`)."""
    while end > start and text[end - 1] in ' \t\n':
        end -= 1
    return end


def next_line_start(text, pos):
    i = text.find('\n', pos)
    return len(text) if i < 0 else i + 1


# ---------------------------------------------------------------------------
# Small text utilities
# ---------------------------------------------------------------------------

def is_dash(cell):
    return cell.strip() in DASHES


def split_row(line):
    """Split a markdown table row into stripped cells (cells never contain '|')."""
    s = line.strip()
    if s.startswith('|'):
        s = s[1:]
    if s.endswith('|'):
        s = s[:-1]
    return [c.strip() for c in s.split('|')]


def is_separator_row(cells):
    return bool(cells) and all(SEP_CELL_RE.match(c.strip()) for c in cells)


def split_top(text, sep=','):
    """Split on `sep` at bracket depth 0 over (), <>, [], {}."""
    parts, depth, cur = [], 0, []
    for ch in text:
        if ch in '(<[{':
            depth += 1
        elif ch in ')>]}':
            depth = max(0, depth - 1)
        if ch == sep and depth == 0:
            parts.append(''.join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    tail = ''.join(cur).strip()
    if tail or parts:
        parts.append(tail)
    return [p for p in parts if p != ''] if text.strip() else []


def norm_type(t):
    return re.sub(r'\s+', '', t or '')


def inner_types(t):
    """All generic type arguments of `t`, recursively (Flow<List<A>> -> List<A>, A)."""
    out = []
    t = norm_type(t)
    if '<' in t and t.endswith('>'):
        inner = t[t.index('<') + 1:-1]
        for part in split_top(inner):
            out.append(part)
            out.extend(inner_types(part))
    return out


def infer_type(text):
    """INIT / EXIT / MAIN / ALTERNATE / EDGE / EXCEPTION / UNKNOWN from an ID or heading."""
    u = (text or '').upper()
    if re.search(r'(^|[_\s])INIT([_\s]|$)|INITIALI[SZ]ATION', u):
        return 'INIT'
    if re.search(r'(^|[_\s])EXIT([_\s]|$)', u):
        return 'EXIT'
    if 'SC_MAIN' in u or 'MAIN SCENARIO' in u:
        return 'MAIN'
    if 'SC_ALTERNATE' in u or 'ALTERNATE SCENARIO' in u:
        return 'ALTERNATE'
    if 'SC_EDGE' in u or 'EDGE SCENARIO' in u:
        return 'EDGE'
    if 'SC_EXCEPTION' in u or 'EXCEPTION SCENARIO' in u:
        return 'EXCEPTION'
    return 'UNKNOWN'


def iter_lines(lines):
    """Yield (index, line, in_fence); fenced code blocks are flagged so callers can skip them."""
    fence = None
    for i, line in enumerate(lines):
        s = line.lstrip()
        if fence is None and (s.startswith('```') or s.startswith('~~~')):
            fence = s[:3]
            yield i, line, True
            continue
        if fence is not None:
            if s.startswith(fence):
                fence = None
            yield i, line, True
            continue
        yield i, line, False


# ---------------------------------------------------------------------------
# Kotlin signature parsing (SAD section 2.4)
# ---------------------------------------------------------------------------

_SIG_HEAD_RE = re.compile(r'^\s*((?:(?:suspend|fun)\s+)*)([A-Za-z_]\w*)\.([A-Za-z_]\w*)\s*(.*)$', re.S)


def parse_signature(spec):
    """
    Parse "`[suspend ]Class.method(p: T, q: U): R`" -> dict or None.
    dict: cls, method, suspend, params[(name, type)], ret (str|None), has_parens
    """
    s = spec.strip().strip('`').strip()
    m = _SIG_HEAD_RE.match(s)
    if not m:
        return None
    mods, cls, method, rest = m.group(1), m.group(2), m.group(3), m.group(4).strip()
    params, ret, has_parens = [], None, False
    if rest.startswith('('):
        has_parens = True
        depth, end = 0, None
        for i, ch in enumerate(rest):
            if ch in '(<[{':
                depth += 1
            elif ch in ')>]}':
                depth -= 1
                if depth == 0:
                    end = i
                    break
        if end is None:
            return None
        for p in split_top(rest[1:end]):
            if ':' in p:
                pn, pt = p.split(':', 1)
                pt = pt.split('=', 1)[0]
                params.append((pn.strip(), pt.strip()))
            else:
                params.append((p.strip(), ''))
        tail = rest[end + 1:].strip()
        if tail.startswith(':'):
            ret = tail[1:].strip() or None
    elif rest.startswith(':'):
        ret = rest[1:].strip() or None
    return {'cls': cls, 'method': method, 'suspend': 'suspend' in mods,
            'params': params, 'ret': ret, 'has_parens': has_parens}


# ---------------------------------------------------------------------------
# T-SEQ blocks
# ---------------------------------------------------------------------------

class Row(object):
    __slots__ = ('line', 'cells', 'n', 'frm', 'to', 'msg', 'args', 'kind', 'frag', 'note')

    def __init__(self, line, cells):
        self.line = line
        self.cells = cells
        (self.n, self.frm, self.to, self.msg, self.args,
         self.kind, self.frag, self.note) = (cells + [''] * 8)[:8]

    @property
    def fragment_only(self):
        return is_dash(self.msg) and is_dash(self.frm) and is_dash(self.to)


class SeqBlock(object):
    def __init__(self, seq_id, title, scenario, line):
        self.id = seq_id
        self.title = title
        self.scenario = scenario
        self.line = line                 # 1-based line of the "#### Sequence:" header
        self.header_text = ''
        self.participants = []           # [(pid, name)]
        self.participants_line = None
        self.input_states_raw = None
        self.input_states = []           # [(component, state)]
        self.system_state = None
        self.table_header = None
        self.table_header_line = None
        self.has_separator = False
        self.rows = []
        self.parse_errors = []           # [(line, message)]
        self.section = ''                # e.g. "3.1.2.1 Main Scenario"
        self.section_type = 'UNKNOWN'
        self.seq_id_line = None          # 1-based line of preceding "**Sequence ID:**"
        self.seq_id_value = None

    @property
    def participant_names(self):
        return [n for _p, n in self.participants]


def parse_states(raw):
    out = []
    for part in (raw or '').split(';'):
        part = part.strip()
        if not part:
            continue
        if '=' in part:
            k, v = part.split('=', 1)
            out.append((k.strip(), v.strip()))
        else:
            out.append((part, ''))
    return out


def parse_participants(raw):
    out = []
    for token in re.split(r'\s*[·•;]\s*|\s{2,}', raw.strip()):
        token = token.strip().strip(',')
        if not token:
            continue
        m = re.match(r'^(P\d+)\s*=\s*(.+)$', token)
        out.append((m.group(1), m.group(2).strip()) if m else ('', token))
    return out


def parse_seq_block(lines, h):
    """Parse the T-SEQ block whose header is lines[h]."""
    m = SEQ_HEADER_RE.match(lines[h])
    rest = m.group('rest')
    sc = SCENARIO_TAG_RE.search(rest)
    scenario = sc.group('sc').strip() if sc else ''
    title = SCENARIO_TAG_RE.sub('', rest).strip() if sc else rest
    title = re.sub(r'^(?:[—–]|--?)\s*', '', title).strip()
    blk = SeqBlock(m.group('id'), title, scenario, h + 1)
    blk.header_text = lines[h]
    i = h + 1
    table_started = False
    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if not table_started:
            if s == '':
                i += 1
                continue
            if s.startswith('Participants:'):
                blk.participants = parse_participants(s[len('Participants:'):])
                blk.participants_line = i + 1
                i += 1
                continue
            if s.startswith('Input States:'):
                blk.input_states_raw = s[len('Input States:'):].strip()
                blk.input_states = parse_states(blk.input_states_raw)
                i += 1
                continue
            if s.startswith('System State:'):
                blk.system_state = s[len('System State:'):].strip()
                i += 1
                continue
            if s.startswith('|'):
                table_started = True
                continue
            break                           # block ended before any table
        # inside the table
        if not s.startswith('|'):
            break
        cells = split_row(s)
        if blk.table_header is None:
            blk.table_header = cells
            blk.table_header_line = i + 1
        elif not blk.has_separator and is_separator_row(cells):
            blk.has_separator = True
        else:
            blk.rows.append(Row(i + 1, cells))
        i += 1
    return blk


# ---------------------------------------------------------------------------
# SAD model
# ---------------------------------------------------------------------------

class Iface(object):
    def __init__(self, no, package, spec, sig, provider, consumer, origin, line):
        self.no, self.package, self.spec, self.sig = no, package, spec, sig
        self.provider, self.consumer, self.origin, self.line = provider, consumer, origin, line


class SadModel(object):
    def __init__(self, path):
        self.path = path
        self.lines = []
        self.components = {}          # name -> {'id','layer','type','kind'}   (2.2 MAIN + RELATED)
        self.comps_21 = {}            # name -> layer   (2.1 T-CMP components)
        self.rel_pairs = set()        # frozenset({a, b})  from 2.3
        self.rel_pairs_21 = set()     # from 2.1 relationships (fallback)
        self.registry = {}            # (cls, method) -> [Iface]
        self.blocks = []              # [SeqBlock]
        self.seq_markers = {}         # seq_id -> {'line','scenario','section','type'}
        self.matrix_markers = {}      # scenario_id -> line
        self.scenario_ids = {}        # scenario_id -> line  (filled matrices)
        self.seq_id_lines = {}        # seq_id -> [lines]
        self.errors = []              # model-level parse problems [(line, msg)]


def _find_tables(lines, start, end):
    """Markdown tables in lines[start:end] -> [(header_cells, [(lineno, cells)])]."""
    tables, i = [], start
    while i < end:
        if lines[i].lstrip().startswith('|'):
            block = []
            while i < end and lines[i].lstrip().startswith('|'):
                block.append((i + 1, split_row(lines[i])))
                i += 1
            if len(block) >= 2 and is_separator_row(block[1][1]):
                tables.append((block[0][1], block[2:]))
            continue
        i += 1
    return tables


def _col(header, *names):
    """Column index by header name: exact match first, then header-starts-with."""
    low = [h.strip().lower() for h in header]
    for n in names:
        if n in low:
            return low.index(n)
    for n in names:
        for i, h in enumerate(low):
            if h.startswith(n):
                return i
    return None


def _cell(cells, idx):
    return cells[idx].strip() if idx is not None and idx < len(cells) else ''


def _split_names(cell):
    return [x.strip().strip('`') for x in re.split(r'\s*[,/;]\s*|\s+and\s+', cell) if x.strip()]


def _section_end(lines, start):
    """First heading line after `start` (any level) or EOF."""
    for j in range(start + 1, len(lines)):
        if HEADING_RE.match(lines[j]):
            return j
    return len(lines)


def parse_sad(path):
    text, _eol, _bom = read_text(path)
    return parse_sad_text(text, path)


def parse_sad_text(text, path='<memory>'):
    model = SadModel(path)
    lines = text.split('\n')
    model.lines = lines
    n = len(lines)

    # headings (outside code fences)
    headings = []                      # (idx, level, number|None, title)
    for i, line, fenced in iter_lines(lines):
        if fenced:
            continue
        m = NUM_HEADING_RE.match(line)
        if m:
            headings.append((i, len(m.group(1)), m.group(2), m.group(3)))
            continue
        m = HEADING_RE.match(line)
        if m:
            headings.append((i, len(m.group(1)), None, m.group(2)))

    by_num = {}
    for idx, lvl, num, title in headings:
        if num and num not in by_num:
            by_num[num] = (idx, lvl, title)

    # ---- 2.1 T-CMP -------------------------------------------------------
    if '2.1' in by_num:
        s = by_num['2.1'][0]
        e = n
        for idx, lvl, _num, _t in headings:
            if idx > s and lvl <= by_num['2.1'][1]:
                e = idx
                break
        for hdr, rows in _find_tables(lines, s, e):
            ci_name = _col(hdr, 'tên', 'name', 'component name')
            ci_layer = _col(hdr, 'layer')
            ci_from, ci_to = _col(hdr, 'from'), _col(hdr, 'to')
            if ci_from is not None and ci_to is not None:
                for _ln, cells in rows:
                    a, b = _cell(cells, ci_from), _cell(cells, ci_to)
                    if a and b and a != b:
                        model.rel_pairs_21.add(frozenset((a, b)))
            elif ci_name is not None:
                for _ln, cells in rows:
                    nm = _cell(cells, ci_name)
                    if nm:
                        model.comps_21[nm] = _cell(cells, ci_layer)

    # ---- 2.2.1 MAIN components -------------------------------------------
    for idx, lvl, num, title in headings:
        if num and re.match(r'^2\.2\.1\.\d+$', num):
            name = re.sub(r'\s*\(.*\)\s*$', '', title)
            name = re.split(r'\s+[—–-]\s+', name)[0].strip()
            info = {'id': '', 'layer': '', 'type': '', 'kind': 'MAIN', 'line': idx + 1}
            end = _section_end(lines, idx)
            for hdr, rows in _find_tables(lines, idx, end):
                if [h.strip().lower() for h in hdr[:2]] == ['item', 'value']:
                    for _ln, cells in rows:
                        key = cells[0].strip().lower() if cells else ''
                        val = _cell(cells, 1)
                        if key == 'component id':
                            info['id'] = val
                        elif key == 'layer':
                            info['layer'] = val
                        elif key == 'type':
                            info['type'] = val
                    break
            model.components[name] = info

    # ---- 2.2.2 RELATED components -----------------------------------------
    if '2.2.2' in by_num:
        s = by_num['2.2.2'][0]
        e = _section_end(lines, s)
        for hdr, rows in _find_tables(lines, s, e):
            ci_name = _col(hdr, 'component name', 'name', 'component')
            ci_id = _col(hdr, 'component id', 'id')
            ci_layer = _col(hdr, 'layer')
            if ci_name is None:
                continue
            for _ln, cells in rows:
                nm = _cell(cells, ci_name)
                if nm and nm not in model.components:
                    model.components[nm] = {'id': _cell(cells, ci_id), 'layer': _cell(cells, ci_layer),
                                            'type': '', 'kind': 'RELATED', 'line': _ln}
            break

    # ---- 2.3 relationships --------------------------------------------------
    if '2.3' in by_num:
        s = by_num['2.3'][0]
        e = _section_end(lines, s)
        for hdr, rows in _find_tables(lines, s, e):
            ci_s = _col(hdr, 'source component', 'source', 'from')
            ci_t = _col(hdr, 'target component', 'target', 'to')
            if ci_s is None or ci_t is None:
                continue
            for _ln, cells in rows:
                a, b = _cell(cells, ci_s), _cell(cells, ci_t)
                if a and b and a != b:
                    model.rel_pairs.add(frozenset((a, b)))
            break

    # ---- 2.4 interface registry -------------------------------------------
    if '2.4' in by_num:
        s = by_num['2.4'][0]
        e = _section_end(lines, s)
        for hdr, rows in _find_tables(lines, s, e):
            ci_spec = _col(hdr, 'interface specification', 'interface')
            if ci_spec is None:
                continue
            ci_no, ci_pkg = _col(hdr, 'no.', 'no'), _col(hdr, 'package name', 'package')
            ci_prov, ci_cons = _col(hdr, 'provider component', 'provider'), _col(hdr, 'consumer component', 'consumer')
            ci_org = _col(hdr, 'origin')
            for ln, cells in rows:
                spec = _cell(cells, ci_spec)
                sig = parse_signature(spec)
                if not sig:
                    model.errors.append((ln, '2.4 row: cannot parse Interface Specification "%s" '
                                             '(expected [suspend ]Class.method(p: T): R)' % spec))
                    continue
                iface = Iface(_cell(cells, ci_no), _cell(cells, ci_pkg), spec, sig,
                              _split_names(_cell(cells, ci_prov)), _split_names(_cell(cells, ci_cons)),
                              _cell(cells, ci_org), ln)
                model.registry.setdefault((sig['cls'], sig['method']), []).append(iface)
            break

    # ---- 3.x scan: sequence blocks, markers, IDs ------------------------------
    ctx = {}                            # level -> (number, title)
    last_scenario_ref = ''
    for i, line, fenced in iter_lines(lines):
        if fenced:
            continue
        hm = NUM_HEADING_RE.match(line)
        if hm:
            lvl = len(hm.group(1))
            ctx[lvl] = (hm.group(2), hm.group(3))
            for deeper in [k for k in ctx if k > lvl]:
                del ctx[deeper]
            continue
        m = SCENARIO_ID_LINE_RE.match(line.strip())
        if m:
            model.scenario_ids[m.group('id')] = i + 1
            last_scenario_ref = m.group('id')
            continue
        m = MATRIX_MARKER_RE.match(line)
        if m:
            model.matrix_markers[m.group('id')] = i + 1
            last_scenario_ref = m.group('id')
            continue
        m = SEQ_ID_LINE_RE.match(line.strip())
        if m:
            model.seq_id_lines.setdefault(m.group('id'), []).append(i + 1)
            continue
        m = SEQ_MARKER_RE.match(line)
        if m:
            sec_type, sec_txt = 'UNKNOWN', ''
            for lvl in sorted(ctx):
                num, title = ctx[lvl]
                t = infer_type(title)
                if t != 'UNKNOWN':
                    sec_type, sec_txt = t, '%s %s' % (num, title)
            model.seq_markers[m.group('id')] = {
                'line': i + 1, 'scenario': last_scenario_ref, 'section': sec_txt, 'type': sec_type}
            continue
        if SEQ_HEADER_RE.match(line):
            blk = parse_seq_block(lines, i)
            sec_type, sec_txt = 'UNKNOWN', ''
            for lvl in sorted(ctx):
                num, title = ctx[lvl]
                t = infer_type(title)
                if t != 'UNKNOWN':
                    sec_type, sec_txt = t, '%s %s' % (num, title)
            blk.section, blk.section_type = sec_txt, sec_type
            # preceding "**Sequence ID:**" line (skipping blank lines)
            j = i - 1
            while j >= 0 and lines[j].strip() == '':
                j -= 1
            if j >= 0:
                pm = SEQ_ID_LINE_RE.match(lines[j].strip())
                if pm:
                    blk.seq_id_line, blk.seq_id_value = j + 1, pm.group('id')
            model.blocks.append(blk)
    return model


def block_type(blk):
    """INIT/MAIN/... of a sequence block, from scenario ID first, then ID, then SAD section."""
    for text in (blk.scenario, blk.id):
        t = infer_type(text)
        if t != 'UNKNOWN':
            return t
    return blk.section_type
