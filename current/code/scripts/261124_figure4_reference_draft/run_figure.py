"""Review layout reusing the existing functions and moment tables; no manuscript export."""
import json
import csv
import sys
import warnings
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.text import Text
from matplotlib.transforms import Bbox
from data import ROOT, OUT, SIZE_MM, load, preserved, MARKERS
sys.path.insert(0, str(ROOT / 'code/scripts'))
from _figstyle import apply_style, panel_label, finalize, C_BLUE, C_GREY
from mechanism import schematic, curves, hill, absorption
from panels import variance_curves
from selection import score_curves, choices, legend
from distribution import prepare, plot as distribution_plot, variance_change
from alpha_continuum import plot as continuous_alpha


def main(compact=False, merged=False, inside=False, wider=False, professor_notation=False):
    kept = preserved()
    data = load()
    apply_style()
    plt.rcParams.update({'font.size':9, 'axes.labelsize':10, 'axes.titlesize':10,
                         'xtick.labelsize':9, 'ytick.labelsize':9, 'legend.fontsize':9,
                         'axes.linewidth':1.2, 'xtick.major.width':1.2, 'ytick.major.width':1.2,
                         'xtick.minor.width':1.1, 'ytick.minor.width':1.1,
                         'savefig.bbox':None, 'svg.fonttype':'none', 'hatch.linewidth':.8})
    fig = plt.figure(figsize=(183/25.4,285/25.4))
    bounds = {'a':[7,245,170,33], 'b':[18,187,62,35], 'c':[122,183,41,41],
              'd':[18,91,77,63], 'e':[126,130,50,24],
              'f':[126,83,50,24], 'g':[18,23,62,32], 'h':[124,23,54,32]}
    axes = {k:fig.add_axes([x/183,y/285,w/183,h/285]) for k,(x,y,w,h) in bounds.items()}
    mechanism = curves()
    schematic(axes['a'], professor_notation=professor_notation)
    hill(axes['b'], mechanism); absorption(axes['c'], mechanism)
    if compact:
        with (OUT/'alpha_continuum.csv').open() as stream:
            cached=[{k:(float(v) if k!='original_source_row' else v)
                     for k,v in row.items()} for row in csv.DictReader(stream)]
        alpha_paths=continuous_alpha(axes['d'],data,rows=cached)
        with (OUT/'distribution_summary.csv').open() as stream:
            summary=[{k:(v if k in ('response','candidate') else
                         int(v) if k in ('index','source_row','n_points','values_outside_whiskers') else float(v))
                      for k,v in row.items()} for row in csv.DictReader(stream)]
    else:
        alpha_paths=continuous_alpha(axes['d'],data)
        boxes, summary = prepare(data)
    variance_change(axes['e'],summary,'K3')
    variance_change(axes['f'],summary,'input')
    axes['d'].set_title('Mean and variance as α varies',pad=18)
    axes['b'].set_xlabel(r'B exposure $e_B$'+'\n(model units)')
    # Keep c's assumptions distinct from the alpha>0 comparisons downstream.
    for artist in list(axes['c'].texts):
        if artist.get_text().startswith('$c_B='):
            artist.remove()
    axes['c'].set_title('Absorption regulation',pad=18)
    axes['c'].set_aspect('equal',adjustable='box')
    axes['c'].text(.5,1.04,r'$c_B=0.50,\ \alpha=0,\ \beta_{max}=0.8$',
                   transform=axes['c'].transAxes,ha='center',fontsize=8)
    old_legend=axes['c'].get_legend()
    axes['c'].legend(handles=old_legend.legend_handles,
                     labels=[t.get_text() for t in old_legend.texts],
                     loc='lower right',fontsize=9,handlelength=1.2,borderpad=.1)
    switch = score_curves(axes['g'],data)
    choices(axes['h'],data)
    for artist in list(axes['h'].texts):
        if artist.get_text()=='g →':artist.remove()
        if artist.get_text()=='At each λ, select the highest score':
            artist.set_text('Dot: g switch; borders: ties')
    # Explicit damping definitions precede all downstream beta comparisons.
    fig.text(15/183,238/285,'Shared-Y damping limit: '+r'$\beta_{max}=0$'+
             ' (none) or 0.8 (up to 80%); α remains active when '+r'$\beta_{max}=0$'+'.',
             fontsize=8,va='center')
    # d: actual glyph samples replace verbal Open/Filled labels.
    fig.legend(handles=[Line2D([],[],marker='o',ls=ls,color=C_BLUE,mfc=face,ms=5,lw=2.4,
                              label=rf'$\sigma_{{c,B}}={q:g}$')
                        for q,face,ls in [(.05,'white','--'),(.28,C_BLUE,'-')]],
               loc='center',bbox_to_anchor=(.29,76/285),ncol=2,
               handlelength=1.5,columnspacing=.8,handletextpad=.3,fontsize=9)
    # Shared candidate legend for the selection panels.
    shared_legend=legend(fig,69/285,horizontal=True)
    shared_legend.set_bbox_to_anchor((.73,69/285))
    display_labels={k:k for k in axes}
    for key,ax in axes.items():
        dx = -3/170 if key=='a' else (-39/54 if key=='h' else -11/bounds[key][2])
        panel_label(ax,display_labels[key],dx=dx,dy=.98 if key=='a' else (1.12 if key=='d' else 1.20))
        ax.texts[-1].set_fontsize(12)
    footer = ('Hypothetical; higher F is beneficial. d–h: A dose = B dose = 1; K = 3; same 32,768 QMC points.\n'
              'Absorption: mean 50%, SD 9.5 percentage points; shared Y. e–f: 100 × (variance / A variance − 1).\n'
              'e–f: left of 0 = lower variance than A. g: Δmean − λΔvariance over A. h: highest-score prescription.')
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='This figure includes Axes')
        finalize(fig,footer,height_in=.45)
    fig.texts[-1].set_fontsize(8); fig.texts[-1].set_color('.2')
    fig.texts[-1].set_position((.025,.007))
    size_mm=SIZE_MM
    if compact:
        from compact_layout import apply
        size_mm,bounds=apply(fig,axes)
    merged_rows=[]
    if merged:
        from merged_layout import apply
        size_mm,bounds,display_labels,merged_rows=apply(fig,axes,summary)
    if inside:
        from inside_layout import apply
        size_mm,bounds=apply(fig,axes,wider=wider,professor_notation=professor_notation)
    if professor_notation:
        axes['d'].set_ylabel(r'$\mathrm{Var}(f_{A{+}B})/\mathrm{Var}(f_A)$', fontsize=11)
        stage_labels = [r'$a_f+\varepsilon_f$', r'$f$']
        axes['e'].set_yticks(axes['e'].get_yticks(), labels=stage_labels * 2)
        for item in fig.texts:
            if item.get_text().startswith('Hypothetical;'):
                item.set_text(item.get_text().replace('higher F', 'higher $f$'))
    fig.canvas.draw(); renderer=fig.canvas.get_renderer()
    w,h = fig.canvas.get_width_height()
    text_boxes=[]
    for artist in fig.findobj(Text):
        if artist.get_visible() and artist.get_text().strip():
            box=artist.get_window_extent(renderer)
            text_boxes.append(dict(text=artist.get_text(),pt=artist.get_fontsize(),bbox=list(box.extents)))
    metadata=dict(size_mm=size_mm,axes_mm=bounds,canvas_pixels=[w,h],text_boxes=text_boxes,
                  source_rows_loaded=data['loaded_rows'],switch_lambda=switch,
                  distribution_drawn=False,variance_change_drawn=True,display_labels=display_labels,preserved_sources=kept,
                  alpha_path_evaluations=len(alpha_paths),
                  variance_changes={k:[dict(index=r['index'],alpha=r['alpha'],beta_max=r['beta_max'],
                                           percent=100*(r['ratio']-1)) for r in summary if r['response']==resp and r['candidate']=='regulator']
                                    for k,resp in [('e','K3'),('f','input')]},
                  axes_limits={k:{'x':list(ax.get_xlim()),'y':list(ax.get_ylim())} for k,ax in axes.items()},
                  merged_variance_rows=merged_rows,
                  bar_artists={k:[dict(gid=p.get_gid(),width=float(p.get_width()),x=float(p.get_x()),y=float(p.get_y())) for p in axes[k].patches] for k in ('e','f') if k in axes},
                  lines={k:[dict(gid=l.get_gid(),x=[float(v) for v in l.get_xdata()],y=[float(v) for v in l.get_ydata()],
                                  linewidth=l.get_linewidth(),linestyle=l.get_linestyle())
                            for l in ax.lines if l.get_gid()] for k,ax in axes.items()})
    if professor_notation:
        stem = 'figure4_notation'
    else:
        stem='figure4_wider' if wider else 'figure4_inside' if inside else 'figure4_merged' if merged else 'figure4_compact' if compact else 'figure4_revised'
        metadata_name='metadata_wider.json' if wider else 'metadata_inside.json' if inside else 'metadata_merged.json' if merged else 'metadata_compact.json' if compact else 'metadata.json'
        (OUT/metadata_name).write_text(json.dumps(metadata,ensure_ascii=False,indent=2))
    for ext in ('png','svg'):
        fig.savefig(OUT/f'{stem}.{ext}',dpi=300,bbox_inches=None)
    if compact:
        plt.close(fig)
        assert kept==preserved()
        print(OUT/f'{stem}.png')
        return metadata
    fig.savefig(OUT/'verification/preview_120dpi.png',dpi=120,bbox_inches=None)
    # Review details are excerpts of the same live figure, not separate calculations.
    for key,ax in axes.items():
        region=ax.get_tightbbox(renderer).transformed(fig.dpi_scale_trans.inverted())
        if key=='d':region=Bbox.union([region,Bbox.from_bounds(6/25.4,72/25.4,95/25.4,4/25.4)])
        if key=='h':region=Bbox.union([region,Bbox.from_bounds(84/25.4,66/25.4,98/25.4,7/25.4)])
        fig.savefig(OUT/'panels'/f'{key}.png',dpi=200,bbox_inches=region.expanded(1.04,1.08))
    for name,mm in [('mechanism',[0,166,183,116]),('outcomes',[0,65,183,103])]:
        x,y,bw,bh=mm
        fig.savefig(OUT/f'figure4_{name}.png',dpi=200,
                    bbox_inches=Bbox.from_bounds(x/25.4,y/25.4,bw/25.4,bh/25.4))
    plt.close(fig)
    render_supplement(data)
    render_boxes(boxes,summary)
    assert kept==preserved()
    print(OUT/'figure4_revised.png')


