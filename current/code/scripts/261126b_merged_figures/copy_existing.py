"""Copy the unchanged figures (1, 2, 3, A1) into manuscript_261126b and record every source."""
import json
import shutil

from common import ROOT, OUT, sha

FIGURES = ROOT / 'obsidian/99_Assets/figures'
UNCHANGED = {'Figure 1': ('manuscript_261110/figure_1.png', 'figure_1.png'),
             'Figure 2': ('manuscript_261110/figure_2.png', 'figure_2.png'),
             'Figure 3': ('manuscript_261110/figure_3.png', 'figure_3.png'),
             'Figure A1': ('manuscript_261126/figure_A1.png', 'figure_A1.png')}
MERGED = {'Figure 4': ('figure_4.png', 'code/scripts/261126b_merged_figures/figure4.py',
                       'former Figure 4a, 4d, 4e and former Figure 6b-g'),
          'Figure 5': ('figure_5.png', 'code/scripts/261126b_merged_figures/figure5.py',
                       'former Figure 4f, 4g and former Figure 7a-d')}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    images = []
    for label, (source, name) in UNCHANGED.items():
        shutil.copyfile(FIGURES / source, OUT / name)
        assert sha(FIGURES / source) == sha(OUT / name)
        images.append(dict(label=label, source=f'obsidian/99_Assets/figures/{source}',
                           exported=f'obsidian/99_Assets/figures/manuscript_261126b/{name}',
                           sha256=sha(OUT / name), changed=False))
    for label, (name, script, content) in MERGED.items():
        images.append(dict(label=label, source=script, content=content,
                           exported=f'obsidian/99_Assets/figures/manuscript_261126b/{name}',
                           sha256=sha(OUT / name), changed=True))
    images.sort(key=lambda item: item['label'])
    (OUT / 'sources.json').write_text(json.dumps(dict(
        manuscript='obsidian/01_Paper/통합 원고 재구성안 261126b 본초 추가의 평균-분산 평가 틀.md',
        plan='obsidian/06_Plans/PLAN 261126g 교수님 피드백 반영 본문 축소 및 3질문 재구성.md',
        images=images), ensure_ascii=False, indent=2) + '\n')
    print(len(images), 'figures recorded')


if __name__ == '__main__':
    main()
