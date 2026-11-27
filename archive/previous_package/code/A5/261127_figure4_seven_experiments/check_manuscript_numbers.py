"""Check the seven-experiment numbers printed in the manuscript against the 303-row comparison table (261127).

New file. It replaces, for the merged manuscript, the appendix check of 261126b_build_and_verify/selfcheck.py, which
reads the pre-merge appendix draft (six experiments). Nothing is recomputed from the source tables: the counts are
taken from results/final/261127_seven_experiments_supp/all_comparisons.csv (make_supp_table_seven.py).

Checked:
- Table C1 of Appendix C.1, row by row in the order of Figure 4d-j: pairs, outcomes, comparisons, comparisons on the
  reference lines (x = 0 or R = 1), range of n per group;
- the counts of sections 2.3.1 and 3.2.2 (pairs, outcomes, comparisons, on the lines, x > 0 with lower and higher
  variance and R <= 1/2, percentages) appear in the manuscript text;
- the public copy of the table, when the public package has been built, is byte-identical to the source table.

Run: python3 code/scripts/261127_figure4_seven_experiments/check_manuscript_numbers.py
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TABLE = ROOT / 'results/final/261127_seven_experiments_supp/all_comparisons.csv'
PUBLIC = ROOT / 'output/public_supplementary_repo/data/A5/261127_seven_experiments_supp/all_comparisons.csv'
MANUSCRIPT = ROOT / 'obsidian/01_Paper/통합 원고 재구성안 261126b 본초 추가의 평균-분산 평가 틀.md'


def on_line(r):
    return float(r['x_improvement']) == 0 or float(r['variance_ratio_R']) == 1


def main():
    with TABLE.open(encoding='utf-8', newline='') as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 303
    text = MANUSCRIPT.read_text(encoding='utf-8')

    # ---- Table C1
    block = text.split('Table C1. 같은 기존 본초량을 유지한 동물실험의 구성.', 1)[1]
    printed = [line for line in block.split('\n\n', 2)[1].splitlines() if line.startswith('|')][2:]
    assert len(printed) == 7, len(printed)
    for panel, line in zip('defghij', printed):
        cells = [c.strip() for c in line.strip('|').split('|')]
        records = [r for r in rows if r['panel'] == panel]
        ns = sorted({int(r[k]) for r in records for k in ('n_A', 'n_AB')})
        expected = [str(len({(r['A_dose'], r['AB_dose']) for r in records})),
                    str(len({(r['table'], r['endpoint']) for r in records})),
                    f'{len(records)} ({sum(on_line(r) for r in records)})',
                    str(ns[0]) if len(ns) == 1 else f'{ns[0]}–{ns[-1]}']
        assert cells[1:5] == expected, (panel, cells[1:5], expected)
        print(panel, cells[0], expected)

    # ---- counts of sections 2.3.1 and 3.2.2
    off = [r for r in rows if not on_line(r)]
    toward = [r for r in off if float(r['x_improvement']) > 0]
    lower = sum(float(r['variance_ratio_R']) < 1 for r in toward)
    half = sum(float(r['variance_ratio_R']) <= .5 for r in toward)
    pairs = len({(r['panel'], r['A_dose'], r['AB_dose']) for r in rows})
    outcomes = len({(r['panel'], r['table'], r['endpoint']) for r in rows})
    phrases = [f'{pairs}쌍', f'지표 {outcomes}개', f'{len(rows)}개의 비교', f'{len(rows) - len(off)}개',
               f'{len(off)}개', f'{len(toward)}개', f'{lower}개({100 * lower / len(toward):.1f}%)',
               f'{len(toward) - lower}개({100 * (len(toward) - lower) / len(toward):.1f}%)',
               f'{half}개({100 * half / len(toward):.1f}%)',
               f'{lower}/{len(toward)}({100 * lower / len(toward):.1f}%)',
               f'{half}/{len(toward)}({100 * half / len(toward):.1f}%)']
    missing = [p for p in phrases if p not in text]
    assert not missing, missing
    assert not re.search(r'동물실험 6건|비교 263개|189개|d–i', text)
    print('counts in the text:', ', '.join(phrases))

    if PUBLIC.exists():
        assert PUBLIC.read_bytes() == TABLE.read_bytes(), 'public copy differs from the source table'
        print('public copy identical')
    else:
        print('public copy not built')
    print('PASS')


if __name__ == '__main__':
    main()
