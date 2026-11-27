"""Figures for the observed composition, sign uncertainty and response comparison."""
import argparse
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sources import HERE, ROOT, FEATURES, PAIR, RESPONSE

sys.path.insert(0,str(HERE.parent))
from _figstyle import (apply_style, panel_label, finalize, C_BLUE, C_VERM, C_GREEN,
                       C_ORANGE, C_PURPLE, C_GREY)


def save(fig, output, name, caption, params, bottom=None):
    finalize(fig,caption,params=params,height_in=.58)
    if bottom is not None:
        fig.subplots_adjust(bottom=bottom)
    for suffix in ['png','svg']:
        fig.savefig(output/'figures'/f'{name}.{suffix}')
    plt.close(fig)


def composition(output):
    data = pd.read_csv(output/'published_measurements.csv')
    predictions = pd.read_csv(output/'main_batch_predictions.csv')
    split = pd.read_csv(output/'fixed_coefficients_covariance_split.csv')
    fig, axes = plt.subplots(2,2,figsize=(9.4,7.3))
    ax=axes[0,0]
    ax.scatter(data.forsythoside_A,data.isochlorogenic_acid_B,color=C_BLUE,s=24)
    for label in ['S05','S08','S16','S31','S34']:
        r=data[data.sample_id==label].iloc[0]
        ax.annotate(label,(r.forsythoside_A,r.isochlorogenic_acid_B),xytext=(4,4),textcoords='offset points',fontsize=6)
    ax.set(xlabel='Forsythoside A (mg/g)',ylabel='Isochlorogenic acid B (mg/g)',title='Observed batch contents')
    ax=axes[0,1]
    ax.scatter(predictions.contribution_A,predictions.contribution_B,color=C_BLUE,s=24)
    bound=max(abs(predictions.contribution_A).max(),abs(predictions.contribution_B).max())*1.12
    ax.plot([-bound,bound],[bound,-bound],color=C_GREY,lw=.8,label='Sum = 0')
    ax.axhline(0,color=C_GREY,lw=.4);ax.axvline(0,color=C_GREY,lw=.4)
    ax.set(xlim=(-bound,bound),ylim=(-bound,bound),xlabel='Forsythoside A contribution (U/µg)',
           ylabel='Isochlorogenic acid B contribution (U/µg)',title='Same coefficients applied to 40 batches')
    ax.set_aspect('equal',adjustable='box');ax.legend(loc='lower left')
    ax=axes[1,0]
    labels=['All batch\ndifferences','Related to\n7-marker sum','Remaining\ncomposition']
    colors=[C_BLUE,C_ORANGE,C_GREEN]
    ax.bar(range(3),split.pair_term,color=colors,width=.6)
    ax.axhline(0,color=C_GREY,lw=.8)
    for i,r in split.iterrows():
        ax.text(i,r.pair_term+(100 if r.pair_term>0 else -100),f'{r.pair_term:,.0f}',
                ha='center',va='bottom' if r.pair_term>0 else 'top',fontsize=7)
    ax.set(xticks=range(3),xticklabels=labels,ylabel='Candidate pair term [(U/µg)²]',title='Fixed-coefficient covariance split')
    ax.set_ylim(-4700,2100)
    ax=axes[1,1]
    ax.bar(np.arange(3)-.17,split.pair_diagonal_variance/1000,width=.32,color=C_GREY,label='Covariance term omitted')
    ax.bar(np.arange(3)+.17,split.pair_sum_variance/1000,width=.32,color=C_BLUE,label='Observed covariance retained')
    ax.set(xticks=range(3),xticklabels=labels,ylabel='Pair prediction variance / 1,000\n[(U/µg)²]',title='Sum of candidate contributions')
    ax.legend(loc='upper right',fontsize=6)
    for ax,letter in zip(axes.flat,'abcd'):panel_label(ax,letter)
    save(fig,output,'fig1_composition','Observed contents and fixed-coefficient contributions are different quantities.',
         '40 batches; all 7 contents in ridge model; alpha=1; contents: mg/g; potency: U/µg')


