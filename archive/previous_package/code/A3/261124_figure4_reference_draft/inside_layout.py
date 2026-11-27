"""Place conditions within plots and reuse the verified review typography."""
from matplotlib.lines import Line2D
from matplotlib.text import Annotation
from matplotlib.transforms import offset_copy
from _figstyle import C_BLUE, C_GREY
from merged_layout import BOUNDS_MM as MERGED_BOUNDS

SIZE_MM = (183, 231)
BOUNDS_MM = {key: values.copy() for key, values in MERGED_BOUNDS.items()}
for _key in ('a', 'b', 'c'):
    BOUNDS_MM[_key][1] -= 14
for _key in ('d', 'e'):
    BOUNDS_MM[_key][1] -= 4


def internal_d(ax, roomier=False, beta_key_offset_mm=0):
    """Alpha values are already on the curves; keep both condition keys inside."""
    for item in list(ax.texts):
        if item.get_text().startswith('α:'):
            item.remove()
    sd_key = ax.get_legend()
    if roomier:
        sd_key = ax.legend(handles=sd_key.legend_handles,
                           labels=[t.get_text() for t in sd_key.texts],
                           loc='upper left', bbox_to_anchor=(.01, 1.027),
                           fontsize=10, handlelength=2.8, handletextpad=.7,
                           labelspacing=.4, borderpad=.25, frameon=True,
                           facecolor='white', edgecolor='none', framealpha=1)
    ax.add_artist(sd_key)
    handles = [Line2D([], [], color=color, lw=2.4,
                      label=rf'$\beta_{{max}}={value:g}$')
               for color, value in [(C_GREY, 0), (C_BLUE, .8)]]
    beta_anchor = offset_copy(ax.transAxes, fig=ax.figure, x=beta_key_offset_mm / 25.4, units='inches')
    beta_key = ax.legend(handles=handles, loc='upper left',
              bbox_to_anchor=(0, .767) if roomier else (0, .758),
              bbox_transform=beta_anchor,
              fontsize=10, handlelength=1.5, handletextpad=.65 if roomier else .45,
              labelspacing=.35 if roomier else .2,
              borderaxespad=0, borderpad=0, frameon=beta_key_offset_mm != 0,
              facecolor='white', edgecolor='none', framealpha=1)
    if roomier:
        for value, line in zip((0, .8), beta_key.legend_handles):
            # Inset the stroke only; the fixed handle box keeps text unmoved.
            cap = 0 if line.get_solid_capstyle() == 'butt' else line.get_linewidth()/2
            inset = 2*72/25.4 + cap + ax.spines['left'].get_linewidth()/2
            xs = line.get_xdata()
            start, end = float(xs[0]) + inset, float(xs[-1])
            assert start < end
            line.set_xdata([start+(end-start)*i/(len(xs)-1) for i in range(len(xs))])
            line.set_gid(f'd-beta-key-{value:g}')


def internal_e(ax):
    """Use the empty region beyond the short bars for the existing beta key."""
    for item in ax.texts:
        if item.get_text().startswith(r'$\sigma_{c,B}'):
            item.set_transform(ax.get_yaxis_transform())
            item.set(position=(.98, 4.12), ha='right', va='top')
        elif item.get_text().startswith(r'$\alpha='):
            item.set_x(0)
            if item.get_text() == r'$\alpha=0.25$':
                item.set(y=4.12, va='top')
    previous = ax.get_legend()
    handles = previous.legend_handles
    labels = [item.get_text() for item in previous.texts]
    ax.legend(handles=handles, labels=labels, loc='upper right',
              bbox_to_anchor=(.995, .86), ncol=1, fontsize=10,
              handlelength=.8, handletextpad=.3, labelspacing=.2,
              borderaxespad=0, borderpad=0, frameon=False)


def internal_f(ax):
    """Keep the representative settings above the curves, within the same axes."""
    for item in ax.texts:
        if item.get_text().startswith(r'$\alpha=0.25,'):
            item.set(position=(.5, .995), ha='center', va='top')
        elif item.get_text() == 'Effect → regulating':
            item.set(position=(45, .076), ha='center', va='top')
        elif isinstance(item, Annotation) and item.arrow_patch is not None:
            item.set_position((45, .055))
    for line in ax.lines:
        if line.get_gid() is None and line.get_linestyle() == ':':
            # The vertical switch guide stops below the internal condition line.
            line.set_ydata([0, .62])


def apply(fig, axes, wider=False, professor_notation=False):
    """Move rows; retain type and data, with an optional wider panel d."""
    width, height = SIZE_MM
    bounds = {key: values.copy() for key, values in BOUNDS_MM.items()}
    if wider:
        bounds['c'][0] = 111
        bounds['d'][2] = 88 if professor_notation else 84
        bounds['e'][0] = 122
    fig.set_size_inches(width / 25.4, height / 25.4, forward=True)
    for key, ax in axes.items():
        x, y, w, h = bounds[key]
        ax.set_position([x / width, y / height, w / width, h / height])
    panel_d = axes['d']
    internal_d(panel_d, roomier=wider, beta_key_offset_mm=2 if professor_notation else 0)
    if professor_notation:
        criterion = next(item for item in panel_d.texts if item.get_text() == 'Mean ≥ A\nVariance < A')
        y_min, y_max = panel_d.get_ylim()
        criterion.set_y(criterion.get_position()[1] + 1.5 * (y_max - y_min) / bounds['d'][3])
    internal_e(axes['e'])
    internal_f(axes['g'])
    # The title baselines are shared within each row, close to the plots.
    for key, baseline in [('d', 127), ('e', 127), ('g', 53), ('h', 53)]:
        _, bottom, w, h = bounds[key]
        ax = axes[key]
        ax.set_title(ax.get_title(), fontsize=11, y=(baseline-bottom)/h, pad=0)
        ax._autotitlepos = False
        letter = {'d': 'd', 'e': 'e', 'g': 'f', 'h': 'g'}[key]
        letter_y = baseline + 2 if key in ('g', 'h') else baseline
        label = next(t for t in ax.texts if t.get_text() == letter)
        label.set_y((letter_y-bottom)/h)
        if key != 'h':
            label.set_x(-11/w)
    for item in fig.legends:
        item.set_bbox_to_anchor((.52, 63 / height))
    for item in fig.texts:
        if item.get_text() == 'f–g:':
            item.set_y(63 / height)
        elif item.get_text().startswith('Shared-Y damping limit:'):
            item.set_y(192 / height)
        elif item.get_text().startswith('Hypothetical;'):
            item.set_y(.98 / height)
    return SIZE_MM, bounds
