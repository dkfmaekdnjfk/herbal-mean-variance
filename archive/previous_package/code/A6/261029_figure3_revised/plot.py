"""Redraw Figure 3 and supplementary panels from the existing published summaries."""
import sys
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from data import ROOT, load_inputs, unique

sys.path.insert(0, str(ROOT / 'code/scripts'))
from _figstyle import apply_style, panel_label, finalize, C_BLUE, C_VERM, C_BLACK

OUT = ROOT / 'results/final/261029_figure3_revised'
shi, chen, contrasts, li, li_contrasts = load_inputs()
apply_style()
mpl.rcParams.update({'savefig.bbox':None,'axes.labelsize':9,'axes.titlesize':9,
 'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'axes.linewidth':1.1})


def save(fig, name):
    OUT.mkdir(parents=True,exist_ok=True)
    for ext in ('png','pdf','svg'):
        fig.savefig(OUT / f'{name}.{ext}',dpi=300,bbox_inches=None)
    plt.close(fig)


def contrast(ax, adjusted=False):
    keys=['berberine_increase_evodiamine_high','evodiamine_increase_berberine_zero','berberine_up_evodiamine_down']
    labels=['Both − Evo','Ctrl − Evo','Ber − Evo']
    ax.axvline(0,color='0.55',lw=1,ls='--',zorder=0)
    for cell,color,marker,offset in [('HCT116',C_BLACK,'o',.16),('RKO','0.5','s',-.16)]:
        for i,key in enumerate(keys):
            r=unique(contrasts,table=2,endpoint='cell_viability',cell_line=cell,comparison=key)
            value=float(r['estimate']); low,high=r['bonferroni_ci95' if adjusted else 'ci95']
            if key=='evodiamine_increase_berberine_zero': value,low,high=-value,-high,-low
            ax.errorbar(value,2-i+offset,xerr=[[value-low],[high-value]],fmt=marker,color=color,ms=4.5,capsize=2.5,elinewidth=1.3)
    ax.set_yticks([2,1,0],labels); ax.set_ylim(-.5,2.55)
    ax.set_xlim((-130,90) if adjusted else (-58,37))
    ax.set_xlabel('Change in viability from Evo-only (% points)')
    ax.legend(handles=[Line2D([],[],color=C_BLACK,marker='o',ls='',label='HCT116'),
                       Line2D([],[],color='0.5',marker='s',ls='',label='RKO')],loc='lower left',ncol=2)


def main_figure():
    fig=plt.figure(figsize=(183/25.4,185/25.4))
    gs=fig.add_gridspec(2,2,left=.105,right=.97,top=.955,bottom=.12,hspace=.49,wspace=.35,height_ratios=[1.1,1])
    a=fig.add_subplot(gs[0,0]); c=fig.add_subplot(gs[0,1]); b=fig.add_subplot(gs[1,:])
    for evo,color,marker,ls in [(0,C_BLUE,'o','-'),(45,C_VERM,'s','--')]:
        rows=sorted((r for r in shi if r['evodiamine_uM']==evo),key=lambda r:r['berberine_uM'])
        assert len(rows)==6
        a.plot([r['berberine_uM'] for r in rows],[float(r['printed_percent']['G2_M']) for r in rows],color=color,marker=marker,ls=ls,lw=1.6,ms=4.5,label=f'Evo {evo} µM')
    # Four points are highlighted without implying paired measurements or a time trajectory.
    for ber,evo in [(5,0),(30,0),(5,45),(30,45)]:
        r=unique(shi,berberine_uM=ber,evodiamine_uM=evo)
        a.scatter([ber],[float(r['printed_percent']['G2_M'])],s=78,facecolors='none',edgecolors='black',linewidths=.85,zorder=4)
    a.set(xlim=(-1,32),ylim=(0,85),xlabel='Berberine (µM)',ylabel='Cells in G2 / M (%)',title='Shi2013 · AGS cells')
    a.set_xticks([0,1,5,10,15,30],['0','','5','10','15','30']);a.tick_params(axis='x',labelrotation=35)
    a.annotate('1',xy=(1,0),xycoords=a.get_xaxis_transform(),xytext=(4,-18),textcoords='offset points',fontsize=8,ha='left')
    a.legend(loc='upper right'); panel_label(a,'a')
    a.text(.03,.03,'Selected: (Ber, Evo) µM\nFrom (5,0): Evo +38.66; Ber −4.45 pp\nBoth +16.59; Ber at Evo 45: −22.07 pp',transform=a.transAxes,fontsize=8,va='bottom',bbox=dict(facecolor='white',edgecolor='none',alpha=.92,pad=2))
    for ids,label,marker,ls in [([6,7],'SalB 0.5; But 0','s','--'),([8,9],'SalB 0; But 0.5','^',':')]:
        c.errorbar([float(li[i]['For']) for i in ids],[float(li[i]['cTnI_mean']) for i in ids],yerr=[float(li[i]['cTnI_sd']) for i in ids],color='0.2',marker=marker,linestyle=ls,ms=4,lw=1.6,elinewidth=1.1,capsize=2.5,label=label)
    c.set(xlim=(-.06,.56),ylim=(4,10),xlabel='For fraction (TanIIA = 0.5 − For)',ylabel='cTnI (ng/mL)',title='Li2026 · TanIIA / For replacement')
    c.set_xticks([0,.5]);c.set_yticks([4,6,8,10]);c.legend(loc='upper left')
    le=unique(li_contrasts,component_A='TanIIA',component_B='For',rows='6;7;8;9',outcome='cTnI',n_assumed='6')
    c.text(.03,.03,f"ΔBut − ΔSalB = {float(le['estimate']):+.2f} [{float(le['simultaneous_low']):.2f}, {float(le['simultaneous_high']):.2f}]",transform=c.transAxes,fontsize=8,va='bottom')
    panel_label(c,'b')
    contrast(b); b.set_title('Chen2022 · selected contrasts and conditional 95% intervals');panel_label(b,'c',dx=-.14,dy=1.12)
    finalize(fig,'Shi: reported values, variability unreported. Li: means ± SD; fractions by volume.',
             'Chen c: unadjusted CI, independent n=3 assumed. Li b: adjusted CI, independent n=6 assumed.',height_in=.52)
    for t in fig.texts:t.set_fontsize(8)
    pos=b.get_position();b.set_position([.20,pos.y0,.76,pos.height])
    save(fig,'figure3')


def supplement():
    fig=plt.figure(figsize=(183/25.4,190/25.4))
    gs=fig.add_gridspec(2,2,left=.11,right=.97,top=.95,bottom=.12,hspace=.58,wspace=.40)
    a=fig.add_subplot(gs[0,0]);cg=gs[0,1].subgridspec(1,2,wspace=.27)
    b1=fig.add_subplot(cg[0,0]);b2=fig.add_subplot(cg[0,1],sharey=b1)
    c=fig.add_subplot(gs[1,:])
    coords=[(5,0),(30,0),(5,45),(30,45)]
    vals=[float(unique(shi,berberine_uM=ber,evodiamine_uM=evo)['printed_percent']['G2_M']) for ber,evo in coords]
    for x,(y,evo) in enumerate(zip(vals,[0,0,45,45])):
        a.scatter(x,y,color=C_BLUE if evo==0 else C_VERM,marker='o' if evo==0 else 's',s=25,zorder=3)
        a.annotate(f'{y:.2f}',(x,y),xytext=(0,5),textcoords='offset points',ha='center',fontsize=8)
    a.set(xlim=(-.5,3.5),ylim=(0,85),ylabel='Cells in G2 / M (%)',title='Shi2013 · selected conditions')
    a.set_xticks(range(4),['5, 0','30, 0','5, 45','30, 45']);a.set_xlabel('Ber, Evo (µM)');panel_label(a,'a')
    a.text(.02,.02,'From (5,0): Ber + = −4.45 pp\nEvo + = +38.66; both + = +16.59 pp\nBer + at Evo 45 = −22.07 pp',transform=a.transAxes,va='bottom',fontsize=8,bbox=dict(facecolor='white',edgecolor='none',alpha=.9,pad=2))
    for ax,cell in [(b1,'HCT116'),(b2,'RKO')]:
        rec=unique(chen['endpoints'],table=2,cell_line=cell,endpoint='cell_viability');order=[0,2,1,3]
        ax.errorbar(range(4),[rec['means'][i] for i in order],yerr=[rec['sds'][i] for i in order],fmt='o',color=C_BLACK,ms=4,elinewidth=1.1,capsize=2.5)
        ax.set(xlim=(-.45,3.45),ylim=(40,110),title=cell);ax.set_xticks(range(4),['Ctrl','Evo','Ber','Both']);ax.tick_params(axis='x',rotation=45,length=0);ax.set_yticks([40,60,80,100])
    b1.set_ylabel('Cell viability (%)');b2.tick_params(labelleft=False)
    b2.text(1,86,'Evo SD 0.51',fontsize=8,ha='center')
    panel_label(b1,'b',dx=-.28,dy=1.03)
    contrast(c,adjusted=True);c.set_title('Chen2022 · Bonferroni simultaneous 95% intervals');panel_label(c,'c',dx=-.14,dy=1.12)
    finalize(fig,'Shi: variability unreported. Chen: means ± SD (b), Ber 30 and Evo 0.8 µM.',
             'Chen c: 16-contrast Bonferroni intervals, independent n=3 assumed; same data as Figure 3.',height_in=.52)
    for t in fig.texts:t.set_fontsize(8)
    pos=c.get_position();c.set_position([.20,pos.y0,.76,pos.height])
    save(fig,'figure3_supplement')

if __name__=='__main__':
    main_figure();supplement();print(OUT)
