"""New explanatory curves from the existing forward model, without integration."""
import csv
import importlib.util
import sys
from dataclasses import replace

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from data import ROOT, OUT
sys.path.insert(0, str(ROOT/'code/scripts'))
from _figstyle import C_BLUE, C_VERM, C_REPORT_IDENTITY, C_REPORT_GREY

spec=importlib.util.spec_from_file_location('figure4_forward', ROOT/'code/scripts/261029_multilayer_candidates/model.py')
model=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=model
spec.loader.exec_module(model)
CFG=model.Config(s=.19,rho=1.,uptake_max=0.,beta_max=.8)


def curves():
    exposure=np.linspace(0.,.7,701)
    beta=CFG.beta_max*exposure/(CFG.reg_half+exposure)
    # Check the Hill curve against its actual application in the original model.
    x=np.zeros((8,1));x[2]=1.
    for e,b in zip(exposure,beta):
        cfg=replace(CFG,candidate_dose=float(e/(.5*.595)))
        out=model.evaluate(x,cfg,'regulator')
        assert np.isclose(out['eadded'][0],e,atol=1e-14)
        assert np.isclose(out['ra'][0],.5+.095*(1-b),atol=1e-14)
    y=np.linspace(-np.sqrt(3),np.sqrt(3),501)
    x=np.zeros((8,len(y)));x[2]=y
    alone=model.evaluate(x,CFG,'A')
    added=model.evaluate(x,CFG,'regulator')
    out={'exposure':exposure,'beta':beta,'Y':y,'baseline':alone['ra'],
         'after':added['ra'],'e_B':added['eadded']}
    x=np.zeros((8,3));x[2]=[-1.,0.,1.]
    example=model.evaluate(x,CFG,'regulator')
    out['examples']={'Y':x[2],'baseline':model.evaluate(x,CFG,'A')['ra'],
                     'after':example['ra'],'e_B':example['eadded']}
    rows=[]
    for e,b in zip(exposure,beta):
        rows.append(dict(panel='b',input=float(e),e_B=float(e),beta=float(b),
                         baseline_fraction='',after_fraction=''))
    for y,pre,post,e in zip(y,out['baseline'],out['after'],out['e_B']):
        rows.append(dict(panel='c',input=float(y),e_B=float(e),
                         beta=float(.8*e/(.25+e)),baseline_fraction=float(pre),after_fraction=float(post)))
    with (OUT/'mechanism_curves.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    return out


def schematic(ax, professor_notation=False):
    ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    def text(x,y,s,**kwargs):
        return ax.text(x,y,s,ha='center',va='center',fontsize=9,**kwargs)
    def arrow(a,b,color='black',style='-'):
        ax.annotate('',b,a,arrowprops=dict(arrowstyle='->',lw=2.0,color=color,linestyle=style,
                                         shrinkA=0,shrinkB=0))
    for herb, y in (('A', .88), ('B', .16)):
        text(.095, y, f'{herb} component\namount $c_{herb}$')
        text(.21, y, r'$\times$')
        text(.333, y, f'{herb} absorption\nfraction')
        text(.451, y, '$=$')
        text(.55, y, f'{herb} exposure\n$e_{herb}$')
    text(.75,.88,'Targets')
    arrow((.62,.88),(.70,.88))
    if professor_notation:
        text(.866,.88,r'$a_f+\varepsilon_f$')
        text(.974,.88,r'$f$')
        arrow((.80,.88),(.825,.88))
        arrow((.907,.88),(.949,.88))
        text(.87,1.05,r'$f=(a_f+\varepsilon_f)/(3+a_f+\varepsilon_f)$')
    else:
        text(.87,.88,'G');text(.96,.88,'F')
        arrow((.80,.88),(.85,.88));arrow((.89,.88),(.94,.88))
        text(.87,1.05,r'$F=G/(3+G)$')
    text(.075,.52,'Shared\ncondition Y',color=C_REPORT_IDENTITY)
    arrow((.15,.58),(.29,.716),C_REPORT_GREY)
    arrow((.15,.44),(.29,.324),C_REPORT_GREY)
    ax.add_patch(Rectangle((.42,.37),.26,.37,facecolor='white',edgecolor=C_BLUE,lw=1.1))
    text(.55,.555,r'$\beta(e_B)$: Y deviation ↓'+'\n'+
         r'$\alpha e_B/(0.25+e_B)$:'+'\nremaining fraction ↑',color=C_BLUE)
    arrow((.55,.29),(.55,.37),C_BLUE)
    arrow((.42,.65),(.372,.716),C_BLUE)
    arrow((.66,.16),(.75,.83),C_VERM)
    text(.845,.49,'or')
    text(.865,.29,'Effect B:\ndirect target input',color=C_VERM)
    text(.845,.70,'Regulating B:\nA absorption',color=C_BLUE)


def hill(ax, data):
    ax.plot(data['exposure'],100*data['beta'],color=C_BLUE,lw=2.4,gid='hill-beta-on')
    ax.plot(data['exposure'],np.zeros_like(data['exposure']),color=C_BLUE,lw=2.4,ls='--',
            clip_on=False,gid='hill-beta-off')
    ax.axhline(80,color=C_REPORT_GREY,lw=1.1,ls=':')
    ax.plot([.25,.25],[0,40],color=C_REPORT_GREY,lw=1.1,ls=':')
    ax.plot([0,.25],[40,40],color=C_REPORT_GREY,lw=1.1,ls=':')
    ax.plot(.25,40,'o',color='black',ms=4.6)
    ax.text(.29,34,r'$e_B=0.25$'+'\n40% reduction',fontsize=9,va='top')
    ax.text(.68,82,r'Upper limit: $\beta_{\max}=0.8$',ha='right',fontsize=9)
    ax.text(.67,66,r'$\beta(e_B)=0.8\,e_B/(0.25+e_B)$',ha='right',fontsize=9)
    ax.text(.68,4,r'$\beta_{\max}=0$',ha='right',fontsize=9)
    ax.set(xlim=(0,.7),ylim=(-5,91),xticks=[0,.25,.5,.7],yticks=[0,40,80],
           xlabel=r'B exposure $e_B$ (model units)',ylabel=r'Y sensitivity reduction (%)')
    ax.set_title('Exposure → regulation',pad=7)


def absorption(ax,data):
    pre,post=100*data['baseline'],100*data['after']
    ax.plot(pre,pre,color=C_REPORT_IDENTITY,ls='--',lw=2.4,gid='absorption-baseline')
    ax.plot(pre,post,color=C_BLUE,lw=2.4,gid='absorption-regulated')
    for x,y in zip(100*data['examples']['baseline'],100*data['examples']['after']):
        ax.plot(x,y,'o',color=C_BLUE,ms=4.6)
        if abs(x-y)>1e-6:
            ax.annotate('',(x,y),(x,x),arrowprops=dict(arrowstyle='->',color=C_BLUE,lw=1.2,
                                                     shrinkA=2,shrinkB=2))
    ax.text(35,63,r'$c_B=0.50,\ \alpha=0$'+'\n'+r'$\beta_{\max}=0.8$',fontsize=9)
    handles=[Line2D([],[],color=C_REPORT_IDENTITY,lw=2.4,ls='--',label='A only'),
             Line2D([],[],color=C_BLUE,lw=2.4,label='A + regulating B')]
    ax.legend(handles=handles,loc='lower right',fontsize=9,handlelength=1.6,
              borderpad=.1,labelspacing=.3)
    ax.set(xlim=(33,67),ylim=(33,67),xticks=[35,50,65],yticks=[35,50,65],
           xlabel='A absorption before\nregulation (%)',ylabel='A absorption after\nregulation (%)')
    ax.set_title('Absorption before and after',pad=7)


def render_detail(data):
    """Separate readable a-c view; no manuscript insertion or PDF export."""
    import json
    import matplotlib.pyplot as plt
    from matplotlib.text import Text
    from _figstyle import panel_label,finalize
    fig=plt.figure(figsize=(183/25.4,116/25.4))
    bounds={'a':[7,73,170,38],'b':[19,20,65,34],'c':[113,20,65,34]}
    axes={k:fig.add_axes([v[0]/183,v[1]/116,v[2]/183,v[3]/116]) for k,v in bounds.items()}
    schematic(axes['a']);hill(axes['b'],data);absorption(axes['c'],data)
    for key,ax in axes.items():
        panel_label(ax,key,dx=-3/170 if key=='a' else -13/65,dy=.98 if key=='a' else 1.02)
        ax.texts[-1].set_fontsize(12)
    footer=('Hypothetical functions: baseline absorption mean 50%, SD 9.5 percentage points; fully shared Y.\n'
            'b: Hill exponent 1; half-exposure 0.25. c: B component amount = 0.50; α = 0; β_max = 0.8.')
    import warnings
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='This figure includes Axes')
        finalize(fig,footer,height_in=.3)
    fig.texts[-1].set_fontsize(8);fig.texts[-1].set_position((.025,.009))
    fig.canvas.draw();renderer=fig.canvas.get_renderer();w,h=fig.canvas.get_width_height()
    outside=[]
    for artist in fig.findobj(Text):
        if artist.get_visible() and artist.get_text().strip():
            box=artist.get_window_extent(renderer)
            if box.x0<0 or box.y0<0 or box.x1>w or box.y1>h:outside.append(artist.get_text())
    assert not outside,outside
    (OUT/'verification/detail_checks.json').write_text(json.dumps({'size_mm':[183,116],'text_outside_canvas':outside}))
    for ext in ('png','svg'):fig.savefig(OUT/f'figure4_mechanism.{ext}',dpi=300,bbox_inches=None)
    plt.close(fig)
