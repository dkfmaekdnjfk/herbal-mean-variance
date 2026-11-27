"""One typography profile for the 183 mm Figure 4 review version."""
from matplotlib.text import Text

PROFILE = {8.: 9.5, 9.: 10., 10.: 11., 12.: 13.5}


def apply(fig, axes):
    """Enlarge roles uniformly; retain mathematical subscript typesetting."""
    for item in fig.findobj(Text):
        item.set_fontsize(PROFILE.get(item.get_fontsize(),item.get_fontsize()))
    for ax in axes.values():
        ax.tick_params(axis='both',which='both',labelsize=10)
    axes['b'].set_xlabel(r'B exposure $e_B$ (model units)',fontsize=11)
    axes['c'].set_xlabel('A absorption before regulation (%)',fontsize=11)
    axes['c'].set_ylabel('A absorption\nafter regulation (%)',fontsize=11)
    for item in axes['a'].texts:
        if item.get_text().startswith(r'$\beta(e_B)$:'):
            item.set_linespacing(.95)
        elif item.get_text() in ('Regulating B:\nA absorption','or','Effect B:\ndirect target input'):
            item.set_y(item.get_position()[1]-.03)
    for item in axes['b'].texts:
        if item.get_text()=='b':
            item.set_y(1+8/31)
        elif item.get_text()=='$e_B=0.25$\n40% reduction':
            item.set_y(40)
    for item in axes['g'].texts:
        if item.get_text()=='Bold: preferred':
            item.set_y(.065)
    for item in axes['c'].texts:
        if item.get_text().startswith('$c_B='):
            item.set_y(.99)
    axes['h'].set(ylim=(7.5,-.5))
    axes['h'].set_title(axes['h'].get_title(),pad=18,fontsize=11)
    for item in fig.texts:
        if item.get_text().startswith('Shared-Y damping limit:'):
            item.set_y(206/245)
        elif item.get_text().startswith('Hypothetical;'):
            item.set_y(.004)
