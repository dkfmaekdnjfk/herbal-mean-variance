"""Enumerate finite observed-dose changes in Shi2013 Supplementary Table 1."""
import argparse
import hashlib
import itertools
import json
import re
import subprocess
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'obsidian/99_Assets/papers/261020_shi2013/1-s2.0-S002432051300533X-mmc1.doc'
OUT = ROOT / 'results/final/261020_shi2013'
BER = [0, 1, 5, 10, 15, 30]
PHASES = ['G0_G1', 'G2_M', 'S']
HALF_LAST_DIGIT = D('0.005')
EXPECTED_SHA = 'a1aef9610a31ddff1be6d6ec52ae7e6a73bcddd3a3d7dda5da4c06fd8242a79a'


def read_source():
    """Extract printed table cells, preserving group labels and decimal strings."""
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == EXPECTED_SHA
    text = subprocess.check_output(['textutil', '-convert', 'txt', '-stdout', str(SOURCE)], text=True)
    assert 'cell cycle distribution of AGS cells after treated for 24 h' in text
    block = text.split('Groups\n', 1)[1].split('\nFig.1', 1)[0]
    pattern = r'(Control|Ber \d+ μM(?:\+ Evo 45 μM)?|Evo 45 μM)\s+(\d+\.\d+)\s*%\s+(\d+\.\d+)\s*%\s+(\d+\.\d+)\s*%'
    matches = re.findall(pattern, block)
    assert len(matches) == 12
    rows = []
    for expected_evo in [0, 45]:
        for dose in BER:
            group, *cells = matches[len(rows)]
            expected_group = ('Control' if dose == 0 else f'Ber {dose} μM') if expected_evo == 0 else (
                'Evo 45 μM' if dose == 0 else f'Ber {dose} μM+ Evo 45 μM')
            assert group == expected_group, (group, expected_group)
            values = dict(zip(PHASES, map(D, cells)))
            assert abs(sum(values.values()) - 100) <= D('0.01')
            rows.append(dict(group=group, berberine_uM=dose, evodiamine_uM=expected_evo,
                             printed_percent=dict(zip(PHASES, cells))))
    return rows


def path_details(first, second, joint):
    """Describe telescoping differences, not an independent mechanistic test."""
    assert first + second == joint
    opposing = first * second < 0
    margin = min(abs(first), abs(second)) - abs(joint)
    return dict(first_pp=first, second_pp=second, opposing=opposing,
                joint_smaller_than_both=opposing and margin > 0,
                smaller_than_both_margin_pp=margin,
                # Conservative last-digit bounds, not sampling uncertainty.
                smaller_than_both_survives_rounding=opposing and margin > D('0.02'))


def analyze(source_rows):
    rectangles, axes = [], []
    for phase in PHASES:
        f = {(r['berberine_uM'], r['evodiamine_uM']): D(r['printed_percent'][phase]) for r in source_rows}
        for low, high in itertools.combinations(BER, 2):
            f00, f10, f01, f11 = [f[x] for x in [(low, 0), (high, 0), (low, 45), (high, 45)]]
            db0, db45, de_low, de_high = f10-f00, f11-f01, f01-f00, f11-f10
            interaction = db45-db0
            assert interaction == de_high-de_low
            common = dict(phase=phase, berberine_low_uM=low, berberine_high_uM=high,
                          values_percent=[f00, f10, f01, f11],
                          ber_change_evo0_pp=db0, ber_change_evo45_pp=db45,
                          evo_change_ber_low_pp=de_low, evo_change_ber_high_pp=de_high,
                          interaction_pp=interaction,
                          interaction_rounding_bound_pp=D('0.02'))
            # Two diagonals of each observed rectangle; reverse directions are redundant.
            for mode in ['both_increase', 'ber_increase_evo_decrease']:
                if mode == 'both_increase':
                    ber_only, evo_only, joint = db0, de_low, f11-f00
                    first_ber = path_details(db0, de_high, joint)
                    first_evo = path_details(de_low, db45, joint)
                    expected_joint = ber_only + evo_only + interaction
                    start, end = [low, 0], [high, 45]
                else:
                    ber_only, evo_only, joint = db45, -de_low, f10-f01
                    first_ber = path_details(db45, -de_high, joint)
                    first_evo = path_details(-de_low, db0, joint)
                    expected_joint = ber_only + evo_only - interaction
                    start, end = [low, 45], [high, 0]
                assert joint == expected_joint
                rectangles.append(dict(
                    **common, direction=mode, start_uM=start, end_uM=end,
                    ber_only_from_start_pp=ber_only, evo_only_from_start_pp=evo_only,
                    sum_of_separate_changes_pp=ber_only+evo_only, joint_pp=joint,
                    common_start_opposing=ber_only*evo_only < 0,
                    common_start_joint_smaller_than_both=(ber_only*evo_only < 0 and
                                                         abs(joint) < min(abs(ber_only), abs(evo_only))),
                    first_ber=first_ber, first_evo=first_evo,
                    both_orders_opposing=first_ber['opposing'] and first_evo['opposing'],
                    joint_rounding_bound_pp=D('0.01'),
                ))
            for evo, delta in [(0, db0), (45, db45)]:
                axes.append(dict(phase=phase, changed='berberine', fixed_evodiamine_uM=evo,
                                 low_uM=low, high_uM=high, change_pp=delta,
                                 finite_difference_pp_per_uM=delta/D(high-low),
                                 rounding_bound_pp=D('0.01')))
        for ber in BER:
            delta = f[(ber, 45)]-f[(ber, 0)]
            axes.append(dict(phase=phase, changed='evodiamine', fixed_berberine_uM=ber,
                             low_uM=0, high_uM=45, change_pp=delta,
                             finite_difference_pp_per_uM=delta/D(45), rounding_bound_pp=D('0.01')))
    assert len(rectangles) == 90 and len(axes) == 108
    return rectangles, axes


