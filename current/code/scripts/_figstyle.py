"""Shared Nature-style figure system for this project.

Single source of truth for the figure look that was previously copy-pasted into
every plotting script (NATURE_RC, the Okabe-Ito palette, panel_label, finalize).

Usage (scripts live in code/scripts/<topic>/run_*.py; this module sits one level up):

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # -> code/scripts
    from _figstyle import apply_style, C_BLUE, C_VERM, panel_label, finalize

    apply_style()
    ...
    finalize(fig, "Caption sentence.", params="pKaA=3.5, N=200000, seed=...")
    fig.savefig(OUTDIR / "name.png")

Design rules and rationale are documented in:
    code/scripts/FIGURE_STYLE.md
    obsidian/04_Methods/Figure 디자인 시스템 — Nature 스타일 규칙.md
"""

import matplotlib.pyplot as plt

# ----- Nature-style rcParams ----------------------------------------------
NATURE_RC = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 8,
    "axes.labelsize": 8,
    "axes.titlesize": 8,
    "axes.titleweight": "regular",
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 6.5,
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "xtick.major.size": 3,
    "ytick.major.size": 3,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": False,
    "legend.frameon": False,
    "figure.dpi": 150,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "axes.unicode_minus": True,
    "pdf.fonttype": 42,   # embed TrueType (editable text in Illustrator)
    "ps.fonttype": 42,
}

# ----- Shared palette ------------------------------------------------------
# Default comparison colours are sampled from Furutachi 2024 Fig. 2.
C_BLACK = "#000000"
C_ORANGE = "#E69F00"
C_SKY = "#56B4E9"
C_GREEN = "#009E73"
C_YELLOW = "#F0E442"
C_BLUE = "#25498A"
C_VERM = "#CA402A"
C_PURPLE = "#CC79A7"
C_GREY = "#888888"   # neutral grey for reference lines / de-emphasis

# Original Okabe-Ito values remain available for reproducing older figures.
C_OKABE_BLUE = "#0072B2"
C_OKABE_VERM = "#D55E00"

# Colours used in the figure-design reference report's examples.
C_WHITE = "#FFFFFF"
C_REPORT_GREY = "#767676"
C_REPORT_TEXT = "#222222"
C_REPORT_IDENTITY = "#606060"
C_REPORT_GRID = "#999999"
C_REPORT_RED = "#E60000"
C_REPORT_GREEN = "#00AA00"
REPORT_BLUE_VERM_PAIR = (C_OKABE_BLUE, C_OKABE_VERM)
REPORT_RED_GREEN_PAIR = (C_REPORT_RED, C_REPORT_GREEN)

# Sampled from the legend in the report's embedded Furutachi 2024 Fig. 2 PNG.
C_FURUTACHI_EXPECTED = C_BLUE
C_FURUTACHI_UNEXPECTED = C_VERM
FURUTACHI_FIG2_PAIR = (C_FURUTACHI_EXPECTED, C_FURUTACHI_UNEXPECTED)

# Gardères 2024 Fig. 6 colours sampled from the report's embedded PNG.
GARDERES_FIG6_COLORS = {
    "w1_preferred": "#FF7F7F", "w2_preferred": "#7F7FFF",
    "w1_curve": "#FF0000", "w2_curve": "#0000FF",
    "choice1_node": "#FF7D00", "choice2_node": "#0AE6FF",
    "choice1_input": "#FFD9B2", "choice2_input": "#B2FFFF",
    "target_difference": "#FF33FF", "choice_difference": "#9F9F9F",
    "choice1_curve": "#FF7D00", "choice2_curve": "#00FFFF",
    "choice1_trial": "#C3685F", "choice2_trial": "#749EE0",
    "ellipse_choice1": "#000000", "ellipse_choice2": "#7F7F7F",
    "angle_band": "#D9D9D9", "angle_band_edge": "#8C8C8C",
}
GARDERES_FIG6_PREFERRED_PAIR = (GARDERES_FIG6_COLORS["w1_preferred"], GARDERES_FIG6_COLORS["w2_preferred"])
GARDERES_FIG6_TARGET_PAIR = (GARDERES_FIG6_COLORS["w1_curve"], GARDERES_FIG6_COLORS["w2_curve"])
GARDERES_FIG6_CHOICE_NODE_PAIR = (GARDERES_FIG6_COLORS["choice1_node"], GARDERES_FIG6_COLORS["choice2_node"])
GARDERES_FIG6_CHOICE_CURVE_PAIR = (GARDERES_FIG6_COLORS["choice1_curve"], GARDERES_FIG6_COLORS["choice2_curve"])
GARDERES_FIG6_TRIAL_PAIR = (GARDERES_FIG6_COLORS["choice1_trial"], GARDERES_FIG6_COLORS["choice2_trial"])

