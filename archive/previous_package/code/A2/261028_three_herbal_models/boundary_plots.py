"""Plot cases on the same assumed compensation/noise domain."""
from pathlib import Path
import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import _figstyle as style

def plot_boundaries(strength,noise,rows,out):
    style.apply_style()
    plt.rcParams.update({"savefig.bbox": None, "font.size": 10, "axes.labelsize": 10,
                         "axes.titlesize": 10, "xtick.labelsize": 9, "ytick.labelsize": 9,
                         "axes.linewidth": 1.2, "xtick.major.width": 1.2, "ytick.major.width": 1.2,
                         "hatch.linewidth": 0.9})
    cases=[('extraction','Extraction'),('ph','Local pH'),('modulation','Exposure modulation')]
    fig,axs=plt.subplots(2,3,figsize=(165/25.4,125/25.4),sharex=True,sharey=True)
    cmap=ListedColormap([style.C_VERM,style.C_BLUE,style.C_ORANGE,style.C_GREEN])
    choice=ListedColormap([style.C_GREY,style.C_BLUE,style.C_ORANGE])
    for i,(key,title) in enumerate(cases):
        rr=[r for r in rows if r['case']==key]
        shape=(len(strength),len(noise))
        mean=np.array([r['mean_ok'] for r in rr]).reshape(shape)
        var=np.array([r['variance_ok'] for r in rr]).reshape(shape)
        cat=mean.astype(int)+2*var.astype(int)
        sel=np.array([{'H':0,'H+B':1,'H+C':2}[r['winner']] for r in rr]).reshape(shape)
        lin=np.array([r['linear_variance_ratio'] for r in rr]).reshape(shape)
        for row,data,cm in [(0,cat,cmap),(1,sel,choice)]:
            ax=axs[row,i]
            ax.pcolormesh(strength,noise,data.T,shading='nearest',cmap=cm,vmin=-.5,vmax=(3.5 if row==0 else 2.5),rasterized=True)
            # Hatch additional categories so the decision regions survive grayscale.
            hatch_categories = ({0:'xx',1:'///',2:'..'} if row==0 else {0:'xx',1:'///'})
            for value,hatch in hatch_categories.items():
                mask = np.ma.masked_where(data.T != value, np.ones_like(data.T))
                if np.any(data == value):
                    ax.contourf(strength,noise,mask,levels=[.5,1.5],colors='none',hatches=[hatch])
            ax.set_title(title if row==0 else '')
            ax.set_xlim(0,2);ax.set_ylim(0,.6)
            ax.plot(1,.08 if key=='modulation' else .12,marker='*',color=style.C_BLACK,ms=8,ls='none')
            cutoff = .12 + 0*strength if key=='modulation' else .60 - (.30 if key=='extraction' else .40)*strength
            ax.plot(strength,cutoff,color=style.C_BLACK,ls=':',lw=1.6)
            style.panel_label(ax,chr(ord('a')+row*3+i),dx=-.14,dy=1.02)
            ax.texts[-1].set_fontsize(12)
            if row==1:ax.set_xlabel('Compensation strength, g')
            if i==0:ax.set_ylabel('Added noise, q')
        axs[0,i].contour(strength,noise,lin.T,levels=[1],colors=style.C_BLACK,linestyles='--',linewidths=1.6)
    top=[Patch(color=cmap(3),label='Mean maintained; variance lower'),Patch(facecolor=cmap(1),edgecolor=style.C_BLACK,hatch='///',label='Mean maintained; variance not lower'),Patch(facecolor=cmap(2),edgecolor=style.C_BLACK,hatch='..',label='Mean lower; variance lower'),Patch(facecolor=cmap(0),edgecolor=style.C_BLACK,hatch='xx',label='Neither')]
    bot=[Patch(facecolor=choice(0),edgecolor=style.C_BLACK,hatch='xx',label='H'),Patch(facecolor=choice(1),edgecolor=style.C_BLACK,hatch='///',label='H + B'),Patch(color=choice(2),label='H + C')]
    fig.legend(handles=top,loc='lower center',bbox_to_anchor=(.5,.16),ncol=2,fontsize=9,frameon=False)
    fig.legend(handles=bot,loc='lower center',bbox_to_anchor=(.5,.075),ncol=3,fontsize=9,frameon=False,title='Preferred at λ=100',title_fontsize=9)
    # Reuse the shared footer, then reserve a separate band for the two legends.
    style.finalize(fig,'Hypothetical inputs: independent X and η; fixed b=1, K=1.',
                   'Star: baseline. Dashed: linear variance boundary; dotted: B input may be negative.',height_in=.70)
    fig.texts[-1].set_fontsize(8.5)
    fig.subplots_adjust(bottom=.36,wspace=.30,hspace=.40,top=.92,left=.12,right=.98)
    for ext in ('png','pdf','svg'):fig.savefig(out/f'figure3_strength_noise.{ext}')
    plt.close(fig)
