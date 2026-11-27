"""Read preserved complete supplementary tables and publisher XML afresh."""
from pathlib import Path
import hashlib
import json
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
from lxml import etree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROVENANCE = ROOT / 'obsidian/99_Assets/research_deliveries/20261006_lianhua_provenance'
ORIGINAL = PROVENANCE / 'extracted/Lianhua_Provenance_Evidence_20261006/original'
CORE = ROOT / ('obsidian/99_Assets/research_deliveries/20261003_net_pharm/05_extracted/core/'
               'Herbal_Formula_Complete_Numeric_Reproducibility_Core_20261002/'
               'Herbal_Formula_Reproducibility_Core/cases/lianhua_qingwen_2021')
PREVIOUS = ROOT / 'results/final/261006_candidate_verification'
FEATURES = ['chlorogenic_acid', 'rutin', 'forsythoside_A', 'phillyrin',
            'isochlorogenic_acid_C', 'isochlorogenic_acid_B', 'caffeic_acid']
NAMES = ['chlorogenic acid', 'rutin', 'forsythoside A', 'phillyrin',
         'isochlorogenic acid C', 'isochlorogenic acid B', 'caffeic acid']
PAIR = (2, 5)
RESPONSE = 'potency_PT_U_per_ug_as_printed'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_source(output):
    docx = ORIGINAL / 'DataSheet1.docx'
    expected = 'c9a124d770ddf82bbbdc5a736b951c031417b8bbd87e43ee220b20e30e5e24b6'
    assert sha(docx) == expected
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    with ZipFile(docx) as archive:
        tree = ET.fromstring(archive.read('word/document.xml'))
    rows = []
    for row in tree.findall('.//w:tbl', ns)[2].findall('w:tr', ns):
        rows.append([''.join(t.text or '' for t in cell.findall('.//w:t', ns)).strip()
                     for cell in row.findall('w:tc', ns)])
    assert len(rows) == 41 and len(rows[0]) == 8
    assert all('mg/g' in label.replace(' ', '') for label in rows[0][1:])
    x = pd.DataFrame([[row[0]] + [float(v) for v in row[1:]] for row in rows[1:]],
                     columns=['sample_id'] + FEATURES).set_index('sample_id')
    xml = etree.parse(str(ORIGINAL / 'source.xml'))
    ys = []
    for row in xml.xpath('//table-wrap[@id="T3"]//tbody/tr'):
        cells = [''.join(c.itertext()).strip() for c in row]
        assert len(cells) == 8
        for start in [0, 4]:
            values = [np.nan if v in ['—', '–', ''] else float(v.replace(',', ''))
                      for v in cells[start+1:start+4]]
            ys.append([cells[start]] + values)
    y = pd.DataFrame(ys, columns=['sample_id', 'relative_potency_R_as_printed',
                                 'FL_percent_column_as_printed', RESPONSE]).set_index('sample_id')
    data = x.join(y).sort_index()
    assert data.index.tolist() == [f'S{i:02d}' for i in range(1, 41)]
    assert data[FEATURES + [RESPONSE]].notna().all().all()
    assert data.index.is_unique
    old = pd.read_csv(PREVIOUS / 'lq_40_analysis_rows.csv').set_index('sample_id')
    np.testing.assert_allclose(data[old.columns], old.loc[data.index], atol=1e-12,
                               rtol=1e-12, equal_nan=True)
    data.to_csv(output / 'published_measurements.csv')
    source_files = [docx, ORIGINAL / 'source.xml', PREVIOUS / 'lq_40_analysis_rows.csv',
                    CORE / 'extra_checks.json', CORE / 'Lianhua_bootstrap_independent_checks.json',
                    HERE / 'analysis_plan.json']
    audit = dict(chemistry_table='Supplementary Table S3', chemistry_values=280,
                 response_table='Table 3', response_rows=40, current_source_comparison=True,
                 prior_input_numeric_max_difference=0.0, figure_digitization=False,
                 missing_R_and_FL=['S40'], missing_analysis_values=0,
                 docx_sha256=expected,
                 files=[dict(path=str(p.relative_to(ROOT)), sha256=sha(p)) for p in source_files])
    (output / 'source_record.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2))
    return data