# Other visible flat colours sampled from the Furutachi PNG; the bands are
# rendered colours, including any transparency already composited on white.
FURUTACHI_FIG2_COLORS = {
    "expected": C_FURUTACHI_EXPECTED,
    "unexpected": C_FURUTACHI_UNEXPECTED,
    "expected_band": "#DFE4EE",
    "unexpected_band": "#F7E3DF",
    "selectivity_region": "#EAEAEA",
    "block1_background": "#FDE9E9",
    "late_block2_background": "#E6F2F8",
    "highly_selective_marker": "#666666",
    "paired_line": "#808080",
    "stimulus_guide": "#808184",
    "black": C_BLACK,
    "white": C_WHITE,
}
# All 144 pixels down the colour bar, in low-to-high order (-5 to +5).
FURUTACHI_FIG2_HEATMAP = (
    "#3953A4", "#3953A4", "#3A53A5", "#3B54A5", "#3B54A5", "#3C54A4", "#3D54A5", "#3F54A5",
    "#4154A5", "#4154A5", "#4255A5", "#4356A6", "#4357A6", "#4557A7", "#4757A7", "#4958A7",
    "#4A59A8", "#4B5AA8", "#4D5AA8", "#505CA9", "#515DA9", "#525DAA", "#555FAB", "#5760AB",
    "#5761AC", "#5B63AD", "#5C63AD", "#5E65AE", "#6067AF", "#6269B0", "#6469B0", "#686DB3",
    "#6B70B4", "#6D72B5", "#7074B7", "#7679BA", "#797CBB", "#7C7EBD", "#8284C0", "#8688C2",
    "#898AC3", "#8F90C7", "#9292C8", "#9695C9", "#9C9BCC", "#A19ECE", "#A4A1D0", "#AAA8D3",
    "#ADAAD4", "#AFADD6", "#B5B2D9", "#B8B5DA", "#BBB8DC", "#C1BDDF", "#C3C0E0", "#C6C2E2",
    "#CCC9E5", "#CECBE6", "#D1CEE7", "#D4D1E9", "#D9D7EC", "#DCD9ED", "#DEDCEE", "#E3E1F1",
    "#E6E4F2", "#E8E7F4", "#EDECF6", "#F1F0F8", "#F2F2F9", "#F7F7FB", "#FAFAFD", "#FEFEFF",
    "#FFFEFE", "#FFFAFA", "#FFF7F7", "#FEF2F2", "#FEEFEF", "#FEECEC", "#FDE6E6", "#FDE3E3",
    "#FDE1E0", "#FCDCDC", "#FCD9D9", "#FCD6D7", "#FBD3D4", "#FBCECF", "#FBCCCC", "#FAC9C9",
    "#FAC3C4", "#FAC0C1", "#F9BEBF", "#F9B7B9", "#F8B4B6", "#F8B1B3", "#F8ACAE", "#F7A9AB",
    "#F7A7A9", "#F7A2A4", "#F69FA1", "#F69C9E", "#F69798", "#F59496", "#F59294", "#F58D8E",
    "#F48A8C", "#F48789", "#F48284", "#F37E80", "#F37B7D", "#F3797B", "#F37475", "#F37273",
    "#F26F71", "#F26A6B", "#F26869", "#F16566", "#F15F61", "#F15D5F", "#F15C5D", "#F15758",
    "#F05455", "#F05253", "#F04D4E", "#F04A4C", "#F0484A", "#EF4444", "#EF4142", "#EF3F40",
    "#EF3C3A", "#EF3A38", "#EF3836", "#EE3432", "#EE3331", "#EE312F", "#EE2E2D", "#EE2C29",
    "#EE2927", "#EE2726", "#EE2424", "#EE2424", "#EE2324", "#ED2224", "#ED2024", "#ED2024",
)