def bootstrap_figure(output):
    boot=pd.read_csv(output/'bootstrap_with_S40.csv')
    without=pd.read_csv(output/'bootstrap_without_S40.csv')
    counts=json.loads((output/'bootstrap_summary.json').read_text())
    composition=pd.read_csv(output/'bootstrap_batch_composition.csv').query("scenario=='with_S40'")
    fig,axes=plt.subplots(2,2,figsize=(9.6,7.5))
    ax=axes[0,0]
    negative=boot.pair_term<0
    for mask,color,label in [(~negative,C_VERM,'Pair term >= 0'),(negative,C_BLUE,'Pair term < 0')]:
        ax.scatter(boot.loc[mask,'covariance'],(boot.beta_A*boot.beta_B)[mask]/10000,
                   s=3,alpha=.22,color=color,label=label,rasterized=True)
    ax.axvline(0,color=C_GREY,lw=.8);ax.axhline(0,color=C_GREY,lw=.8)
    ax.set(xlabel='Content covariance [(mg/g)²]',ylabel='Coefficient product / 10,000\n{[(U/µg)/(mg/g)]²}',title='Joint signs in 10,000 row resamples')
    ax.legend(loc='upper right',markerscale=3)
    ax=axes[0,1]
    bins=np.linspace(min(boot.pair_term.min(),without.pair_term.min()),
                     max(boot.pair_term.max(),without.pair_term.max()),90)
    ax.hist(boot.pair_term/1000,bins=bins/1000,density=True,histtype='step',color=C_BLUE,label='S40 included')
    ax.hist(without.pair_term/1000,bins=bins/1000,density=True,histtype='step',color=C_ORANGE,label='S40 excluded')
    ax.axvline(0,color=C_GREY,lw=.8)
    ax.set(xlabel='Pair term / 1,000 [(U/µg)²]',ylabel='Density',title='Similar uncertainty without reference batch')
    ax.legend(loc='upper left')
    ax=axes[1,0]
    keys=['cov_negative__beta_product_positive','cov_positive__beta_product_positive',
          'cov_negative__beta_product_negative','cov_positive__beta_product_negative']
    labels=['Cov < 0; coefficient product > 0','Cov > 0; coefficient product > 0',
            'Cov < 0; coefficient product < 0','Cov > 0; coefficient product < 0']
    starts=np.zeros(2)
    for key,color,label in zip(keys,[C_BLUE,C_VERM,C_ORANGE,C_GREEN],labels):
        values=np.array([r['sign_counts'].get(key,0)/100 for r in counts])
        ax.barh([0,1],values,left=starts,color=color,label=label)
        for row,val in enumerate(values):
            if val>5: ax.text(starts[row]+val/2,row,f'{val:.2f}%',ha='center',va='center',fontsize=7,color='white')
        starts+=values
    ax.set(yticks=[0,1],yticklabels=['S40 included','S40 excluded'],xlim=(0,100),
           xlabel='Resamples (%)',title='Why the pair term changes sign')
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.2),ncol=1,fontsize=6)
    ax=axes[1,1]
    comp=composition.sort_values('difference_nonnegative_minus_negative')
    ax.bar(np.arange(40),comp.difference_nonnegative_minus_negative,
           color=[C_VERM if x>=0 else C_BLUE for x in comp.difference_nonnegative_minus_negative],width=.8)
    ax.axhline(0,color=C_GREY,lw=.8)
    ax.set(xticks=np.arange(40),xticklabels=comp.batch,ylabel='Mean multiplicity difference\n(nonnegative pair minus negative pair)',
           title='Batch representation differs between sign groups')
    ax.tick_params(axis='x',labelrotation=90,labelsize=5)
    for ax,letter in zip(axes.flat,'abcd'):panel_label(ax,letter)
    save(fig,output,'fig2_bootstrap','Row resampling describes observed-panel uncertainty, not experimental effect probabilities.',
         'Seed=20261002; 10,000 resamples per scenario; alpha=1; common reference error not simulated')


