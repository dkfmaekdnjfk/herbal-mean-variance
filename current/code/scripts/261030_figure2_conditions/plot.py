"""General condition, compensation boundary, and covariance projection."""
import json
import sys
import warnings
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch
import numpy as np
from model import ROOT, OUT, SIGMA, GRADIENTS, prepare, record_settings
sys.path.insert(0, str(ROOT/'code/scripts'))
from _figstyle import (apply_style, C_BLUE, C_VERM, C_BLACK, C_WHITE,
                       C_REPORT_GREY, PROJECT_REFERENCE_BOLD_PROFILE,
                       panel_label, finalize)

COL = {'A': C_BLACK, 'low': C_BLUE, 'high': C_VERM}
LS = {'A': '-', 'low': '-', 'high': '--'}
STYLE = PROJECT_REFERENCE_BOLD_PROFILE


def label(ax, letter):
    panel_label(ax, letter, dx=-.16, dy=1.02)
    ax.texts[-1].set_fontsize(STYLE['panel_tag_pt'])


def budget(ax, low):
    terms = np.array([low['var_delta'], 2*low['cov_base_delta'],
                      low['variance']-.01])/.01
    ax.bar([0,1,2], terms, width=.58,
           color=[C_VERM, C_BLUE, C_BLACK], edgecolor=C_WHITE, linewidth=1.2)
    ax.axhline(0,color=C_REPORT_GREY,lw=1.2,ls=':',zorder=0)
    for i,value in enumerate(terms):
        ax.text(i,value+(.035 if value>0 else -.035),f"{value:+.2f}".replace('-', '−'),
                ha='center',va='bottom' if value>0 else 'top')
    ax.text(.98,.99,r'$f_0=A,\ f_1=A+B$'+'\n'+r'$r=0.25$; mean: 0.40 → 0.60',
            transform=ax.transAxes,ha='right',va='top',linespacing=1.3,fontsize=9)
    ax.set(ylim=(-1.22,.98),xlim=(-.55,2.55),yticks=[-1,-.5,0,.5],
           ylabel=r'Contribution / $V_0$')
    ax.set_xticks([0,1,2],[r'$\mathrm{Var}(\Delta)$',r'$2\,\mathrm{Cov}(f_0,\Delta)$',
                          r'$V_1-V_0$'])
    ax.tick_params(axis='x',length=0,pad=7)
    label(ax,'a')


def success_boundary(ax, cases, loss, kappa):
    bound = kappa*(2-kappa)
    ax.fill_between(kappa,0,np.maximum(bound,0),color=C_BLUE,alpha=.12,lw=0)
    ax.plot(kappa,bound,color=C_BLACK,lw=2.4)
    ax.set(xlim=(-.08,2.08),ylim=(0,1.28),xticks=[0,.5,1,1.5,2],
           yticks=[0,.5,1],xlabel=r'Compensation $\kappa$',ylabel=r'Residual ratio $r$')
    points=[(cases[1],'o',C_BLUE), (cases[2],'s',C_VERM)]
    for row,marker,color in points:
        ax.plot(row['kappa'],row['residual_ratio'],marker=marker,ms=7,
                mfc=color,mec=C_WHITE,mew=.8,ls='',zorder=5)
    ax.plot(float(loss['kappa']),float(loss['residual_ratio']),marker='x',ms=8,
            mew=2,color=C_REPORT_GREY,ls='',zorder=5)
    style=dict(arrowstyle='-',lw=1.1,shrinkA=2,shrinkB=5)
    ax.annotate(r'$\delta=+0.20$',(.5,.25),(.58,.05),color=C_BLUE,
                arrowprops=dict(**style,color=C_BLUE),fontsize=9)
    ax.annotate(r'$\delta=+0.20$',(.5,1),(.02,1.20),color=C_VERM,
                arrowprops=dict(**style,color=C_VERM),fontsize=9)
    ax.annotate(r'$\delta=-0.80$',(.875,.234375),(1.18,.17),color=C_REPORT_GREY,
                arrowprops=dict(**style,color=C_REPORT_GREY),fontsize=9)
    ax.text(1.02,.56,r'$V_1<V_0$',ha='center',fontsize=10)
    ax.text(1.81,.76,r'$V_1>V_0$',ha='center',fontsize=10)
    ax.text(.99,.97,r'$r=\kappa(2-\kappa)$',transform=ax.transAxes,
            ha='right',va='top',fontsize=10)
    label(ax,'b')


def geometry(ax, contour):
    ax.fill(contour[:,0],contour[:,1],color=C_REPORT_GREY,alpha=.10,lw=0)
    ax.plot(contour[:,0],contour[:,1],color=C_REPORT_GREY,lw=2.4)
    ax.axhline(0,color='0.7',lw=1.2,ls=':',zorder=0)
    ax.axvline(0,color='0.7',lw=1.2,ls=':',zorder=0)
    for key in ['high','low','A']:
        tip=.07*GRADIENTS[key]
        ax.add_patch(FancyArrowPatch((0,0),tip,arrowstyle='-|>',mutation_scale=13,
                     linewidth=2.4,color=COL[key],linestyle=LS[key],zorder=4))
    for key,xy,offset in [('A',(.07,0),(6,0)),
                           ('low',(.035,.07),(6,0)),('high',(.035,.14),(6,0))]:
        text={'A':r'$g_A$', 'low':r'$g_{A+B}$'+ '\n'+r'$r=0.25$', 'high':r'$g_{A+B}$'+'\n'+r'$r=1.00$'}[key]
        ax.annotate(text,xy,xytext=offset,textcoords='offset points',
                    va='center',color=COL[key],fontsize=9)
    ax.text(-.11,.17,'Arrows: sensitivity (scaled)',fontsize=9,va='center')
    ax.text(-.11,.065,r'$\Sigma$ fixed',fontsize=9,va='center')
    ax.text(-.11,-.063,r'$\xi^\top\Sigma^{-1}\xi=1$',fontsize=9,va='center')
    ax.set(xlim=(-.125,.145),ylim=(-.075,.18),
           xticks=[-.1,0,.1],yticks=[-.05,0,.05,.1,.15],
           xlabel=r'Shared fluctuation $\xi_1$',ylabel=r'Residual fluctuation $\xi_2$')
    ax.set_aspect('equal',adjustable='box',anchor='W')
    label(ax,'c')