# Figure-design report: physical dimensions in mm; type, stroke and marker in pt.
REPORT_FIGURE_WIDTHS_MM = (89, 183)
# Historical ratios from two examples; not a per-panel rule or acceptance gate.
PANEL_WIDTH_RATIO_START = {
    "axis_label": (0.0385, 0.0599),
    "tick_legend": (0.0358, 0.0539),
    "panel_tag": (0.0440, 0.0718),
    "axis_stroke": (0.0033, 0.0072),
}
# Figure-wide starting example: 261028_three_herbal_models, Figure 1.
PROJECT_REFERENCE_BOLD_PROFILE = {
    "figure_width_mm": 165, "figure_height_mm": 175,
    "axis_label_pt": 10, "tick_legend_pt": 9, "panel_tag_pt": 12,
    "axis_stroke_pt": 1.2, "data_stroke_pt": 2.4,
    "reference_stroke_pt": (1.1, 1.2),
}
REPORT_PROOF_SIZES_MM = {
    "chart_choice": (183, 136),
    "color_proof": (183, 115),
    "final_size": (89, 116),
    "stroke_specimen": (183, 77),
}
REPORT_SIZE_RANGES = {
    "generic": {
        "body_pt": 8, "tick_legend_pt": (7, 8), "panel_tag_pt": 9,
        "axis_stroke_pt": 0.7, "individual_stroke_pt": (0.5, 0.7),
        "summary_stroke_pt": (1.1, 1.4), "reference_stroke_pt": (0.6, 0.8),
        "marker_diameter_pt": (3.0, 4.0), "dense_marker_diameter_pt": (1.2, 2.2),
        "panel_gap_mm": (3, 5), "label_axis_gap_mm": (1.5, 2.5),
    },
    "nature": {
        "body_pt": 7, "tick_legend_pt": (6.5, 7), "panel_tag_pt": 8,
        "axis_stroke_pt": 0.6, "individual_stroke_pt": (0.45, 0.6),
        "summary_stroke_pt": (0.9, 1.0), "reference_stroke_pt": (0.5, 0.6),
        "marker_diameter_pt": (3.0, 3.8), "dense_marker_diameter_pt": (1.2, 2.2),
        "panel_gap_mm": (3, 5), "label_axis_gap_mm": (1.5, 2.5),
    },
}
REPORT_SIZE_PROFILE_EXAMPLES = {
    "generic": {
        "tick_legend_pt": 7.5, "individual_stroke_pt": 0.6,
        "summary_stroke_pt": 1.2, "reference_stroke_pt": 0.7,
        "marker_diameter_pt": 3.6, "panel_gap_mm": 4,
    },
    "nature": {
        "tick_legend_pt": 6.5, "individual_stroke_pt": 0.55,
        "summary_stroke_pt": 1.0, "reference_stroke_pt": 0.55,
        "marker_diameter_pt": 3.6, "panel_gap_mm": 4,
    },
}
REPORT_STROKE_PROOF_PT = (0.25, 0.45, 0.6, 0.8, 1.0, 1.3)
REPORT_MARKER_PROOF_PT = (2.0, 3.0, 3.6, 4.5)
REPORT_ERRORBAR_CAP_PT = (2.0, 3.0)
REPORT_NATURE_GUIDE_SNAPSHOT = {
    "max_height_mm": 170, "body_text_pt": (5, 7), "panel_tag_pt": 8,
    "stroke_pt": (0.25, 1.0),
}
REPORT_NATURE_COMMUNICATIONS_GUIDE_SNAPSHOT = {"min_stroke_pt": 1.0}

# ordered cycle for multi-series plots (skip yellow on white backgrounds)
OKABE_ITO = [C_OKABE_BLUE, C_OKABE_VERM, C_GREEN, C_ORANGE, C_SKY, C_PURPLE, C_BLACK]


def apply_style():
    """Apply NATURE_RC to the global matplotlib rcParams. Call once at import time."""
    plt.rcParams.update(NATURE_RC)


def panel_label(ax, letter, dx=-0.16, dy=1.02):
    """Bold lower-case panel label (a, b, ...) just outside the top-left of an axes."""
    ax.text(dx, dy, letter, transform=ax.transAxes, fontsize=10,
            fontweight="bold", va="bottom", ha="right")


def finalize(fig, caption, params="", max_frac=0.30, height_in=0.80):
    """Reserve a footer strip and write a small grey caption (+ optional params line).

    caption    one-sentence description of what the figure shows.
    params     parameter / provenance string (values, N, seed). Printed on its own line.
    max_frac   cap on the fraction of figure height given to the footer.
    height_in  target footer height in inches; the footer fraction is
               min(max_frac, height_in / figure_height).
    """
    h = fig.get_size_inches()[1]
    frac = min(max_frac, height_in / h)
    fig.tight_layout(rect=[0, frac, 1, 1])
    text = caption if not params else caption + "\n" + params
    fig.text(0.012, 0.012, text, ha="left", va="bottom",
             fontsize=5.5, color="0.4", wrap=True)
