"""Endpoint-wise mean–variance choice; no across-endpoint independence assumption."""
import numpy as np
import pandas as pd
from scipy.stats import t, chi2, f
from source import ORDER,SAMPLES

def moments_table(data, metadata):
    out=data[data['sample'].isin(SAMPLES)].copy()
    out=out.merge(metadata[['outcome','direction','control_mean','model_mean']],on='outcome')
    out['variance']=out.sd**2
    out['mean_low']=out['mean']-t.ppf(.975,out.n-1)*out.sd/np.sqrt(out.n)
    out['mean_high']=out['mean']+t.ppf(.975,out.n-1)*out.sd/np.sqrt(out.n)
    out['variance_low']=(out.n-1)*out.variance/chi2.ppf(.975,out.n-1)
    out['variance_high']=(out.n-1)*out.variance/chi2.ppf(.025,out.n-1)
    out['benefit']=out.direction*(out['mean']-out.model_mean)
    out['closeness']=-abs(out['mean']-out.control_mean)
    return out

def envelope(a,v):
    """All i with a_i-lambda*v_i >= every competitor, lambda>=0."""
    result=[]
    for i in range(len(a)):
        low,high=0.,np.inf
        for j in range(len(a)):
            dv=v[i]-v[j]; da=a[i]-a[j]
            if abs(dv)<1e-14:
                if da < -1e-12:high=-1.
            elif dv>0:high=min(high,da/dv)
            else:low=max(low,da/dv)
        if high >= low-1e-10 and high>=0:
            result.append(dict(sample=SAMPLES[i],lambda_low=max(0.,low),lambda_high=high,
                               point_only=bool(np.isfinite(high) and high-low<1e-10)))
    return sorted(result,key=lambda z:(z['lambda_low'],z['lambda_high'],z['sample']))

def all_envelopes(moments):
    rows=[];pairs=[]
    for metric in ORDER:
        g=moments.query('outcome == @metric').set_index('sample').loc[SAMPLES]
        v=g.variance.to_numpy()
        for rule,column in [('directional','benefit'),('normal_closeness','closeness')]:
            a=g[column].to_numpy()
            for row in envelope(a,v):rows.append(dict(outcome=metric,rule=rule,**row))
            for i in range(9):
                for j in range(i+1,9):
                    da=a[j]-a[i];dv=v[j]-v[i]
                    pairs.append(dict(outcome=metric,rule=rule,a=SAMPLES[i],b=SAMPLES[j],
                        benefit_difference=da,variance_difference=dv,
                        crossing_lambda=da/dv if dv else np.nan,
                        b_dominates=bool(da>=0 and dv<=0 and (da>0 or dv<0)),
                        a_dominates=bool(da<=0 and dv>=0 and (da<0 or dv>0))))
    return pd.DataFrame(rows),pd.DataFrame(pairs)

def probes(env):
    """At zero, each open winning interval's interior, and variance-only limit."""
    result=[(0.,'mean_only')]
    for r in env.itertuples():
        if r.point_only:continue
        value=(r.lambda_low+r.lambda_high)/2 if np.isfinite(r.lambda_high) else max(1.,2*r.lambda_low)
        result.append((value,'interval_interior'))
    result.append((np.inf,'variance_only'))
    return list(dict.fromkeys(result))

def uncertainty(data,moments,env,draws=50000,seed=261025):
    rng=np.random.default_rng(seed);frequencies=[];contrasts=[]
    for metric in ORDER:
        g=moments.query('outcome == @metric').set_index('sample').loc[SAMPLES]
        n=g.n.to_numpy();m=g['mean'].to_numpy();s=g.sd.to_numpy();v=s*s;d=g.direction.iloc[0]
        # Exactly the sufficient-statistic bootstrap for independent normal samples.
        boot_m=rng.normal(m,s/np.sqrt(n),size=(draws,9))
        boot_v=v*rng.chisquare(n-1,size=(draws,9))/(n-1)
        ctrl=data.query('outcome == @metric and sample == "Control"').iloc[0]
        boot_ctrl=rng.normal(ctrl['mean'],ctrl.sd/np.sqrt(ctrl.n),size=(draws,1))
        for rule,col in [('directional','benefit'),('normal_closeness','closeness')]:
            a=g[col].to_numpy()
            boot_a=d*(boot_m-g.model_mean.iloc[0]) if rule=='directional' else -abs(boot_m-boot_ctrl)
            base=int(np.argmax(a))
            for lam,label in probes(env.query('outcome == @metric and rule == @rule')):
                utility=-v if np.isinf(lam) else a-lam*v
                boot_u=-boot_v if np.isinf(lam) else boot_a-lam*boot_v
                wins=np.argmax(boot_u,axis=1);counts=np.bincount(wins,minlength=9)
                observed=np.isclose(utility,utility.max(),atol=1e-10,rtol=0)
                for i in range(9):
                    p=counts[i]/draws
                    frequencies.append(dict(outcome=metric,rule=rule,lambda_value=lam,probe=label,
                        sample=SAMPLES[i],observed_winner=bool(observed[i]),
                        selection_frequency=p,mc_se=np.sqrt(p*(1-p)/draws)))
            # Descriptive comparisons against the point-estimate mean-only winner.
            if rule=='directional':
                for candidate in env.query('outcome == @metric and rule == @rule')['sample'].unique():
                    i=SAMPLES.index(candidate)
                    if i==base:continue
                    delta=d*(m[i]-m[base]);se2=v[i]/n[i]+v[base]/n[base]
                    df=se2**2/((v[i]/n[i])**2/(n[i]-1)+(v[base]/n[base])**2/(n[base]-1))
                    half=t.ppf(.975,df)*np.sqrt(se2);ratio=v[i]/v[base]
                    contrasts.append(dict(outcome=metric,mean_winner=SAMPLES[base],candidate=candidate,
                        benefit_difference=delta,benefit_low=delta-half,benefit_high=delta+half,
                        variance_ratio=ratio,ratio_low=ratio/f.ppf(.975,n[i]-1,n[base]-1),
                        ratio_high=ratio/f.ppf(.025,n[i]-1,n[base]-1)))
    return pd.DataFrame(frequencies),pd.DataFrame(contrasts)
