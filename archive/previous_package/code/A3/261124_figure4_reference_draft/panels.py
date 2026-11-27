"""Numeric panels: alpha outcomes, beta mean difference, F and G variance."""
import sys
import numpy as np
from data import ROOT, ALPHAS, MARKERS, contrast, curve, numeric

sys.path.insert(0, str(ROOT / "code/scripts"))
from _figstyle import C_BLUE, C_GREY


def values(rows, field):
    return np.array([numeric(r, field) for r in rows])


def alpha_outcomes(ax, data):
    baseline = curve(data, 0., candidate="A")[0]
    ma = numeric(baseline, "mean")
    ax.axhspan(.72, 1., xmin=(ma - .199) / (.271 - .199), xmax=1,
               color=".94", zorder=0)
    ax.axvline(ma, color=".45", ls=":", lw=1.1)
    ax.axhline(1., color=".35", ls=":", lw=1.1)
    labels = {0.: (.206, .735), .25: (.215, .815),
              .5: (.247, .92), .75: (.241, 1.20)}
    for alpha in ALPHAS:
        rows = curve(data, alpha)
        xx, yy = values(rows, "mean"), values(rows, "ratio")
        ax.plot(xx, yy, color=C_BLUE, lw=2.4, gid=f"b-curve-{alpha}")
        for q in (.05, .28):
            r = next(r for r in rows if abs(numeric(r, "q") - q) < 1e-10)
            if alpha in (.25, .5):
                off = next(r for r in curve(data, alpha, beta=0.)
                           if abs(numeric(r, 'q') - q) < 1e-10)
                ax.annotate('', (numeric(r, 'mean'), numeric(r, 'ratio')),
                            (numeric(off, 'mean'), numeric(off, 'ratio')),
                            arrowprops=dict(arrowstyle='->', color='.5', lw=1.2), zorder=1)
                ax.plot(numeric(off, 'mean'), numeric(off, 'ratio'), marker=MARKERS[alpha],
                        ms=5.4, mec=C_GREY, mfc='white' if q == .05 else C_GREY,
                        ls='', color=C_GREY, gid=f'b-off-{alpha}-{q}')
            ax.plot(numeric(r, "mean"), numeric(r, "ratio"),
                    marker=MARKERS[alpha], color=C_BLUE, ms=5.4, mec=C_BLUE,
                    mfc="white" if q == .05 else C_BLUE, ls="", zorder=5,
                    gid=f"b-mark-{alpha}-{q}")
        label = f"α = {alpha:g}"
        ax.text(*labels[alpha], label, fontsize=9)
    ax.plot(ma, 1., "o", color="black", ms=5.3, zorder=6, gid="b-A")
    ax.text(ma + .002, .975, 'A', fontsize=9, va='top')
    ax.text(.258, .74, 'Mean ≥ A\nVariance < A', fontsize=8, ha='center', color='.3')
    ax.set(xlim=(.199, .271), ylim=(.72, 1.24),
           xlabel='Mean model output', ylabel=r"$\mathrm{Var}(F_{A+B})/\mathrm{Var}(F_A)$",
           xticks=[.20, .22, .24, .26], yticks=[.8, 1., 1.2])
    ax.set_title('Mean gain with less variance', pad=18)
    ax.text(.5, 1.04, 'Grey → blue: '+r'$\beta_{max}=0\ \to\ 0.8$', ha='center', fontsize=8,
            transform=ax.transAxes)


def mean_increment(ax, data):
    ax.axhline(0, color=".35", ls=":", lw=1.1)
    for alpha in (.25, .5):
        rows = contrast(data, alpha)
        ax.plot(values(rows, "q"), 1000 * values(rows, "delta_mean_beta"),
                color=C_BLUE, lw=2.4, marker=MARKERS[alpha], ms=5.2,
                markevery=[10, 28, 44, 56], clip_on=False, gid=f"c-curve-{alpha}")
        y = 1000 * numeric(rows[-1], "delta_mean_beta")
        ax.text(.272, y + .026, f"α = {alpha:g}", ha="right", fontsize=9)
    ax.set(xlim=(0, .28), ylim=(-.59, .04),
           xlabel=r"Manufacturing SD $\sigma_{c,B}$", ylabel=r"$1000\,\Delta\mu_F$",
           xticks=[0, .05, .14, .28], yticks=[-.5, -.25, 0])
    ax.set_title(r"$\Delta\mu_F=\mu_F(\beta_{\max}=0.8)-\mu_F(\beta_{\max}=0)$",
                 pad=7)


def variance_curves(ax, data, response):
    ax.axhline(1., color=".35", ls=":", lw=1.1)
    for alpha in (.25, .5):
        for beta in (0., .8):
            rows = curve(data, alpha, beta, response)
            ax.plot(values(rows, "q"), values(rows, "ratio"), color=C_BLUE,
                    ls="--" if beta == 0 else "-", lw=2.4,
                    marker=MARKERS[alpha], mfc=C_BLUE,
                    mec=C_BLUE, ms=5.2, markevery=[10, 28, 44, 56],
                    zorder=3 if beta == 0 else 4, clip_on=False,
                    gid=f"{'d' if response == 'K3' else 'e'}-curve-{alpha}-{beta}")
    ax.set(xlim=(0, .28), xlabel=r"Manufacturing SD $\sigma_{c,B}$",
           xticks=[0, .05, .14, .28])
    if response == "K3":
        ax.set(ylim=(.81, 1.19), ylabel=r"$\mathrm{Var}(F_{A+B})/\mathrm{Var}(F_A)$",
               yticks=[.85, 1., 1.15])
        ax.set_title("Model output F", pad=7)
    else:
        ax.set(ylim=(.88, 1.45), ylabel=r"$\mathrm{Var}(G_{A+B})/\mathrm{Var}(G_A)$",
               yticks=[.9, 1., 1.2, 1.4])
        ax.set_title("Before final saturation: G", pad=7)
