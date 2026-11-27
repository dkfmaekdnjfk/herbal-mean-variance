from pathlib import Path
import sys
import numpy as np
import matplotlib.pyplot as plt
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import _figstyle as style

def make_plots(rows,choices,out):
    style.apply_style()
    # Fixed publication proof size; do not let tight export change the page box.
    plt.rcParams.update({"savefig.bbox": None, "font.size": 10, "axes.labelsize": 10,
                         "axes.titlesize": 10, "xtick.labelsize": 9, "ytick.labelsize": 9,
                         "axes.linewidth": 1.2, "xtick.major.width": 1.2, "ytick.major.width": 1.2})
    cases=[('extraction','Extraction temperature'),('ph','Local pH'),('modulation','Exposure modulation')]
    fig,axs=plt.subplots(3,2,figsize=(165/25.4,175/25.4))
    for i,(key,title) in enumerate(cases):
        r=[x for x in rows if x['case']==key]; b=np.array([x['b'] for x in r]);base=r[0]
        axs[i,0].plot(b,[x['mean'] for x in r],color=style.C_BLUE,lw=2.4,label='Nonlinear response')
        axs[i,0].axhline(base['mean'],color=style.C_GREY,ls='--',lw=1.2,label='Before addition')
        axs[i,0].set_ylabel('Mean response');axs[i,0].set_title(title,loc='left')
        axs[i,1].plot(b,[x['variance']/base['variance'] for x in r],color=style.C_BLUE,lw=2.4,label='Model')
        axs[i,1].plot(b,[x['neutral_variance']/base['variance'] for x in r],color=style.C_VERM,ls='--',lw=2.4,label='No compensating relation')
        axs[i,1].plot(b,[x['linear_variance']/r[0]['linear_variance'] for x in r],color=style.C_GREEN,ls=':',lw=2.4,label='Linear transfer')
        axs[i,1].axhline(1,color=style.C_GREY,ls='--',lw=1.1)
        axs[i,1].set_ylabel('Variance / before')
        for ax in axs[i]:
            ax.axvline(1,color=style.C_GREY,lw=1.1,alpha=.65);ax.set_xlim(0,2);ax.set_xlabel('Added herb amount, b')
        for j, ax in enumerate(axs[i]):
            style.panel_label(ax, chr(ord('a') + i*2+j), dx=-.14, dy=1.02)
            ax.texts[-1].set_fontsize(12)
    handles0, labels0 = axs[0,0].get_legend_handles_labels()
    handles1, labels1 = axs[0,1].get_legend_handles_labels()
    fig.legend(handles0, labels0, loc='upper left', bbox_to_anchor=(.11,.99), fontsize=9)
    fig.legend(handles1, labels1, loc='upper left', bbox_to_anchor=(.55,.99), fontsize=9)
    style.finalize(fig,'Hypothetical scenarios: mean and variance over identical X distributions.', 'Uniform X and independent noise; common saturating response; parameters are assumed.',height_in=.70)
    fig.texts[-1].set_fontsize(8.5)
    fig.subplots_adjust(left=.13,right=.98,top=.84,bottom=.11,hspace=.52,wspace=.38)
    for ext in ('png','pdf','svg'):fig.savefig(out/f'figure1_mean_variance.{ext}')
    plt.close(fig)
    fig,axs=plt.subplots(1,3,figsize=(165/25.4,65/25.4),sharey=True)
    for i, (ax,(key,title)) in enumerate(zip(axs,cases)):
        style.panel_label(ax, chr(ord('a')+i), dx=-.14, dy=1.02)
        ax.texts[-1].set_fontsize(12)
        r=[x for x in choices if x['case']==key]
        ax.plot([x['lambda_'] for x in r],[x['best_b'] for x in r],color=style.C_BLUE,lw=2.4)
        ax.set_title(title);ax.set_xlabel('Variance weight λ');ax.set_xlim(0,1000);ax.set_ylim(0,2.05)
        ax.set_xticks([0, 500, 1000])
    axs[0].set_ylabel('Best added amount, b')
    style.finalize(fig,'Amount that maximizes mean − λ variance on a finite dose grid.', 'b = 0–2 in steps of 0.01; λ depends on the response scale.',height_in=.62)
    fig.texts[-1].set_fontsize(8.5)
    fig.subplots_adjust(left=.12,right=.95,top=.85,bottom=.32,wspace=.28)
    for ext in ('png','pdf','svg'):fig.savefig(out/f'figure2_choice.{ext}')
    plt.close(fig)