def summary(rows):
    out = {}
    for phase in PHASES:
        out[phase] = {}
        for mode in ['both_increase', 'ber_increase_evo_decrease']:
            selected = [r for r in rows if r['phase'] == phase and r['direction'] == mode]
            out[phase][mode] = dict(
                rectangles=len(selected),
                common_start_opposing=sum(r['common_start_opposing'] for r in selected),
                common_start_joint_smaller_than_both=sum(r['common_start_joint_smaller_than_both'] for r in selected),
                both_orders_opposing=sum(r['both_orders_opposing'] for r in selected),
                either_order_joint_smaller_than_both=sum(
                    r['first_ber']['joint_smaller_than_both'] or r['first_evo']['joint_smaller_than_both'] for r in selected),
                joint_range_pp=[min(r['joint_pp'] for r in selected), max(r['joint_pp'] for r in selected)],
                intervals_both_orders_opposing=[
                    [r['berberine_low_uM'], r['berberine_high_uM']] for r in selected if r['both_orders_opposing']],
            )
    return out


def all_tables(rows):
    """One row per rectangle: all axis changes and both diagonal changes."""
    lines = ['# Shi2013 보충 Table 1의 전체 농도 구간 비교', '',
             '단위: 농도 μM, 반응 차이 %p. 관측한 12개 처리 조건의 차이이며 반복 수와 오차는 제공되지 않았다.', '',
             'B0·B45는 evodiamine을 각각 0·45 μM로 고정한 berberine 증가의 반응 차이다. E낮음·E높음은 berberine을 각 구간의 낮은·높은 농도로 고정한 evodiamine 0→45 μM의 반응 차이다.', '',
             '동시 증가는 (낮은 berberine, 0)→(높은 berberine, 45), 반대 변화는 (낮은 berberine, 45)→(높은 berberine, 0)의 차이다. I는 B45−B0다. 구간 내부를 보간하지 않았다.', '']
    for phase in PHASES:
        lines += [f'## {phase}', '', '| berberine 증가 | B0 | B45 | E낮음 | E높음 | 동시 증가 | 반대 변화 | I |',
                  '|---|---:|---:|---:|---:|---:|---:|---:|']
        for lo, hi in itertools.combinations(BER, 2):
            selected = [r for r in rows if r['phase']==phase and r['berberine_low_uM']==lo and r['berberine_high_uM']==hi]
            r, reverse = selected
            values = [r[k] for k in ['ber_change_evo0_pp','ber_change_evo45_pp',
                                    'evo_change_ber_low_pp','evo_change_ber_high_pp','joint_pp']]
            values += [reverse['joint_pp'], r['interaction_pp']]
            lines.append('| '+f'{lo}→{hi}'+' | '+' | '.join(f'{x:+.2f}' for x in values)+' |')
        lines += ['']
    return '\n'.join(lines)


def json_text(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2,
                      default=lambda x: float(x) if isinstance(x, D) else str(x))+'\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=OUT)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit('Output exists; specify a new --output directory.')
    data = read_source()
    rows, axes = analyze(data)
    report = summary(rows)
    args.output.mkdir(parents=True)
    for name, content in [('published_table.json', data), ('comparisons.json', rows),
                          ('axis_changes.json', axes), ('summary.json', report),
                          ('source_metadata.json', dict(
                              source=str(SOURCE.relative_to(ROOT)), sha256=EXPECTED_SHA,
                              doi='10.1016/j.lfs.2013.09.010', table='Supplementary Table 1',
                              original_url='https://ars.els-cdn.com/content/image/1-s2.0-S002432051300533X-mmc1.doc',
                              time_h=24, time_discrepancy='Main methods and main Figure 2 state 48 h.',
                              unit='percentages; contrasts in percentage points',
                              repeated_measurements=None, sampling_uncertainty=None,
                              inference='Finite observed-group contrasts; no variance reduction test.',
                              half_printed_digit=HALF_LAST_DIGIT,
                          ))]:
        (args.output/name).write_text(json_text(content))
    (args.output/'all_comparisons.md').write_text(all_tables(rows)+'\n')
    print(json_text(report))


if __name__ == '__main__':
    main()
