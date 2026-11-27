"""Repack the same Figure 4 artists and apply the shared review typography."""
from matplotlib.lines import Line2D
from matplotlib.text import Annotation
from _figstyle import C_BLUE

SIZE_MM = (183, 245)
BOUNDS_MM = {
    'a': [7, 209, 170, 30], 'b': [18, 159, 62, 31],
    'c': [110, 155, 66, 41], 'd': [18, 79, 77, 50],
    'e': [116, 108, 60, 23], 'f': [116, 78, 60, 23],
    'g': [18, 25, 75, 26], 'h': [124, 25, 54, 28],
}


def apply(fig, axes):
    """Keep a–h, all source coordinates, font roles, and explanatory definitions."""
    width, height = SIZE_MM
    fig.set_size_inches(width / 25.4, height / 25.4, forward=True)
    axes['c'].set_aspect('auto')
    for name, ax in axes.items():
        x, y, w, h = BOUNDS_MM[name]
        ax.set_position([x/width, y/height, w/width, h/height])
        if name in ('d', 'e', 'f', 'g'):
            ax.title.set_position((.5, 1.))
            ax._autotitlepos = True
            ax.set_title(ax.get_title(), pad=18)
        elif name=='c':
            ax.set_title(ax.get_title(),pad=12)
        # Panel labels occupy fixed millimetres rather than growing with axes height.
        label = next(t for t in ax.texts if t.get_text() == name)
        label.set_position(((-3/w if name=='a' else -39/w if name=='h' else -11/w),
                            .98 if name=='a' else 1+(1.5 if name=='c' else 3 if name=='h' else 5)/h))
    for item in list(fig.legends):
        item.remove()
    # Two SD conditions fit in the unused upper-left part of d.
    axes['d'].legend(handles=[Line2D([], [], marker='o', ls=ls, color=C_BLUE,
                      mfc=face, ms=5, lw=2.4, label=rf'$\sigma_{{c,B}}={q:g}$')
                      for q, face, ls in [(.05,'white','--'),(.28,C_BLUE,'-')]],
                     loc='upper left', fontsize=9, handlelength=1.5,
                     handletextpad=.3, borderpad=.15, labelspacing=.2,
                     frameon=True, facecolor='white', edgecolor='none', framealpha=1)
    # e–f: one condition, one beta legend, and one horizontal scale.
    variance_group(fig,axes)
    for name in ('e','f'):
        for line in axes[name].lines:
            if list(line.get_xdata())==[0,0]:
                line.set_ydata([-.12,1.95])
    for item in axes['a'].texts:
        if isinstance(item,Annotation):
            if item.xy==(.75,.83):
                item.arrow_patch.set_connectionstyle('arc3,rad=0.28')
        elif item.get_text()=='Effect B:\ndirect target input':
            item.set_x(.845)
    for item in axes['g'].texts:
        if item.get_text()=='Bold:\npreferred':
            item.set_text('Bold: preferred')
            item.set_position((.01,.025))
    from selection import legend
    shared = legend(fig, 65/height, horizontal=True)
    shared.set_bbox_to_anchor((.73, 65/height))
    # Move the h key beside the table heading to free its shared legend row.
    for item in axes['h'].texts:
        if item.get_text() == 'Dot: g switch; borders: ties':
            item.set_text('Dot: g switch; borders: ties')
            item.set_position((.5, 1.))
            item.xyann = (0, 5)
    for item in fig.texts:
        if item.get_text().startswith('Shared-Y damping limit:'):
            item.set_position((15/width, 205/height))
        elif item.get_text().startswith('Hypothetical;'):
            item.set_position((.025, .007))
    from typography import apply as apply_typography
    apply_typography(fig,axes)
    return SIZE_MM, BOUNDS_MM


def variance_group(fig,axes):
    """Give the saved variance contrasts the space occupied by repeated headers."""
    source=axes['e'].get_legend()
    handles=source.legend_handles
    labels=[item.get_text() for item in source.texts]
    for name in ('e','f'):
        ax=axes[name]
        ax.get_legend().remove()
        for item in list(ax.texts):
            if item.get_text().startswith('B component SD ='):
                item.remove()
        ax.set_ylim(-.12,2.08)
        ax.set_title('F: After saturation' if name=='e' else 'G: Before saturation',
                     pad=3,fontsize=10)
        label=next(item for item in ax.texts if item.get_text()==name)
        label.set_y(1+1.5/BOUNDS_MM[name][3])
    axes['e'].set_xlabel('')
    axes['e'].tick_params(axis='x',which='both',bottom=False,labelbottom=False)
    fig.text(146/183,142/245,'e–f: B component SD = 0.28',ha='center',va='center',fontsize=8)
    fig.legend(handles=handles,labels=labels,loc='center',bbox_to_anchor=(146/183,138/245),
               ncol=2,fontsize=9,handlelength=.8,columnspacing=.7,
               handletextpad=.3,borderpad=.1)
