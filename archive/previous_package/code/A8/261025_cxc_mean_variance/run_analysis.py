"""Reproduce calculations; preserve original summaries and existing analyses."""
import argparse,json,platform,sys
from pathlib import Path
import numpy as np
import scipy,pandas as pd,matplotlib
from source import ROOT,TRANS,XML,DOCX,DEFAULT_OUT,load,sha
from analysis import moments_table,all_envelopes,uncertainty

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=DEFAULT_OUT)
    p.add_argument('--draws',type=int,default=50000);p.add_argument('--seed',type=int,default=261025)
    p.add_argument('--force',action='store_true');args=p.parse_args()
    if args.out.exists() and not args.force:raise SystemExit('Output exists; choose --out or explicitly --force.')
    args.out.mkdir(parents=True,exist_ok=True)
    data,herbs,meta=load();moments=moments_table(data,meta)
    env,pairs=all_envelopes(moments)
    freq,contrasts=uncertainty(data,moments,env,args.draws,args.seed)
    for name,frame in [('endpoints',meta),('moments',moments),('selection_intervals',env),
                       ('pairwise_choices',pairs),('selection_uncertainty',freq),('contrasts',contrasts)]:
        frame.to_csv(args.out/f'{name}.csv',index=False,float_format='%.12g')
    inputs=[TRANS/'cxc_outcomes_all.csv',TRANS/'cxc_herb_design.csv',XML,DOCX,
            ROOT/'code/scripts/261001c_herb_pair_analysis/data.py',ROOT/'code/scripts/_figstyle.py']
    manifest=dict(draws=args.draws,seed=args.seed,python=sys.version,numpy=np.__version__,
        pandas=pd.__version__,scipy=scipy.__version__,matplotlib=matplotlib.__version__,platform=platform.platform(),
        input_hashes={str(x.relative_to(ROOT)):sha(x) for x in inputs},
        code_hashes={x.name:sha(x) for x in Path(__file__).parent.glob('*.py')},
        verified_source_cells=143,analysis_rows=len(moments),hypothesis='H5',
        source_unit='Independent rat groups; n=10; no individual measurements available')
    (args.out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    print(env.to_string(index=False))

if __name__=='__main__':main()
