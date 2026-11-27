"""Summarize all saved settings and derive the independent function-noise boundary."""
import json
from dataclasses import replace
import numpy as np
import pandas as pd
from run_analysis import OUT, BASE, ALPHAS, BETAS, Q, original, model


def main():
    new = pd.read_csv(OUT/'moments.csv')
    old = pd.read_csv(OUT/'existing_baseline.csv')
    frame = pd.concat([new, old], ignore_index=True)
    rows=[]
    for (variant,alpha,beta,response),g in frame.groupby(['variant','alpha','beta_max','response']):
        assert len(g)==57
        success=(g.mean_maintained==1)&(g.variance_reduced==1)
        rows.append({'variant':variant,'alpha':alpha,'beta_max':beta,'response':response,
                     'settings':len(g),'mean_maintained_count':int(g.mean_maintained.sum()),
                     'variance_reduced_count':int(g.variance_reduced.sum()),
                     'joint_count':int(success.sum()),'ratio_min':float(g.ratio.min()),
                     'ratio_max':float(g.ratio.max()),'delta_mean_min':float(g.delta_mean.min()),
                     'delta_mean_max':float(g.delta_mean.max()),
                     'joint_q_values':'|'.join(f'{v:.3f}' for v in g.loc[success,'q'].sort_values())})
    summary=pd.DataFrame(rows)
    summary.to_csv(OUT/'summary.csv',index=False)
    contrasts=[]
    for (variant,alpha,response),g in frame.groupby(['variant','alpha','response']):
        if set(g.beta_max)!={0.,.8}:
            continue
        paired=g[g.beta_max==.8].merge(g[g.beta_max==0.],on='q',suffixes=('_on','_off'),validate='one_to_one')
        for _,r in paired.iterrows():
            contrasts.append({'variant':variant,'alpha':alpha,'response':response,'q':r.q,
                'delta_mean_on_minus_off':r['mean_on']-r['mean_off'],
                'delta_var_on_minus_off':r['var_on']-r['var_off'],
                'variance_on_over_off':r['var_on']/r['var_off'],
                'on_ratio_to_A':r.ratio_on,'off_ratio_to_A':r.ratio_off})
    pd.DataFrame(contrasts).to_csv(OUT/'beta_contrasts.csv',index=False)
    # Integrate pre-function-noise C. The noise dependence below is exact algebra;
    # the moments of C are numerical integrals of the preserved nonlinear model.
    x=original.sobol(power=17,seed=261112)
    base=model.evaluate(x,replace(BASE,function_noise=0),'A')['signal']
    ma,va=float(base.mean()),float(base.var())
    threshold=[]
    for alpha in ALPHAS:
        for beta in BETAS:
            for q in Q:
                cfg=replace(BASE,uptake_max=alpha,beta_max=beta,q=float(q),function_noise=0)
                c=model.evaluate(x,cfg,'regulator')['signal']
                m,v=float(c.mean()),float(c.var())
                dv=v-va; dsecond=v+m*m-va-ma*ma
                boundary=np.sqrt(-dv/dsecond) if dv*dsecond<0 else np.nan
                threshold.append({'alpha':alpha,'beta_max':beta,'q':q,
                    'mean_C_A':ma,'mean_C_AR':m,'var_C_A':va,'var_C_AR':v,
                    'delta_var_C':dv,'delta_second_moment_C':dsecond,
                    'sigma_equality':boundary,
                    'reduction_below_boundary':int(dv<0 and dsecond>0),
                    'delta_var_G_sigma012':dv+.12**2*dsecond,
                    'delta_var_G_sigma024':dv+.24**2*dsecond})
    pd.DataFrame(threshold).to_csv(OUT/'function_noise_boundary.csv',index=False)
    refs=frame[(frame.beta_max==.8)&np.isclose(frame.q,.05)&(frame.response=='K3')]
    print(refs[['variant','alpha','ratio','delta_mean']].to_string(index=False))
    print('q counts beta=.8 alpha=.25:')
    print(summary[(summary.beta_max==.8)&(summary.alpha==.25)][['variant','response','joint_count','ratio_min','ratio_max']].to_string(index=False))


if __name__=='__main__':
    main()
