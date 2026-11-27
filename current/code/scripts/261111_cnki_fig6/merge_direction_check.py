"""Figure 6 지표 71개의 원저자 방향 대조 결과를 한 표로 합친다 (261112j, 검토 261111 §4.4 5항).

입력: results/runs/2611/261111_cnki_fig6/direction_check/
  endpoints_71.csv (보충표 CSV 에서 실험·표·지표 단위로 뽑은 71행, gap 방향 포함)
  yan2017.csv, lilei2014.csv, liu2014_2017.csv, nie2022.csv, jin2017.csv
  (논문별 원문 정독 결과. sonnet 에이전트가 기재, 불일치 행은 아래 VERIFIED 에서 직접 대조)
출력: results/final/261112_fig6_cnki_supp/endpoint_direction_check.csv
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
D = ROOT / 'results/runs/2611/261111_cnki_fig6/direction_check'
OUT = ROOT / 'results/final/261112_fig6_cnki_supp/endpoint_direction_check.csv'
FT = 'results/runs/2611/261111_cnki_cui_like/ft/'
FILES = {
    'yan2017.csv': FT + 'cnki_Yan2017_TaorenDahuang_RSM.txt',
    'lilei2014.csv': FT + 'cnki_LiLei2014_Zhizibaipi_thesis.txt',
    'nie2022.csv': FT + 'cnki_Nie2022_JinquegenShenxiao_thesis.txt',
    'jin2017.csv': FT + 'cnki_Jin2017_DangguiHonghua_thesis.txt',
}

# 에이전트가 agree=unknown 으로 둔 행을 원문으로 직접 대조한 결과.
VERIFIED = {
    ('表4', 'leptin'): (
        'yes',
        '결과·고찰은 黄芪、葛根 이 LEP 을 提升 하고 黄芪 가 LEP 을 改善 한다고 기재(ly 124, 1126-1127, 1134). '
        '표4 의 약 group LEP 은 모두 model(6.41)보다 높다(7.13, 8.50, 8.74). '
        '결론 문장(ly 156, 1207, 1226)만 降低…LEP 으로 기재해 표와 맞지 않는다. 원저자 방향은 up 으로 판정.'),
    ('表2-1-1', 'Reduced viscosity, high shear'): (
        'not_stated',
        '쪽 이미지 p-050(표2-1-1) 대조: 본문(jin 2214-2239)의 WBRV 降低 서술 group(DG6, GH1:1(6), GH2:3(7), GH1:4(8), GH1:4(4), '
        'GH1:2(8), GH2:1(3), GH3:2(3))은 모두 WBRVL 열에만 * 가 있고 WBRVH 열에는 어느 group 에도 * 가 없다. '
        'model 상승 목록(2214)도 WBRVL 만 기재. 따라서 본문의 WBRV 는 WBRVL 이고, WBRVH 의 원저자 방향은 미기재.'),
    ('表2-1-1', 'Reduced viscosity, low shear'): (
        'yes',
        '쪽 이미지 p-050 대조: 본문의 WBRV 降低 서술 group 이 WBRVL 열의 * 와 일치하고, model 상승 목록(2214)에 WBRVL 이 있다.'),
}


def liu_source(row):
    return FT + ('cnki_LiuQian2017_HuangqiGegen_thesis.txt' if row['table'].startswith('刘倩')
                 else 'cnki_LiuYe2014_HuangqiGegen_thesis.txt')


def main():
    base = list(csv.DictReader(open(D / 'endpoints_71.csv', encoding='utf-8')))
    global PRINTED
    PRINTED = {(b['table'], b['endpoint_printed']): b['endpoint'] for b in base if 'Jin2017' in b['source_text']}
    assert len(PRINTED) == 17
    found = {}
    for fn, src in list(FILES.items()) + [('liu2014_2017.csv', None)]:
        for r in csv.DictReader(open(D / fn, encoding='utf-8')):
            s = src or liu_source(r)
            ep = r['endpoint']
            if fn == 'jin2017.csv':  # Jin 행은 원문 약어(endpoint_printed)로 기재됨
                ep = PRINTED[(r['table'], ep)]
            k = (s, r['table'], ep)
            assert k not in found, k
            found[k] = r
    rows = []
    for b in base:
        k = (b['source_text'], b['table'], b['endpoint'])
        r = found.pop(k)
        assert r['gap_direction'] == b['gap_direction'], k
        agree, vnote = r['agree'], ''
        v = VERIFIED.get((b['table'], b['endpoint']))
        if v:
            agree, vnote = v
        rows.append(dict(panel=b['panel'], source_text=b['source_text'], table=b['table'], endpoint=b['endpoint'],
                         endpoint_printed=b['endpoint_printed'], mean_normal=b['mean_normal'], mean_model=b['mean_model'],
                         gap_direction=b['gap_direction'], author_direction_agent=r['author_direction'], basis=r['basis'],
                         quote_zh=r['quote_zh'], quote_ko_literal=r['quote_ko_literal'], line=r['line'],
                         agree_agent=r['agree'], note_agent=r['note'], agree_final=agree, verified_note=vnote))
    assert not found, found
    assert len(rows) == 71
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(len(rows), Counter(r['agree_final'] for r in rows), Counter(r['agree_agent'] for r in rows))


if __name__ == '__main__':
    main()
