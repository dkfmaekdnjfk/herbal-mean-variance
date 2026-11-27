#!/usr/bin/env python3
"""Draw the H–C–T–F model and the six schematic signal/noise cases."""

from math import sqrt
from pathlib import Path
import sys

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _figstyle import C_BLUE, C_REPORT_GREY, C_REPORT_TEXT, C_VERM, apply_style, finalize

OUTPUT = HERE.parents[2] / "results/final/261110_figure1_framework"
WIDTH_MM, HEIGHT_MM = 180, 175
MEANS = (((1.25, 1.25), (3.25, 3.25)), ((1.25, 3.25), (3.25, 1.25)))
CORRELATIONS = (-0.65, 0, 0.65)
SETTINGS = ((C_BLUE, "--", "o"), (C_VERM, "-", "s"))


def arrow(ax, start, end, *, color=C_REPORT_TEXT, linestyle="-"):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=7,
        color=color, linewidth=1.1, linestyle=linestyle,
        shrinkA=0, shrinkB=0,
    ))


def draw_pathways(fig):
    ax = fig.add_axes([0.04, 0.647, 0.92, 0.32], xlim=(0, 180), ylim=(0, 55))
    ax.set_axis_off()
    ax.text(0, 53, "a", fontsize=12, fontweight="bold", va="center")
    ax.text(6, 53, "From herb doses to pharmacological response", fontsize=10, va="center")
    columns = (
        (19, "Fixed herb doses (H)", ((22, "Herb A"), (10, "Herb B"))),
        (66, "Compound amounts (C)", ((25, "Compound 1"), (16, "Compound 2"), (7, "Compound 3"))),
        (113, "Target activity (T)", ((22, "Target 1"), (10, "Target 2"))),
        (160, "Function (F)", ((16, "Final response"),)),
    )
    half_node_width = 16
    for x, label, nodes in columns:
        ax.text(x, 44, label, ha="center", va="center", fontsize=10, fontweight="bold")
        ax.add_patch(Rectangle((x - 19, 2), 38, 29, color=C_REPORT_GREY, alpha=0.08, lw=0))
        for y, name in nodes:
            ax.add_patch(Rectangle((x - half_node_width, y - 2.8), 2 * half_node_width, 5.6,
                                   facecolor="white", edgecolor=C_REPORT_TEXT, lw=0.8))
            ax.text(x, y, name, ha="center", va="center", fontsize=9)

    factors = ("Raw materials and extraction", "Absorption and metabolism", "Physiological state")
    for (x, _, _), factor in zip(columns[1:], factors):
        ax.text(x, 38, factor, ha="center", va="center", fontsize=9)
        arrow(ax, (x, 35), (x, 30.8), color=C_REPORT_GREY, linestyle="--")

    connections = (
        ((22, 25), (22, 16), (10, 16), (10, 7)),
        ((25, 22), (16, 22), (16, 10), (7, 10)),
        ((22, 16), (10, 16)),
    )
    for ((left, _, _), (right, _, _)), links in zip(zip(columns, columns[1:]), connections):
        for from_y, to_y in links:
            arrow(ax, (left + half_node_width, from_y), (right - half_node_width, to_y))
    for y, name in ((27.2, "Pathway 1"), (4.8, "Pathway 2")):
        ax.text(137.4, y, name, ha="center", va="center", fontsize=8.5)
    ax.text(160, 6.5, "Mean and variance\nacross conditions",
            ha="center", va="center", fontsize=8.5, linespacing=1.05)


def draw_joint_case(ax, means, rho):
    ax.set(xlim=(0, 4.5), ylim=(0, 4.5), xticks=[], yticks=[], aspect="equal")
    ax.spines[["top", "right"]].set_visible(False)
    width = 1.85 * sqrt(1 + abs(rho))
    height = 1.85 * sqrt(1 - abs(rho))
    angle = 45 if rho > 0 else -45 if rho < 0 else 0
    for mean, (color, linestyle, _) in zip(means, SETTINGS):
        ax.add_patch(Ellipse(mean, width, height, angle=angle, color=color, alpha=0.13, lw=0))
        ax.add_patch(Ellipse(mean, width, height, angle=angle, facecolor="none",
                             edgecolor=color, lw=1.2, linestyle=linestyle))
    ax.add_patch(FancyArrowPatch(
        *means, arrowstyle="-|>", mutation_scale=8, color=C_REPORT_TEXT,
        linewidth=1.2, shrinkA=0, shrinkB=3, zorder=3,
    ))
    for (x, y), (color, _, marker) in zip(means, SETTINGS):
        ax.plot(x, y, marker=marker, ms=4.6, color=color, mec="white", mew=0.8, zorder=4)


def draw_signal_noise(fig):
    fig.text(0.04, 0.608, "b", fontsize=12, fontweight="bold", va="center")
    fig.text(0.071, 0.608, "Signal and noise relationships", fontsize=10, va="center")
    handles = [Line2D([], [], color=color, linestyle=linestyle, marker=marker, lw=1.2, ms=4.6,
                      label=f"Example condition {index}")
               for index, (color, linestyle, marker) in enumerate(SETTINGS, 1)]
    handles.append(Line2D([], [], color=C_REPORT_TEXT, lw=1.2, label="Signal: mean shift"))
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.57, 0.589),
               ncol=3, fontsize=8.5, handlelength=2.1)
    fig.text(0.57, 0.532, "Within-condition noise covariance",
             fontsize=10, ha="center", va="center", fontweight="bold")
    centers = (0.296, 0.570, 0.844)
    plot_width = 0.196
    plot_height = plot_width * WIDTH_MM / HEIGHT_MM
    for col_x, heading in zip(centers, ("Negative", "Zero", "Positive")):
        fig.text(col_x, 0.501, heading, fontsize=9, ha="center", va="center")
    fig.text(0.078, 0.501, "Mean shifts", fontsize=9, ha="center", va="center")
    rows = ((0.268, "Same\ndirection"), (0.051, "Opposite\ndirections"))
    for (row_bottom, direction), means in zip(rows, MEANS):
        fig.text(0.077, row_bottom + plot_height / 2, direction,
                 fontsize=8.5, ha="center", va="center")
        fig.text(0.156, row_bottom + plot_height / 2, "Pathway 2 effect",
                 fontsize=9, rotation=90, va="center", ha="center")
        for col_x, rho in zip(centers, CORRELATIONS):
            ax = fig.add_axes([col_x - plot_width / 2, row_bottom, plot_width, plot_height])
            draw_joint_case(ax, means, rho)
    fig.text(0.57, 0.037, "Pathway 1 effect", fontsize=9, ha="center", va="center")


def main():
    with mpl.rc_context():
        apply_style()
        mpl.rcParams.update({"savefig.bbox": None, "svg.fonttype": "none"})
        fig = plt.figure(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4))
        finalize(fig, "Schematic. In a, dashed arrows show where variation enters. "
                      "In b, markers are condition means and ellipses show covariance.")
        fig.texts[-1].set(position=(0.04, 0.011), fontsize=8, wrap=False)
        draw_pathways(fig)
        draw_signal_noise(fig)
        OUTPUT.mkdir(parents=True, exist_ok=True)
        for suffix in ("pdf", "svg", "png"):
            fig.savefig(OUTPUT / f"figure1.{suffix}")
        plt.close(fig)


if __name__ == "__main__":
    main()