def projection(ax, cases):
    ax.axvline(0,ymin=0,ymax=.79,color='0.65',lw=1.2,ls=':',zorder=0)
    for i,row in enumerate(cases):
        key=row['case'];y=2-i;sd=row['normalized_sd']
        ax.plot([-sd,sd],[y,y],color=COL[key],ls=LS[key],lw=2.4)
        ax.plot([-sd,-sd],[y-.09,y+.09],color=COL[key],lw=1.2)
        ax.plot([sd,sd],[y-.09,y+.09],color=COL[key],lw=1.2)
        ax.plot(0,y,marker='o' if key!='high' else 's',ls='',ms=6,
                mfc=COL[key],mec=C_WHITE,mew=.7)
        ax.text(1.39,y,f"{row['variance_ratio']:.2f}",ha='center',va='center',fontsize=9)
    ax.text(1.39,2.65,'Variance\nratio',ha='center',va='center',fontsize=9)
    ax.text(-1.2,2.65,'Mean removed; ±1 SD',ha='left',va='center',fontsize=9)
    ax.set(xlim=(-1.3,1.65),ylim=(-.45,2.95),xticks=[-1,0,1],
           xlabel=r'Centered response / $\mathrm{SD}_0$')
    ax.set_yticks([2,1,0],['A',r'A+B, $r=0.25$',r'A+B, $r=1.00$'])
    ax.tick_params(axis='y',length=0,pad=6)
    ax.spines['left'].set_visible(False)
    label(ax,'d')


def run():
    cases,loss,kappa,contour=prepare()
    with plt.rc_context():
        apply_style()
        plt.rcParams.update({'axes.labelsize':STYLE['axis_label_pt'],
            'axes.titlesize':STYLE['axis_label_pt'],'font.size':STYLE['axis_label_pt'],
            'xtick.labelsize':STYLE['tick_legend_pt'],
            'ytick.labelsize':STYLE['tick_legend_pt'],
            'legend.fontsize':STYLE['tick_legend_pt'],
            'axes.linewidth':STYLE['axis_stroke_pt'],
            'xtick.major.width':STYLE['axis_stroke_pt'],
            'ytick.major.width':STYLE['axis_stroke_pt'],
            'mathtext.fontset':'dejavusans','svg.fonttype':'none','savefig.bbox':None})
        fig,axs=plt.subplots(2,2,figsize=(183/25.4,145/25.4))
        budget(axs[0,0],cases[1]);success_boundary(axs[0,1],cases,loss,kappa)
        geometry(axs[1,0],contour);projection(axs[1,1],cases)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',UserWarning)
            finalize(fig,'Same A dose; hypothetical examples. f0 = A; f1 = A+B; Δ = f1 − f0.',
                     params='Mean: δ = E[Δ] ≥ 0. Variance: Var(Δ) + 2 Cov(f0, Δ) < 0. Higher f is beneficial.\n'
                     'b: κ = −Cov(f0, Δ)/V0; r = Var(Δ)/V0 − κ².\n'
                     'c: covariance contour, not support/CI; arrows = 0.07 × sensitivity, not observations.\n'
                     'd: centered ±1 SD, not CI. Added B dose is fixed; residual transmission varies.',
                     height_in=.75)
        fig.texts[-1].set_fontsize(9)
        fig.texts[-1].set_color('0.25')
        fig.subplots_adjust(left=.11,right=.965,top=.94,bottom=.25,
                            hspace=.50,wspace=.54)
        fig.canvas.draw()
        text_boxes=[]
        renderer=fig.canvas.get_renderer()
        for text in fig.findobj(plt.Text):
            if text.get_visible() and text.get_text():
                bb=text.get_window_extent(renderer)
                text_boxes.append(dict(text=text.get_text(),font_pt=text.get_fontsize(),
                                       bounds_px=[bb.x0,bb.y0,bb.x1,bb.y1]))
        (OUT/'text_bounds.json').write_text(json.dumps(dict(pixels=fig.canvas.get_width_height(),
                                                         texts=text_boxes),indent=2)+'\n')
        for ext in ['pdf','svg','png']:
            fig.savefig(OUT/f'figure2.{ext}',dpi=300,bbox_inches=None,facecolor=C_WHITE)
        plt.close(fig)
    record_settings(dict(STYLE,footer_pt=9,figure_width_mm=183,figure_height_mm=145,
                         A=C_BLACK,low=C_BLUE,high=C_VERM))
    print(OUT/'figure2.pdf')


if __name__=='__main__':
    run()