def observed_figure(output):
    pairs=pd.read_csv(output/'all_780_observed_batch_contrasts.csv')
    close=pairs[pairs.other5_standardized_RMS<=.5]
    chosen=close[close.opposite_content_change & close.candidate_each_change_at_least_half_SD].sort_values('other5_standardized_RMS')
    labels=(chosen.batch_i+' → '+chosen.batch_j).tolist()
    fig,axes=plt.subplots(1,3,figsize=(12.8,4.8))
    y=np.arange(len(chosen))
    ax=axes[0]
    ax.scatter(chosen.contribution_A,y-.12,color=C_ORANGE,s=23,label='Forsythoside A')
    ax.scatter(chosen.contribution_B,y+.12,color=C_GREEN,s=23,label='Isochlorogenic acid B')
    ax.scatter(chosen.pair_prediction_change,y,color=C_BLUE,s=23,marker='D',label='Sum of pair contributions')
    ax.axvline(0,color=C_GREY,lw=.8)
    ax.set(yticks=y,yticklabels=labels,xlabel='Prediction change (U/µg)',title='Candidate contributions oppose each other')
    ax.invert_yaxis();ax.legend(loc='lower left',bbox_to_anchor=(-.02,-.32),fontsize=6)
    ax=axes[1]
    ax.scatter(chosen.full_prediction_change,y-.12,color=C_BLUE,s=23,label='Full 7-marker prediction')
    ax.scatter(chosen.observed_potency_change,y+.12,color=C_VERM,s=23,label='Observed potency')
    ax.axvline(0,color=C_GREY,lw=.8)
    ax.set(yticks=y,yticklabels=labels,xlabel='Potency change (U/µg)',title='Observed differences can remain large')
    ax.invert_yaxis();ax.legend(loc='lower left',bbox_to_anchor=(-.02,-.27),fontsize=6)
    ax=axes[2]
    ax.scatter(close.held_pair_prediction_change,close.observed_potency_change,color=C_GREY,s=18,label='All 26 close-content comparisons')
    ax.scatter(chosen.held_pair_prediction_change,chosen.observed_potency_change,color=C_VERM,s=24,label='8 opposing-content comparisons')
    bound=max(abs(close.held_pair_prediction_change).max(),abs(close.observed_potency_change).max())*1.1
    ax.plot([-bound,bound],[-bound,bound],color=C_GREY,lw=.8,linestyle='--')
    ax.axhline(0,color=C_GREY,lw=.4);ax.axvline(0,color=C_GREY,lw=.4)
    ax.set(xlabel='Prediction change, both batches held out (U/µg)',ylabel='Observed potency change (U/µg)',
           title='Pair-held-out predictions versus measurements',xlim=(-bound,bound),ylim=(-bound,bound))
    ax.legend(loc='lower left',bbox_to_anchor=(-.02,-.27),fontsize=6)
    for ax,letter in zip(axes,'abc'):panel_label(ax,letter)
    save(fig,output,'fig3_observed','Batch comparisons are selected by contents, not by small observed potency differences.',
         'Other-5 standardized RMS distance <=0.5; 8 contrasts share 14 batches; no independent-repeat inference')


def validation_figure(output):
    cv=pd.read_csv(output/'cross_validation_summary.csv')
    pred=pd.read_csv(output/'cross_validation_predictions.csv').query("alpha==1 and model=='all7'")
    fig,axes=plt.subplots(1,3,figsize=(11.6,4.1))
    names=['other5','other5_plus_A','other5_plus_B','all7']
    labels=['Other 5 markers','Other 5 + forsythoside A','Other 5 + isochlorogenic acid B','All 7 markers']
    colors=[C_GREY,C_ORANGE,C_GREEN,C_BLUE]
    for name,label,color in zip(names,labels,colors):
        d=cv[cv.model==name].sort_values('alpha')
        axes[0].plot(np.arange(6),d.Q2_vs_mean,marker='o',ms=3,color=color,label=label)
        if name!='other5':axes[1].plot(np.arange(6),d.Q2_vs_other5,marker='o',ms=3,color=color,label=label)
    for ax in axes[:2]:
        ax.set(xticks=range(6),xticklabels=['0','.01','.1','1','10','100'],xlabel='Ridge regularization parameter')
        ax.axhline(0,color=C_GREY,lw=.7)
    axes[0].set(ylabel='LOO Q² versus training mean',title='Do contents predict held-out potency?')
    axes[1].set(ylabel='LOO Q² versus other-5 model',title='Does the candidate pair add information?')
    handles,legend_labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,legend_labels,loc='lower left',bbox_to_anchor=(.05,.10),ncol=2,fontsize=6)
    ax=axes[2]
    ax.scatter(pred.observed,pred.prediction,color=C_BLUE,s=21)
    lo=min(pred.observed.min(),pred.prediction.min())-50
    hi=max(pred.observed.max(),pred.prediction.max())+50
    ax.plot([lo,hi],[lo,hi],color=C_GREY,lw=.8,linestyle='--')
    ax.set(xlabel='Observed potency (U/µg)',ylabel='LOO prediction (U/µg)',title='Substantial errors remain (alpha=1)',xlim=(lo,hi),ylim=(lo,hi))
    for ax,letter in zip(axes,'abc'):panel_label(ax,letter)
    save(fig,output,'fig4_validation','The pair adds predictive information but this is not an independent concentration experiment.',
         '40 batches; scaling and model refitted in each training fold; no alpha selected by best result',bottom=.33)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'results/final/261018_lianhua_pair')
    args=parser.parse_args()
    (args.output/'figures').mkdir(exist_ok=True)
    apply_style()
    composition(args.output);bootstrap_figure(args.output);observed_figure(args.output);validation_figure(args.output)
    print(args.output/'figures')
