"""Renumber the animal-experiment references of the 261126b manuscript to the panel order of Figure 4 (261127).

New file. Citation parsing (protected spans, clusters) is imported from 261126b_build_and_verify/sync_refs.py.
sync_refs.synchronize numbers references by first appearance; here the first citation of the seven papers is one
cluster ([34-40], section 2.3.1), so the order inside it has to be given explicitly.

Old -> new (PLAN 261127 section 3): Li L 2014 Zhizi Baipi 35 -> 34, Yan 2017 Taoren-Dahuang 34 -> 35,
Liu Y 2014 and Liu Q 2017 Huangqi-Gegen 36, 37 unchanged, Li SZ 2004 Shenqi 40 -> 38, Nie 2022 Jinquegen 38 -> 39,
Jin 2017 Danggui-Honghua 39 -> 40.

Usage: python3 renumber_refs_panel_order.py <manuscript.md> <refs.ris> <out.md> <out.ris>
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '261126b_build_and_verify'))
import sync_refs  # noqa: E402

MAP = {35: 34, 34: 35, 36: 36, 37: 37, 40: 38, 38: 39, 39: 40}
NAMES = {34: 'Li2014', 35: 'Yan2017', 36: 'LiuY2014', 37: 'LiuQ2017', 38: 'Li2004', 39: 'Nie2022', 40: 'Jin2017'}


def cluster(ids):
    """Ascending numbers; runs of three or more as a range, as in the manuscript ([36, 37], [34-40])."""
    ids, parts, i = sorted(set(ids)), [], 0
    while i < len(ids):
        j = i
        while j + 1 < len(ids) and ids[j + 1] == ids[j] + 1:
            j += 1
        parts.append(f'{ids[i]}–{ids[j]}' if j - i >= 2 else ', '.join(str(v) for v in ids[i:j + 1]))
        i = j + 1
    return '[' + ', '.join(parts) + ']'


def main():
    source, ris_source, out, ris_out = (Path(a) for a in sys.argv[1:5])
    text, ris = source.read_text(encoding='utf-8'), ris_source.read_text(encoding='utf-8')
    changed = 0
    for match in reversed(list(sync_refs.citation_matches(text))):
        ids = sync_refs.numbers(match[1])
        if not set(ids) & set(MAP):
            continue
        new = cluster([MAP.get(n, n) for n in ids])
        changed += new != match[0]
        text = text[:match.start()] + new + text[match.end():]
    # reference list: the seven entries keep their text and are placed at their new numbers
    a, b = sync_refs.reference_span(text)
    block = text[a:b]
    entries = {int(m[1]): m[2] for m in re.finditer(r'^(\d+)\. (.*)$', block, re.M)}
    assert set(MAP) <= set(entries) and len(entries) == 41
    lines = {MAP.get(n, n): body for n, body in entries.items()}
    first = re.search(r'^\d+\. ', block, re.M).start()
    last = [m.end() for m in re.finditer(r'^\d+\. .*$', block, re.M)][-1]
    block = block[:first] + '\n'.join(f'{n}. {lines[n]}' for n in sorted(lines)) + block[last:]
    text = text[:a] + block + text[b:]
    # RIS: labels RefNN_name follow the new numbers, records in numeric order
    records = sync_refs.ris_records(ris)
    assert len(records) == 41
    moved = {}
    for old, record in records.items():
        new = MAP.get(old, old)
        if old in MAP:
            assert re.search(rf'^LB  - Ref{old:02d}_{NAMES[new]}\s*$', record, re.M), (old, new)
        moved[new] = re.sub(r'^LB  - Ref\d+_', f'LB  - Ref{new:02d}_', record, flags=re.M)
    out.write_text(text, encoding='utf-8')
    ris_out.write_text('\n\n'.join(moved[n] for n in sorted(moved)) + '\n', encoding='utf-8')
    print('clusters rewritten', changed, '| references', len(lines), '| RIS records', len(moved))


if __name__ == '__main__':
    main()
