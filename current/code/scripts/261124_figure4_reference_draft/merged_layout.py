"""Merge the saved saturation contrasts; retain the existing review typography."""
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from _figstyle import C_BLUE, C_GREY, C_VERM

SIZE_MM = (183, 245)
BOUNDS_MM = {
    'a': [7, 209, 170, 30], 'b': [18, 160, 72, 36],
    'c': [117, 160, 59, 36], 'd': [18, 83, 77, 46],
    'e': [124, 83, 52, 42],
    'g': [18, 25, 75, 26], 'h': [124, 25, 54, 26],
}


def merge_variance(ax, summary):
    """Use each stage's own A baseline; plot all eight existing contrasts."""
    ax.clear()
    rows = [r for r in summary if r['candidate'] == 'regulator']
    assert len(rows) == 8
    centers = {(.25, 'input'): 3.5, (.25, 'K3'): 2.55,
               (.5, 'input'): 1.25, (.5, 'K3'): .3}
    for row in rows:
        y = centers[(row['alpha'], row['response'])]
        y += .18 if row['beta_max'] == 0 else -.18
        color = C_GREY if row['beta_max'] == 0 else C_BLUE
        ax.barh(y, 100 * (row['ratio'] - 1), height=.29, color=color,
                zorder=3, gid=f"variance-change-{row['response']}-{row['index']}")
    ax.axvline(0, color='black', lw=1.2, zorder=2)
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0, pad=5)
    ax.set(xlim=(-20, 45), ylim=(-.25, 4.2), xticks=[-20, 0, 20, 40],
           yticks=[3.5, 2.55, 1.25, .3],
           yticklabels=['G (before)', 'F (after)', 'G (before)', 'F (after)'],
           xlabel='Variance change vs A (%)')
    ax.set_xlabel(ax.get_xlabel(), fontsize=11)
    ax.tick_params(axis='both', labelsize=10)
    ax.tick_params(axis='x', bottom=True, labelbottom=True)
    for y, alpha in [(4.02, .25), (1.8, .5)]:
        ax.text(.02, y, rf'$\alpha={alpha:g}$', ha='left', va='center',
                transform=ax.get_yaxis_transform(), fontsize=10)
    ax.set_title('Saturation contrast', fontsize=11, y=1.38, pad=0)
    ax.text(.5, 1.21, r'$\sigma_{c,B}=0.28$', transform=ax.transAxes,
            ha='center', va='center', fontsize=9.5)
    handles = [Patch(facecolor=color, label=rf'$\beta_{{max}}={value:g}$')
               for color, value in [(C_GREY, 0), (C_BLUE, .8)]]
    ax.legend(handles=handles, loc='lower center', bbox_to_anchor=(.5, 1.025),
              ncol=2, fontsize=10, handlelength=.8, handletextpad=.3,
              columnspacing=.8, borderpad=0, borderaxespad=0, frameon=False)
    return rows


def apply(fig, axes, summary):
    """Modify layout only after the original compact typography is applied."""
    axes.pop('f').remove()
    for item in list(fig.legends):
        item.remove()
    for item in list(fig.texts):
        if item.get_text().startswith('e–f: B component SD ='):
            item.remove()
    for key, ax in axes.items():
        x, y, width, height = BOUNDS_MM[key]
        ax.set_position([x / 183, y / 245, width / 183, height / 245])
        for item in list(ax.texts):
            if item.get_text() in tuple('abcdefgh'):
                item.remove()
    rows = merge_variance(axes['e'], summary)
    for key in ('b', 'c'):
        ax = axes[key]
        ax.set_title(ax.get_title(), fontsize=11, y=1.1, pad=0)
        ax._autotitlepos = False
    axes['b'].set_ylabel('Y sensitivity\nreduction (%)', fontsize=11)
    # c's condition is inside its empty upper-left region, below the shared title.
    for item in axes['c'].texts:
        if item.get_text().startswith('$c_B='):
            item.set(position=(.035, .985), ha='left', va='top')
            item.set_text(r'$c_B=0.50,\ \alpha=0$'+'\n'+r'$\beta_{max}=0.8$')
    axes['d'].set_title(axes['d'].get_title(), fontsize=11, y=1.26, pad=0)
    axes['d']._autotitlepos = False
    for item in axes['d'].texts:
        if item.get_text().startswith('α:'):
            item.set_y(1.11)
    handles = [Line2D([], [], marker='o', color=C_BLUE, mfc=face,
                      ms=5, lw=2.4, ls=style, label=rf'$\sigma_{{c,B}}={q:g}$')
               for q, face, style in [(.05, 'white', '--'), (.28, C_BLUE, '-')]]
    handles[0].set_dashes([2, 1.7])
    axes['d'].legend(handles=handles, loc='upper left', fontsize=10,
                     handlelength=2.8, handletextpad=.45, borderpad=.15,
                     labelspacing=.2, frameon=True, facecolor='white',
                     edgecolor='none', framealpha=1)
    # One centered candidate legend belongs to both selection panels.
    from selection import COLORS, NAMES
    shared = [Patch(facecolor=COLORS[k], label=NAMES[k]) for k in COLORS]
    fig.legend(handles=shared, loc='center', bbox_to_anchor=(.52, 67 / 245),
               ncol=3, fontsize=10, handlelength=1., handletextpad=.4,
               columnspacing=1.4, frameon=False)
    fig.text(54 / 183, 67 / 245, 'f–g:', fontsize=10,
             ha='right', va='center')
    for ax in (axes['g'], axes['h']):
        ax.set_title(ax.get_title(), fontsize=11, y=1.27, pad=0)
        ax._autotitlepos = False
    for item in list(axes['h'].texts):
        if item.get_text() == 'Dot: g switch; borders: ties':
            item.remove()
    for patch in axes['h'].patches:
        if patch.get_hatch():
            patch.set_hatch(None)
            patch.set_facecolor(C_VERM)
            patch.set_edgecolor('none')
    display = {'a': 'a', 'b': 'b', 'c': 'c', 'd': 'd',
               'e': 'e', 'g': 'f', 'h': 'g'}
    for key, ax in axes.items():
        _, _, width, height = BOUNDS_MM[key]
        dx = -3 if key == 'a' else -39 if key == 'h' else -11
        dy = -.6 if key == 'a' else 2 if key in ('b', 'c') else 10 if key == 'd' else 16 if key == 'e' else 7
        ax.text(dx / width, .98 if key == 'a' else 1 + dy / height,
                display[key], transform=ax.transAxes, ha='left', va='bottom',
                fontsize=13.5, fontweight='bold')
    for item in fig.texts:
        if item.get_text().startswith('Hypothetical;'):
            item.set_text('Hypothetical; higher F is beneficial. d–g: A dose = B dose = 1; K = 3; '
                          '32,768 QMC points.\n'
                          'Absorption: mean 50%, SD 9.5 percentage points; shared Y. '
                          'e: variance change vs stage-matched A.\n'
                          'f: Δmean − λΔvariance over A. g: highest score; dot = f switch; '
                          'boundaries = equal-score λ.')
            item.set_fontsize(9.5)
    return SIZE_MM, BOUNDS_MM, display, rows
