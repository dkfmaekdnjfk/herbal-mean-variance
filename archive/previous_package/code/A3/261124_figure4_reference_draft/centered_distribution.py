"""Compare spread after translating means to zero, preserving every value and its variance."""
import csv
import json
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from data import OUT, ROOT
sys.path.insert(0,str(ROOT/'code/scripts'))
from _figstyle import apply_style, C_BLUE, C_GREY, finalize, panel_label


def render():
    z=np.load(OUT/'model_outputs.npz')
    summary=list(csv.DictReader((OUT/'distribution_summary.csv').open()))
    apply_style();plt.rcParams.update({'axes.labelsize':10,'axes.titlesize':10,
          'xtick.labelsize':9,'ytick.labelsize':9,'legend.fontsize':9,
          'axes.linewidth':1.2,'svg.fonttype':'none','savefig.bbox':None})
    fig,axs=plt.subplots(2,2,figsize=(183/25.4,150/25.4))
    fig.subplots_adjust(left=.10,right=.98,bottom=.25,top=.86,wspace=.34,hspace=1.15)
    checks=[];plot_rows=[]
    for ir,response in enumerate(('K3','input')):
        allcenter=[z[f'{response}-{i}']-z[f'{response}-{i}'].mean() for i in range(5)]
        support=max(max(abs(v.min()),abs(v.max())) for v in allcenter)*1.02
        bins=np.linspace(-support,support,61)
        maxheight=0
        for ic,(alpha,idxs) in enumerate(((.25,(0,1,2)),(.5,(0,3,4)))):
            ax=axs[ir,ic]
            for i,color,ls in zip(idxs,('black',C_GREY,C_BLUE),(':','--','-')):
                raw=z[f'{response}-{i}'];centered=raw-raw.mean()
                count,edges=np.histogram(centered,bins=bins)
                density=count/(len(raw)*np.diff(edges))
                assert count.sum()==len(raw)
                ax.stairs(density,edges,color=color,ls=ls,lw=2.4,zorder=4 if i==idxs[-1] else 2)
                maxheight=max(maxheight,float(density.max()))
                sd=float(raw.std())
                checks.append(dict(response=response,alpha=alpha,index=i,
                     original_mean=float(raw.mean()),original_variance=float(raw.var()),
                     centered_mean=float(centered.mean()),centered_variance=float(centered.var()),
                     points=len(raw),histogram_count=int(count.sum()),sd=sd))
                for k,height in enumerate(density):
                    plot_rows.append(dict(response=response,alpha=alpha,index=i,
                           bin_lo=float(edges[k]),bin_hi=float(edges[k+1]),count=int(count[k]),density=float(height)))
            ax.axvline(0,color='.4',ls=':',lw=1.1,zorder=1)
            ax.set(xlim=(-support,support),ylabel='Probability density',
                   xlabel=('F' if response=='K3' else 'G')+' − its own mean',
                   title=rf'$\alpha={alpha:g}$; '+('output F' if response=='K3' else 'input G'))
            if response=='K3':ax.set_xticks([-.2,0,.2])
            else:ax.set_xticks([-1,0,1])
            panel_label(ax,chr(ord('a')+ir*2+ic),dx=-.18,dy=1.12)
        # Same density scale and x support within each response row.
        for ic,idxs in enumerate(((0,1,2),(0,3,4))):
            ax=axs[ir,ic];ax.set_ylim(0,maxheight*1.08)
            strip=ax.inset_axes([0,-.38,1,.22]);strip.set(xlim=ax.get_xlim(),ylim=(-.5,2.5));strip.axis('off')
            ax.xaxis.labelpad=35
            # Separate SD intervals share the same zero center; no SD rescaling.
            for j,(i,color,ls) in enumerate(zip(idxs,('black',C_GREY,C_BLUE),(':','--','-'))):
                sd=float(z[f'{response}-{i}'].std());yy=2-j
                strip.plot([-sd,sd],[yy,yy],color=color,lw=2.4,ls=ls)
                strip.plot([-sd,-sd],[yy-.18,yy+.18],color=color,lw=1.2)
                strip.plot([sd,sd],[yy-.18,yy+.18],color=color,lw=1.2)
            ax.set_yticks([v for v in ax.get_yticks() if v>=0 and v<=maxheight*1.08])
    handles=[Line2D([],[],color=c,ls=ls,lw=2.4,label=t) for c,ls,t in
             [('black',':','A only'),(C_GREY,'--','A+B, βmax=0'),(C_BLUE,'-','A+B, βmax=0.8')]]
    fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.53,.985),ncol=3,fontsize=9)
    finalize(fig,'Same B component SD = 0.28 and 32,768 QMC points; common bins within each response row.\nEach mean is translated to 0; no SD rescaling. Separate lower intervals: mean ± 1 SD, in legend order.',height_in=.3)
    fig.texts[-1].set_fontsize(8)
    fig.subplots_adjust(left=.10,right=.98,bottom=.25,top=.86,wspace=.34,hspace=1.15)
    for ext in ('png','svg'):fig.savefig(OUT/f'centered_distribution.{ext}',dpi=300,bbox_inches=None)
    fig.canvas.draw();renderer=fig.canvas.get_renderer()
    for key,ax in zip('abcd',axs.flat):
        region=ax.get_tightbbox(renderer).transformed(fig.dpi_scale_trans.inverted())
        fig.savefig(OUT/f'centered_{key}.png',dpi=200,bbox_inches=region.expanded(1.03,1.05))
    plt.close(fig)
    for r in checks:
        assert abs(r['centered_mean'])<1e-14
        assert abs(r['centered_variance']-r['original_variance'])<1e-14
    (OUT/'verification/centering_checks.json').write_text(json.dumps(checks,indent=2))
    with (OUT/'centered_histograms.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(plot_rows[0]));w.writeheader();w.writerows(plot_rows)
    print(OUT/'centered_distribution.png')


if __name__=='__main__':render()