def render_supplement(data):
    fig,axs=plt.subplots(1,2,figsize=(183/25.4,80/25.4))
    fig.subplots_adjust(left=.09,right=.98,bottom=.24,top=.80,wspace=.55)
    for ax,response,name in zip(axs,('K3','input'),('e','f')):
        variance_curves(ax,data,response)
        ax.set(ylim=(.8,1.45),yticks=[.8,1.,1.2,1.4])
        panel_label(ax,name,dx=-.22)
    fig.text(.02,.94,'All 57 B SD settings; circles: α=0.25; squares: α=0.5; dashed/solid: βmax=0/0.8.',fontsize=9)
    finalize(fig,'Same model and QMC points; ratios use the A-only variance at the corresponding stage.',height_in=.25)
    fig.texts[-1].set_fontsize(8)
    fig.subplots_adjust(left=.09,right=.98,bottom=.28,top=.78,wspace=.55)
    for ext in ('png','svg'):fig.savefig(OUT/f'continuous_variance.{ext}',dpi=300,bbox_inches=None)
    plt.close(fig)


def render_boxes(boxes,summary):
    fig,axs=plt.subplots(1,2,figsize=(183/25.4,85/25.4))
    fig.subplots_adjust(left=.09,right=.97,bottom=.30,top=.78,wspace=.5)
    for ax,response in zip(axs,('K3','input')):
        distribution_plot(ax,boxes,summary,response)
        ax.set_title(('F' if response=='K3' else 'G')+' distribution; B SD = 0.28',pad=16)
    finalize(fig,'Boxes: Q1–Q3; white line: median; diamond: mean; whiskers: 1.5 IQR; all outside values shown.\nNumbers: variance / A. Same conditions and QMC points as the variance-change panels.',height_in=.3)
    fig.texts[-1].set_fontsize(8)
    fig.subplots_adjust(left=.09,right=.97,bottom=.32,top=.78,wspace=.5)
    for ext in ('png','svg'):fig.savefig(OUT/f'boxplot_comparison.{ext}',dpi=300,bbox_inches=None)
    plt.close(fig)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--compact',action='store_true')
    parser.add_argument('--merged',action='store_true')
    parser.add_argument('--inside',action='store_true')
    parser.add_argument('--wider',action='store_true')
    parser.add_argument('--notation',action='store_true')
    args=parser.parse_args()
    wider = args.wider or args.notation
    inside = args.inside or wider
    merged = args.merged or inside
    main(compact=args.compact or merged, merged=merged, inside=inside,
         wider=wider, professor_notation=args.notation)
