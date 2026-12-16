# SPDX-FileCopyrightText: 2026 Churui Huang
# SPDX-License-Identifier: MIT

"""
nature_style.py -- 1:1 composite-figure style module for Nature-family journals.

Usage
-----
    from nature_style import (new_figure, clean_axes, label_panels,
                              shared_legend, reference_line, save_all,
                              ACADEMIC, SEMANTIC_EXAMPLE,
                              DIVERGING, diverging_cmap, palette_report)

    fig, spec = new_figure("double", height_mm=68)     # exact 180 x 68 mm, 1:1
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 0.14], width_ratios=[1.5, 1])
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_leg = fig.add_subplot(gs[1, :])
    ...
    clean_axes(ax_a); clean_axes(ax_b)
    shared_legend(fig, ax=ax_leg, ncol=3)
    label_panels(fig, [ax_a, ax_b])                    # aligned physical a, b
    save_all("fig1", fig, spec=spec)                   # pdf/ svg/ png/ + audit

Design rules encoded here
-------------------------
* Figures are built 1:1 at their exact final printed width (88 mm single column
  or 180 mm double column). There is no `draw_scale` conversion and no separate
  panel/legend assembly step for standard quantitative figures.
* One unified typography hierarchy governs the entire composite figure: every
  subplot shares the same tick, axis-label and legend size so panels never look
  pasted together. The default 'journal' preset sits strictly inside Nature's
  5-7 pt artwork window (body 7.0 pt, axis/tick/legend 6.5 pt, bold panel
  letters 8.5 pt); 'readable' offers 8.5 / 8.0 / 9.5 pt for talks or sparse
  single-column figures.
* Panel letters use physical mm offsets (and row/column alignment across the
  whole figure) rather than `transAxes` fractions, which drift whenever sibling
  panels have different widths or heights.
* `save_all()` preserves the exact 1:1 canvas (`bbox_inches=None` by default)
  and runs `audit_figure()` against the exported PDF to catch silent width
  drift, cross-panel font inconsistency, out-of-range type, and >50 MB files.
* `pdf.fonttype = 42` and `svg.fonttype = 'none'` keep all text editable, and
  mathtext is forced to Arial so `$^{-1}$` matches the surrounding label.

Nothing here depends on a specific project or discipline.
"""

from __future__ import annotations

import re
import warnings
from pathlib import Path

import matplotlib as mpl
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.transforms import ScaledTranslation

__all__ = [
    "MM", "SINGLE_COL", "DOUBLE_COL", "SINGLE_COL_OTHER", "DOUBLE_COL_OTHER",
    "TRIPLE_COL_OTHER", "COLUMN_MM", "MAX_H",
    "JOURNAL_WINDOW", "FONT_MIN", "FONT_MAX", "LETTER_MAX",
    "STYLE_PRESETS", "FS_BODY", "FS_TICK", "FS_PANEL",
    "ACADEMIC", "SEMANTIC_EXAMPLE", "COLOR_SIM", "COLOR_REAL", "COLOR_BASELINE",
    "GREY", "CMAP",
    "DIVERGING", "MONTHS", "DIVERGING_WARM", "DIVERGING_GAP",
    "SEQ_BLUE", "SEQ_GREEN", "SEQ_RED", "SEQ_TEAL",
    "CLASSES6", "SCENARIO",
    "NPG", "AAAS", "NEJM", "JAMA", "QUALITATIVE_LARGE",
    "CONTRAST", "BAND", "TWO_FACTOR", "REGION_FILL", "REGION_MARK", "ZONE",
    "diverging_cmap", "lightness", "palette_report",
    "FigureSpec", "figure_spec", "apply_style", "new_figure",
    "pdf_size_mm", "audit_figure",
    "clean_axes", "panel_letter", "label_panels", "shared_legend",
    "share_outer_labels", "reference_line", "percent_axis", "sci_axis",
    "lighten", "darken", "shade_ramp",
    "save_all", "set_outdir",
]

# --------------------------------------------------------------------------
# Physical sizes (Nature branded research journals, original research content)
# --------------------------------------------------------------------------

MM = 1 / 25.4

SINGLE_COL = 88 * MM        # 3.4646 in
DOUBLE_COL = 180 * MM       # 7.0866 in

# Non-research content types
SINGLE_COL_OTHER = 58 * MM
DOUBLE_COL_OTHER = 121 * MM
TRIPLE_COL_OTHER = 185 * MM

COLUMN_MM = {
    "single": 88.0,
    "double": 180.0,
    "single_other": 58.0,
    "double_other": 121.0,
    "triple_other": 185.0,
}

# Maximum figure height in inches, keyed by caption length. MAX_H[words][col]
MAX_H = {
    300: {"single": 130 * MM, "double": 185 * MM},
    150: {"single": 180 * MM, "double": 210 * MM},
    50:  {"single": 220 * MM, "double": 225 * MM},
}

# --------------------------------------------------------------------------
# Type sizes (1:1 printed points, uniform across the entire composite figure)
#
# In a multi-panel journal figure, every subplot shares ONE typography scale:
# tick labels, axis labels and legend text are all the same size across panels,
# in-plot annotations sit 0.5 pt higher when needed, and bold lowercase panel
# letters sit above body type.
#
# The official Nature artwork guide asks for 5-7 pt at final printed size (with
# ~8 pt bold for panel letters). At 1:1 on an 88 mm or 180 mm canvas, the
# 'journal' preset lands squarely inside that window without crowding dense
# multi-panel grids. Switch to preset='readable' for talks, preprints, or
# spacious single-column figures.
# --------------------------------------------------------------------------

JOURNAL_WINDOW = (5.0, 7.0)   # official Nature artwork guide window (non-letter)
FONT_MIN = 5.0                # hard floor -- below this is a real reject
FONT_MAX = 10.0               # hard ceiling for non-letter text
LETTER_MAX = 10.5             # hard ceiling for bold panel letters

STYLE_PRESETS = {
    "journal":  {"body": 7.0, "tick": 6.5, "letter": 8.5},
    "readable": {"body": 8.5, "tick": 8.0, "letter": 9.5},
}

FS_BODY = STYLE_PRESETS["journal"]["body"]      # in-plot annotations, stat boxes
FS_TICK = STYLE_PRESETS["journal"]["tick"]      # axis labels, tick labels, legends
FS_PANEL = STYLE_PRESETS["journal"]["letter"]   # bold panel letters (a, b, c)

# --------------------------------------------------------------------------
# Colour
# --------------------------------------------------------------------------

# General-purpose qualitative palette. Cycle in order; stop at six.
ACADEMIC = ["#E64B35", "#4DBBD5", "#00A087", "#3C5488", "#F39B7F", "#8491B4"]

# Two-series contrast
COLOR_SIM = "#d2352c"        # simulated / predicted
COLOR_REAL = "#4a7db3"       # measured / observed
COLOR_BASELINE = "#333333"   # baseline, drawn dashed

# Neutral tones, for whatever a figure wants to keep visually quiet. Optional --
# nothing in this module requires you to use them.
GREY = {
    "land": "#E8E8E8",
    "fill": "#F2F2F2",
    "line": "#888888",
    "faint": "#AAAAAA",
    "text": "#404040",
    "dark": "#333333",
}

# A semantic dictionary maps one PHYSICAL QUANTITY to one colour, fixed for the
# whole paper. Readers learn the code from the first figure and stop reading
# legends.
#
# The six hexes below are a worked example of the PATTERN -- one dict, defined
# once, imported everywhere -- not a recommended palette. Replace both the keys
# and the colours.
SEMANTIC_EXAMPLE = {
    "Component A": "#4C72B0",
    "Component B": "#DDAA33",
    "Component C": "#808080",
    "Component D": "#8172B3",
    "Component E": "#d47d49",
    "Component F": "#C44E52",
}

# Colormap selection guide, as data
CMAP = {
    "diverging_zero":   "RdBu_r",     # use with TwoSlopeNorm(vcenter=0)
    "diverging_alt":    "seismic",
    "probability":      "RdYlBu_r",
    "density":          "Blues",      # use with LogNorm for long tails
    "intensity":        "inferno",
    "cost_benefit":     "RdYlGn",
    "spatiotemporal":   "Spectral_r",
    "sequential":       "viridis",
    "sequential_cvd":   "cividis",    # colour-blind optimised
}

# --------------------------------------------------------------------------
# Palette gallery -- worked schemes, with the reasoning in references/palettes.md
#
# These are reusable STARTING POINTS, not a house requirement. Pick one
# diverging ramp, one sequential ramp and one qualitative set for the whole
# paper and use those three everywhere, supplement included.
# --------------------------------------------------------------------------

DIVERGING = [
    "#012A61", "#015696", "#0B75B3", "#4596CD", "#89CAEA", "#BBE6FA",
    "#E2F4FE", "#F1EEED", "#FCCDC9", "#EE9D9F", "#DE6A69", "#C84747",
    "#982B2D",
]

MONTHS = DIVERGING[:12]

DIVERGING_WARM = ["#012f48", "#669aba", "#fbf0d9", "#be1420", "#7a0101"]

DIVERGING_GAP = ["#d73221", "#e35235", "#e48070", "#fcb777", "#fde699",
                 "#fef4ae", "#d2edf2", "#6491c1"]

SEQ_BLUE = ["#c6dbef", "#6baed6", "#2171b5", "#084594"]
SEQ_GREEN = ["#c7e9c0", "#74c476", "#238b45", "#005a32"]
SEQ_RED = ["#fff5f0", "#fcbba1", "#fc9272", "#ef3b2c", "#99000d"]
SEQ_TEAL = ["#ffffff", "#cfe3e3", "#9fc8c8", "#5fa3a3", "#2f7a7a"]

CLASSES6 = ["#012A61", "#0B75B3", "#89CAEA", "#F0D2D2", "#DC5654", "#982B2D"]

SCENARIO = {"2030": "#9ecae1", "2040": "#4292c6", "2050": "#08519c"}

NPG = ["#E64B35", "#4DBBD5", "#00A087", "#3C5488", "#F39B7F",
       "#8491B4", "#91D1C2", "#DC0000", "#7E6148", "#B09C85"]
AAAS = ["#3B4992", "#EE0000", "#008B45", "#631879", "#008280",
        "#BB0021", "#5F559B", "#A20056", "#808180", "#1B1919"]
NEJM = ["#BC3C29", "#0072B5", "#E18727", "#20854E", "#7876B1",
        "#6F99AD", "#FFDC91", "#EE4C97"]
JAMA = ["#374E55", "#DF8F44", "#00A1D5", "#B24745", "#79AF97",
        "#6A6599", "#80796B"]

QUALITATIVE_LARGE = NPG + AAAS + NEJM + JAMA

CONTRAST = {
    "positive": "#0B75B3", "negative": "#982B2D",
    "above": "#0B75B3", "below": "#DE6A69",
    "feasible": "#4C72B0", "infeasible": "#C44E52",
    "significant": "#982B2D", "not_significant": "#0B75B3",
}

BAND = ["#009988", "#DD8452", "#C44E52"]

TWO_FACTOR = ["#FDAE61", "#BD0026", "#ABD9E9", "#2C7BB6"]

REGION_FILL = {"Q1": "#d5e8f1", "Q2": "#a9d9bb", "Q3": "#f6dfd6", "Q4": "#cfcce3"}
REGION_MARK = {"Q1": "#4a9cc7", "Q2": "#5ab87a", "Q3": "#c07060", "Q4": "#8a85b0"}

ZONE = {"low": "#ABD3A0", "mid": "#FBEA2E", "high": "#EC3E31"}


def diverging_cmap(colors=None, neutral=None, name="diverging", n=256):
    """Diverging colormap with its neutral stop pinned to 0.5.

    A list of hexes handed to LinearSegmentedColormap.from_list is spaced
    evenly, which puts the pale middle at index/(len-1) -- not at 0.5 unless the
    list happens to be odd and symmetric. That silently decouples the visual
    centre from zero. This pins it.
    """
    colors = list(colors if colors is not None else DIVERGING)
    if neutral is None:
        def chroma(c):
            r, g, b = mcolors.to_rgb(c)[:3]
            return max(r, g, b) - min(r, g, b)
        neutral = min(range(len(colors)), key=lambda i: chroma(colors[i]))
    last = len(colors) - 1
    if not 0 < neutral < last:
        raise ValueError("neutral must be an interior stop")
    pos = ([i / neutral * 0.5 for i in range(neutral + 1)]
           + [0.5 + (i - neutral) / (last - neutral) * 0.5
              for i in range(neutral + 1, len(colors))])
    return mcolors.LinearSegmentedColormap.from_list(
        name, list(zip(pos, colors)), N=n)


def lightness(color):
    """Approximate CIE L* (0 black, 100 white) of any matplotlib colour."""
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in mcolors.to_rgb(color)[:3])
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return 116 * (y ** (1 / 3) if y > 0.008856 else 7.787 * y + 16 / 116) - 16


def palette_report(colors, labels=None, min_gap=10.0, ordered=False, name=""):
    """Print the L* of a palette and find pairs that collide in greyscale."""
    items = list(colors.items()) if isinstance(colors, dict) else list(
        zip(labels or [str(i) for i in range(len(colors))], colors))
    header = f"palette_report: {name}" if name else "palette_report"
    print(f"{header}  ({'ordered ramp' if ordered else 'qualitative set'})")
    print(f"  {'entry':<24} {'hex':<10} L*")
    for label, c in items:
        print(f"  {label:<24} {str(c):<10} {lightness(c):5.1f}")

    pairs = (list(zip(items, items[1:])) if ordered else
             [(items[i], items[j]) for i in range(len(items))
              for j in range(i + 1, len(items))])
    close = [(a, b, abs(lightness(ca) - lightness(cb)))
             for (a, ca), (b, cb) in pairs
             if abs(lightness(ca) - lightness(cb)) < min_gap]

    scope = "consecutive step" if ordered else "pair"
    if not close:
        print(f"  OK    every {scope} separated by >= {min_gap} L*; "
              f"survives greyscale unaided")
    elif ordered:
        worst = min(close, key=lambda t: t[2])
        print(f"  FAIL  {len(close)} consecutive step(s) under {min_gap} L*, "
              f"closest {worst[0]} / {worst[1]} at {worst[2]:.1f}. An ordered "
              f"ramp whose neighbouring steps collide is claiming a rank the "
              f"reader cannot see -- re-space the stops.")
    else:
        print(f"  NOTE  {len(close)} pair(s) under {min_gap} L*. Normal for a "
              f"qualitative set: dual-encode with linestyle / marker / hatch "
              f"so colour is never the only channel.")
    return close


# --------------------------------------------------------------------------
# 1:1 Figure canvas & global style
# --------------------------------------------------------------------------


def _max_height_mm(width_mm: float, caption_words: int = 300) -> float:
    """Nature height ceiling (mm) for this column width and caption length."""
    col = "single" if width_mm <= 105 else "double"
    bucket = 300 if caption_words >= 200 else (150 if caption_words >= 80 else 50)
    return MAX_H[bucket][col] / MM


class FigureSpec:
    """Physical 1:1 canvas and typography contract for a complete figure.

    Attributes
    ----------
    width_mm, height_mm : exact final figure dimensions in mm.
    figsize : (width_in, height_in) handed straight to plt.figure().
    preset : 'journal' (7/6.5/8.5 pt) or 'readable' (8.5/8/9.5 pt).
    body, tick, letter : final printed point sizes, uniform across all panels.
    caption_words : expected caption length, used to check height ceilings.
    """

    __slots__ = ("width_mm", "height_mm", "figsize", "preset",
                 "body", "tick", "letter", "caption_words")

    def __init__(self, width_mm: float, height_mm: float, preset: str,
                 body: float, tick: float, letter: float,
                 caption_words: int = 300):
        self.width_mm = float(width_mm)
        self.height_mm = float(height_mm)
        self.figsize = (self.width_mm * MM, self.height_mm * MM)
        self.preset = preset
        self.body = float(body)
        self.tick = float(tick)
        self.letter = float(letter)
        self.caption_words = int(caption_words)

    @property
    def max_height_mm(self) -> float:
        return _max_height_mm(self.width_mm, self.caption_words)

    def __repr__(self):
        return (f"FigureSpec({self.width_mm:.0f}x{self.height_mm:.0f} mm, "
                f"preset={self.preset!r}, "
                f"body/tick/letter={self.body:g}/{self.tick:g}/{self.letter:g} pt)")


def figure_spec(width="double", height_mm: float = None, aspect: float = 0.65,
                preset: str = "journal", body: float = None, tick: float = None,
                letter: float = None, caption_words: int = 300) -> FigureSpec:
    """Create the 1:1 canvas contract for a complete publication figure.

    Parameters
    ----------
    width : 'single' (88 mm), 'double' (180 mm), another key in COLUMN_MM, or
        an explicit width in mm.
    height_mm : final height in mm. Defaults to width_mm * aspect.
    aspect : height / width ratio, used only when height_mm is None.
    preset : 'journal' (default: 7.0/6.5/8.5 pt, inside Nature's 5-7 pt guide)
        or 'readable' (8.5/8.0/9.5 pt, for talks or spacious single-column plots).
    body, tick, letter : optional point-size overrides (final printed pt).
    caption_words : expected caption length, checked against Nature's height cap.
    """
    if isinstance(width, str):
        if width not in COLUMN_MM:
            raise ValueError(f"unknown width {width!r}; use {sorted(COLUMN_MM)} "
                             "or a number in mm")
        width_mm = COLUMN_MM[width]
    else:
        width_mm = float(width)

    if height_mm is None:
        height_mm = width_mm * aspect
    height_mm = float(height_mm)

    if preset not in STYLE_PRESETS:
        raise ValueError(f"unknown preset {preset!r}; use {sorted(STYLE_PRESETS)}")
    p = STYLE_PRESETS[preset]
    b = p["body"] if body is None else float(body)
    t = p["tick"] if tick is None else float(tick)
    lt = p["letter"] if letter is None else float(letter)

    spec = FigureSpec(width_mm, height_mm, preset, b, t, lt, caption_words)
    if spec.height_mm > spec.max_height_mm:
        warnings.warn(
            f"Figure height {spec.height_mm:.0f} mm exceeds the ~{spec.max_height_mm:.0f} mm "
            f"ceiling for a {spec.width_mm:.0f} mm figure with a ~{caption_words}-word caption.",
            stacklevel=2,
        )
    return spec


def apply_style(spec: FigureSpec = None, preset: str = "journal",
                body: float = None, tick: float = None, letter: float = None,
                label: float = None, tick_direction: str = "out",
                serif: bool = False) -> None:
    """Install the 1:1 journal rcParams. Call once at the top of every script.

    Parameters
    ----------
    spec : a FigureSpec from figure_spec(). Supplies body/tick/letter sizes.
    preset : 'journal' (default) or 'readable', ignored when spec is given.
    body, tick, letter : final printed point sizes. `body` is for in-plot
        annotations; `tick` covers tick labels, axis labels and legend text,
        which are deliberately the same size across the whole figure.
    label : optional override for axes.labelsize (defaults to `tick`).
    tick_direction : 'out' or 'in', held identical across every figure in the paper.
    serif : set True only if the target journal expects serif figure type.
    """
    if spec is not None:
        body = spec.body if body is None else body
        tick = spec.tick if tick is None else tick
        letter = spec.letter if letter is None else letter
    else:
        if preset not in STYLE_PRESETS:
            raise ValueError(f"unknown preset {preset!r}; use {sorted(STYLE_PRESETS)}")
        p = STYLE_PRESETS[preset]
        body = p["body"] if body is None else body
        tick = p["tick"] if tick is None else tick
        letter = p["letter"] if letter is None else letter

    # Axis labels, tick labels and legend text share one size across the whole
    # composite figure. An axis label larger than its ticks reads as a panel
    # heading, and mixed sizes across subplots make the figure look spliced.
    label = tick if label is None else label

    family = "serif" if serif else "sans-serif"
    face = "Times New Roman" if serif else "Arial"

    mpl.rcParams.update({
        # --- typography -------------------------------------------------
        "font.family": family,
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.serif": ["Times New Roman", "DejaVu Serif"],
        "font.size": body,
        "axes.labelsize": label,
        "axes.titlesize": label,
        "xtick.labelsize": tick,
        "ytick.labelsize": tick,
        "legend.fontsize": tick,
        # panel_letter() and label_panels() read this for bold a, b, c
        "figure.titlesize": letter,

        # mathtext must match the body face, or $^{-1}$ renders in DejaVu
        "mathtext.fontset": "custom",
        "mathtext.rm": face,
        "mathtext.it": f"{face}:italic",
        "mathtext.bf": f"{face}:bold",
        "mathtext.default": "regular",
        "axes.unicode_minus": False,

        # --- geometry (1:1 printed weights) -----------------------------
        "axes.linewidth": 0.6,
        "lines.linewidth": 1.0,
        "lines.markersize": 3.0,
        "patch.linewidth": 0.4,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.minor.width": 0.4,
        "ytick.minor.width": 0.4,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "xtick.minor.size": 1.5,
        "ytick.minor.size": 1.5,
        "xtick.direction": tick_direction,
        "ytick.direction": tick_direction,

        # --- grid & legend ----------------------------------------------
        "axes.grid": False,
        "grid.linestyle": "--",
        "grid.linewidth": 0.4,
        "grid.alpha": 0.3,
        "legend.frameon": False,
        "legend.handlelength": 1.6,
        "legend.handletextpad": 0.5,
        "legend.columnspacing": 1.5,

        # --- colour cycle -----------------------------------------------
        "axes.prop_cycle": mpl.cycler(color=ACADEMIC),

        # --- export (exact 1:1 canvas; never silently shrink/expand) ----
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.bbox": "standard",
        "savefig.pad_inches": 0.02,
        "savefig.transparent": False,
        "pdf.fonttype": 42,       # TrueType -> text stays editable (REQUIRED)
        "ps.fonttype": 42,
        "svg.fonttype": "none",   # keep SVG text as text
    })


def _mpl_version_tuple() -> tuple[int, int]:
    parts = mpl.__version__.split(".")[:2]
    return int(parts[0]), int(parts[1])


def new_figure(width="double", height_mm: float = None, aspect: float = 0.65,
               preset: str = "journal", body: float = None, tick: float = None,
               letter: float = None, constrained: bool = True,
               caption_words: int = 300, tick_direction: str = "out",
               serif: bool = False, **kw):
    """Create a styled 1:1 matplotlib Figure ready for composite layout.

    Returns ``(fig, spec)``. Uses `constrained_layout` by default so labels,
    colorbars and GridSpec legend slots stay inside the exact 88 / 180 mm
    canvas without relying on `bbox_inches='tight'`.
    """
    spec = figure_spec(width=width, height_mm=height_mm, aspect=aspect,
                       preset=preset, body=body, tick=tick, letter=letter,
                       caption_words=caption_words)
    apply_style(spec, tick_direction=tick_direction, serif=serif)
    fig_kw = dict(figsize=spec.figsize)
    if constrained and "layout" not in kw and "constrained_layout" not in kw:
        if _mpl_version_tuple() >= (3, 6):
            fig_kw["layout"] = "constrained"
        else:
            fig_kw["constrained_layout"] = True
    fig_kw.update(kw)
    fig = plt.figure(**fig_kw)
    return fig, spec


# --------------------------------------------------------------------------
# Verification & audit
# --------------------------------------------------------------------------


def pdf_size_mm(path) -> tuple[float, float]:
    """Return ``(width_mm, height_mm)`` of page 1 of an exported PDF.

    Uses pypdf when available, falling back to a direct /MediaBox scan so the
    audit works with zero extra runtime dependencies.
    """
    p = Path(path)
    try:
        from pypdf import PdfReader
        box = PdfReader(str(p)).pages[0].mediabox
        return float(box.width) * 25.4 / 72.0, float(box.height) * 25.4 / 72.0
    except Exception:
        raw = p.read_bytes()
        m = re.search(
            rb"/MediaBox\s*\[\s*([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s*\]",
            raw,
        )
        if not m:
            raise ValueError(f"could not read /MediaBox from {p}")
        x0, y0, x1, y1 = (float(v) for v in m.groups())
        return abs(x1 - x0) * 25.4 / 72.0, abs(y1 - y0) * 25.4 / 72.0


def _is_panel_letter(t) -> bool:
    """Single bold lowercase letter (a, b, c...) placed as a panel label."""
    s = t.get_text().strip()
    if len(s) != 1 or not (s.isalpha() and s.islower()):
        return False
    w = t.get_fontweight()
    return w in ("bold", "semibold", "heavy", "black") or (
        isinstance(w, (int, float)) and w >= 600)


def audit_figure(fig, spec: FigureSpec = None, pdf_path=None,
                 width_mm: float = None, max_mb: float = 50.0,
                 width_tol: float = 0.02, verbose: bool = True):
    """Audit a 1:1 composite figure for physical size, type bounds & uniformity.

    Walks every real `Text` artist in `fig` (catching hard-coded `fontsize=`,
    seaborn overrides and colorbar ticks), checks cross-panel font uniformity,
    and -- when `pdf_path` is given -- checks that the exported PDF kept its
    exact 88 / 180 mm width (catching silent `bbox_inches='tight'` drift) and
    stayed under the 50 MB submission limit.

    Returns ``(report_dict, n_violations)``.
    """
    from matplotlib.text import Text

    fig_w_mm = fig.get_size_inches()[0] / MM
    fig_h_mm = fig.get_size_inches()[1] / MM
    target_w_mm = (spec.width_mm if spec is not None
                   else (float(width_mm) if width_mm is not None else fig_w_mm))

    actual_w_mm, actual_h_mm = fig_w_mm, fig_h_mm
    file_mb = None
    width_drift = 0.0
    violations = 0
    notes = []

    if pdf_path is not None and Path(pdf_path).exists():
        actual_w_mm, actual_h_mm = pdf_size_mm(pdf_path)
        file_mb = Path(pdf_path).stat().st_size / (1024 * 1024)
        width_drift = abs(actual_w_mm - target_w_mm) / target_w_mm
        if width_drift > width_tol:
            violations += 1
            notes.append(
                f"FAIL: exported PDF width {actual_w_mm:.1f} mm differs from "
                f"target {target_w_mm:.1f} mm by {width_drift * 100:.1f}% "
                "(likely bbox_inches='tight' drift). Keep layout inside the "
                "fixed 1:1 canvas with tight=False."
            )
        if file_mb > max_mb:
            violations += 1
            notes.append(
                f"FAIL: exported PDF is {file_mb:.1f} MB (limit {max_mb:g} MB). "
                "Set rasterized=True on dense scatters/meshes."
            )

    if spec is not None and actual_h_mm > spec.max_height_mm + 1.0:
        notes.append(
            f"NOTE: height {actual_h_mm:.1f} mm exceeds ~{spec.max_height_mm:.0f} mm "
            f"guideline for a ~{spec.caption_words}-word caption."
        )

    # Effective scale if the journal rescales a drifted PDF back to target width
    effective_scale = target_w_mm / actual_w_mm if actual_w_mm > 0 else 1.0

    # Walk all non-empty Text artists
    buckets = {}
    for t in fig.findobj(Text):
        if not t.get_visible():
            continue
        s = t.get_text()
        if not s or not s.strip():
            continue
        drawn_pt = float(t.get_fontsize())
        is_let = _is_panel_letter(t)
        key = (round(drawn_pt, 2), is_let)
        entry = buckets.setdefault(key, [0, s.strip()])
        entry[0] += 1

    rows = []
    for (drawn_pt, is_let) in sorted(buckets, key=lambda k: (-k[0], not k[1])):
        count, sample = buckets[(drawn_pt, is_let)]
        lp = drawn_pt * effective_scale
        ceiling = LETTER_MAX if is_let else FONT_MAX
        if lp < FONT_MIN or lp > ceiling:
            state = "FAIL"
            violations += 1
        elif not is_let and lp > JOURNAL_WINDOW[1]:
            state = "note"
        else:
            state = "ok"
        rows.append((lp, drawn_pt, count, sample, is_let, state))

    # Cross-panel typography uniformity check
    tick_sizes = set()
    label_sizes = set()
    for ax in fig.axes:
        if not ax.get_visible() or not ax.axison:
            continue
        for lbl in (ax.xaxis.label, ax.yaxis.label):
            if lbl.get_visible() and lbl.get_text().strip():
                label_sizes.add(round(float(lbl.get_fontsize()), 1))
        for tl in list(ax.get_xticklabels()) + list(ax.get_yticklabels()):
            if tl.get_visible() and tl.get_text().strip():
                tick_sizes.add(round(float(tl.get_fontsize()), 1))

    uniform_ticks = len(tick_sizes) <= 1
    uniform_labels = len(label_sizes) <= 1
    if not uniform_ticks:
        notes.append(
            f"NOTE: tick-label sizes vary across panels ({sorted(tick_sizes)} pt). "
            "All subplots in one composite figure should share one tick size."
        )
    if not uniform_labels:
        notes.append(
            f"NOTE: axis-label sizes vary across panels ({sorted(label_sizes)} pt). "
            "All subplots in one composite figure should share one label size."
        )

    report = {
        "canvas_mm": (fig_w_mm, fig_h_mm),
        "target_width_mm": target_w_mm,
        "pdf_mm": (actual_w_mm, actual_h_mm),
        "width_drift": width_drift,
        "file_mb": file_mb,
        "text_rows": rows,
        "tick_sizes": sorted(tick_sizes),
        "label_sizes": sorted(label_sizes),
        "uniform_ticks": uniform_ticks,
        "uniform_labels": uniform_labels,
        "notes": notes,
        "violations": violations,
    }

    if verbose:
        size_line = (f"figure canvas {fig_w_mm:.1f} x {fig_h_mm:.1f} mm "
                     f"(target width {target_w_mm:.1f} mm)")
        if pdf_path is not None and file_mb is not None:
            size_line += (f" | PDF {actual_w_mm:.1f} x {actual_h_mm:.1f} mm, "
                          f"{file_mb:.2f} MB")
        print(size_line)
        for lp, dp, count, sample, is_let, state in rows:
            snippet = sample if len(sample) <= 22 else sample[:19] + "..."
            tag = " [letter]" if is_let else ""
            if abs(effective_scale - 1.0) > 1e-3:
                print(f"  [{state:>4}] {dp:5.1f} pt -> {lp:5.2f} pt landed  "
                      f"x{count:<4d} e.g. {snippet!r}{tag}")
            else:
                print(f"  [{state:>4}] {lp:5.1f} pt  x{count:<4d} "
                      f"e.g. {snippet!r}{tag}")
        for msg in notes:
            print(f"  {msg}")
        jlo, jhi = JOURNAL_WINDOW
        above_guide = sum(r[2] for r in rows if (not r[4]) and r[0] > jhi)
        if above_guide:
            print(f"  info: {above_guide} non-letter text object(s) exceed the "
                  f"official {jlo:g}-{jhi:g} pt window (acceptable under "
                  f"preset='readable' up to {FONT_MAX:g} pt).")
        print(f"  audit: {violations} violation(s) "
              f"(bounds {FONT_MIN:g}-{FONT_MAX:g} pt, letters <= {LETTER_MAX:g} pt)")

    return report, violations


# --------------------------------------------------------------------------
# Axes, panel-lettering & shared-legend helpers
# --------------------------------------------------------------------------


def clean_axes(ax, grid_axis: str = "y", box: bool = False):
    """Remove top/right spines and apply the house grid.

    box=True keeps all four spines (heatmaps, matrices, shaded scatter panels).
    grid_axis=None disables the grid entirely.
    """
    if not box:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, linestyle="--", linewidth=0.4, alpha=0.3, zorder=0)
        if grid_axis == "y":
            ax.xaxis.grid(False)
        elif grid_axis == "x":
            ax.yaxis.grid(False)
    ax.set_axisbelow(True)
    return ax


def panel_letter(ax, letter: str, dx_mm: float = -2.0, dy_mm: float = 1.5,
                 size: float = None, ha: str = "right", va: str = "bottom"):
    """Place a single Nature-style panel letter at a fixed physical mm offset.

    Anchored to the top-left corner of `ax` via `ScaledTranslation`, so the
    physical gap stays identical regardless of panel width or aspect ratio.
    For multi-panel figures with unequal subplot sizes, prefer `label_panels()`
    so row and column letters snap onto exact shared alignments.
    """
    if size is None:
        size = mpl.rcParams["figure.titlesize"]
    offset = ScaledTranslation(dx_mm * MM, dy_mm * MM, ax.figure.dpi_scale_trans)
    ax.text(0.0, 1.0, letter, transform=ax.transAxes + offset,
            fontsize=size, fontweight="bold", ha=ha, va=va)
    return ax


def label_panels(fig, axes, letters=None, dx_mm: float = None,
                 dy_mm: float = 1.5, align_rows: bool = True,
                 align_cols: bool = True, row_tol_mm: float = 4.0,
                 col_tol_mm: float = 4.0, size: float = None):
    """Place bold lowercase panel letters aligned across a composite figure.

    Resolves the figure layout first (`fig.canvas.draw()`), measures each
    panel's axes box and tight ink box (including y-ticks and y-label) in mm,
    and places `a, b, c...` at figure coordinates so unequal panel widths and
    heights never cause misaligned letters.

    Parameters
    ----------
    axes : sequence of Axes to label (invisible axes are skipped).
    letters : iterable of labels; defaults to 'a', 'b', 'c', ...
    dx_mm : explicit horizontal offset in mm from each panel's left spine.
        Default None aligns each letter with the left edge of the panel's own
        tight bounding box (y-label / y-ticks), keeping it clear of ticks and
        inside the figure canvas.
    dy_mm : vertical gap in mm above each panel's top spine.
    align_rows : snap letters in the same horizontal row onto one shared y.
    align_cols : snap letters in the same vertical column onto one shared x.
    """
    visible = [ax for ax in axes if ax.get_visible()]
    if not visible:
        return []
    if letters is None:
        letters = [chr(97 + i) for i in range(len(visible))]
    else:
        letters = list(letters)
    if len(letters) != len(visible):
        raise ValueError(f"got {len(letters)} letters for {len(visible)} visible axes")
    if size is None:
        size = mpl.rcParams["figure.titlesize"]

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fig_w_in, fig_h_in = fig.get_size_inches()
    fig_w_mm, fig_h_mm = fig_w_in / MM, fig_h_in / MM
    dpi = fig.dpi

    spine_x0 = []
    spine_y1 = []
    gs_row_key = []
    gs_col_key = []
    xs_mm = []
    ys_mm = []
    for ax in visible:
        pos = ax.get_position()
        sx0 = pos.x0 * fig_w_mm
        sy1 = pos.y1 * fig_h_mm
        spine_x0.append(sx0)
        spine_y1.append(sy1)

        try:
            ss = ax.get_subplotspec()
        except Exception:
            ss = None
        if ss is not None:
            gs_id = id(ss.get_gridspec())
            gs_row_key.append((gs_id, ss.rowspan.start))
            gs_col_key.append((gs_id, ss.colspan.start))
        else:
            gs_row_key.append(None)
            gs_col_key.append(None)

        if dx_mm is None:
            try:
                tb = ax.get_tightbbox(renderer)
                tx0 = (tb.x0 / dpi) / MM if tb is not None else sx0
            except Exception:
                tx0 = sx0
            xs_mm.append(min(tx0, sx0))
        else:
            xs_mm.append(sx0 + dx_mm)
        ys_mm.append(sy1 + dy_mm)

    if align_rows:
        used = [False] * len(visible)
        for i in range(len(visible)):
            if used[i]:
                continue
            grp = [
                j for j in range(len(visible))
                if not used[j] and (
                    (gs_row_key[i] is not None and gs_row_key[j] == gs_row_key[i])
                    or abs(spine_y1[j] - spine_y1[i]) <= row_tol_mm
                )
            ]
            shared_y = max(ys_mm[j] for j in grp)
            for j in grp:
                ys_mm[j] = shared_y
                used[j] = True

    if align_cols:
        used = [False] * len(visible)
        for i in range(len(visible)):
            if used[i]:
                continue
            grp = [
                j for j in range(len(visible))
                if not used[j] and (
                    (gs_col_key[i] is not None and gs_col_key[j] == gs_col_key[i])
                    or abs(spine_x0[j] - spine_x0[i]) <= col_tol_mm
                )
            ]
            shared_x = min(xs_mm[j] for j in grp)
            for j in grp:
                xs_mm[j] = shared_x
                used[j] = True

    # Keep glyphs safely inside the exact 1:1 canvas
    glyph_h_mm = float(size) * 25.4 / 72.0
    placed = []
    for ch, xmm, ymm in zip(letters, xs_mm, ys_mm):
        xmm = max(0.6, min(xmm, fig_w_mm - 2.0))
        ymm = max(0.6, min(ymm, fig_h_mm - glyph_h_mm - 0.6))
        t = fig.text(xmm / fig_w_mm, ymm / fig_h_mm, ch,
                     fontsize=size, fontweight="bold", ha="left", va="bottom")
        placed.append(t)
    return placed


def shared_legend(fig, handles=None, labels=None, ax=None, ncol: int = None,
                  loc: str = "lower center", bbox_to_anchor=None, **kw):
    """Place one frameless figure-wide legend, avoiding per-panel repetition.

    Preferred pattern: reserve a narrow dedicated GridSpec row/slot `ax_leg`
    and pass `ax=ax_leg`. The layout engine then accounts for the legend
    natively so it cannot collide with ticks or drift outside the 1:1 canvas.

    When `handles` is omitted, unique (handle, label) pairs are collected in
    order across all axes in `fig`.
    """
    if handles is None:
        seen = {}
        for a in fig.axes:
            if a is ax:
                continue
            hs, ls = a.get_legend_handles_labels()
            for h, lab in zip(hs, ls):
                if lab and not lab.startswith("_") and lab not in seen:
                    seen[lab] = h
        labels = list(seen.keys())
        handles = list(seen.values())
    elif labels is None:
        labels = [h.get_label() for h in handles]

    if not handles:
        return None

    if ncol is None:
        ncol = min(len(handles), 4)

    leg_kw = dict(frameon=False, ncol=ncol,
                  fontsize=mpl.rcParams["legend.fontsize"],
                  handlelength=mpl.rcParams["legend.handlelength"],
                  columnspacing=mpl.rcParams["legend.columnspacing"],
                  handletextpad=mpl.rcParams["legend.handletextpad"])
    leg_kw.update(kw)

    if ax is not None:
        ax.axis("off")
        return ax.legend(handles, labels, loc="center", **leg_kw)

    if bbox_to_anchor is not None:
        leg_kw["bbox_to_anchor"] = bbox_to_anchor
    return fig.legend(handles, labels, loc=loc, **leg_kw)


def share_outer_labels(axes, n_rows: int, n_cols: int,
                       xlabel: str | None = None, ylabel: str | None = None):
    """Keep axis labels only on the outer ring of a full subplot grid."""
    flat = axes.flat if hasattr(axes, "flat") else axes
    for i, ax in enumerate(flat):
        row, col = divmod(i, n_cols)
        if col > 0:
            ax.set_ylabel("")
            ax.set_yticklabels([])
        elif ylabel:
            ax.set_ylabel(ylabel)
        if row < n_rows - 1:
            ax.set_xlabel("")
            ax.set_xticklabels([])
        elif xlabel:
            ax.set_xlabel(xlabel)
    return axes


def reference_line(ax, kind: str = "zero", value: float = 0.0,
                   color: str = COLOR_BASELINE, lw: float = 0.8, **kw):
    """Draw the line that tells the reader which direction is good.

    kind: 'zero' | 'hline' | 'vline' | 'diagonal'
    """
    style = dict(color=color, linewidth=lw, linestyle="--", zorder=1)
    style.update(kw)
    if kind in ("zero", "hline"):
        ax.axhline(value, **style)
    elif kind == "vline":
        ax.axvline(value, **style)
    elif kind == "diagonal":
        lo = max(ax.get_xlim()[0], ax.get_ylim()[0])
        hi = min(ax.get_xlim()[1], ax.get_ylim()[1])
        ax.plot([lo, hi], [lo, hi], **style)
    else:
        raise ValueError(f"unknown reference line kind: {kind}")
    return ax


def percent_axis(ax, axis: str = "y", xmax: float = 1.0):
    """Format an axis as percentages (data given as 0-1 by default)."""
    fmt = ticker.PercentFormatter(xmax)
    getattr(ax, f"{axis}axis").set_major_formatter(fmt)
    return ax


def sci_axis(ax, axis: str = "y", limits=(-3, 3)):
    """Scientific notation as x10^n, never 1e-3.

    Prefer a unit change (kWh -> MWh) over this. Only use when no natural
    larger unit exists.
    """
    ax.ticklabel_format(style="sci", axis=axis, scilimits=limits,
                        useMathText=True)
    return ax


# --------------------------------------------------------------------------
# Colour helpers
# --------------------------------------------------------------------------


def lighten(hex_color: str, f: float):
    """f=0 returns the original colour, f=1 returns white."""
    return tuple(c + (1 - c) * f for c in mcolors.to_rgb(hex_color))


def darken(hex_color: str, f: float):
    """f=0 returns the original colour, f=1 returns black."""
    return tuple(c * (1 - f) for c in mcolors.to_rgb(hex_color))


def shade_ramp(hex_color: str, n: int = 3, span: float = 0.65):
    """n same-hue shades from the base colour outward, for sub-categories."""
    if n == 1:
        return [mcolors.to_rgb(hex_color)]
    return [lighten(hex_color, span * i / (n - 1)) for i in range(n)]


# --------------------------------------------------------------------------
# Export
# --------------------------------------------------------------------------

_OUTDIR = Path(".")


def set_outdir(path) -> None:
    """Set the parent directory that will contain pdf/, svg/, png/."""
    global _OUTDIR
    _OUTDIR = Path(path)


def save_all(base: str, fig=None, spec: FigureSpec = None, dpi: int = 300,
             formats=("pdf", "svg", "png"), tight: bool = False,
             audit: bool = True, **kw):
    """Export a complete 1:1 figure to PDF (journal), SVG (editing/Word), PNG (inspection).

    By default `tight=False` (`bbox_inches=None`) so the exported PDF keeps the
    exact 88 mm or 180 mm canvas width without silently rescaling text on
    submission. When `audit=True`, verifies the exported PDF dimensions, file
    size, font bounds and cross-panel uniformity immediately after writing.
    """
    f = fig if fig is not None else plt.gcf()
    save_kw = dict(kw)
    if "bbox_inches" not in save_kw:
        save_kw["bbox_inches"] = "tight" if tight else None

    written = []
    pdf_written = None
    for ext in formats:
        d = _OUTDIR / ext
        d.mkdir(parents=True, exist_ok=True)
        path = d / f"{base}.{ext}"
        if ext == "png":
            f.savefig(path, dpi=dpi, **save_kw)
        else:
            f.savefig(path, **save_kw)
        written.append(str(path))
        if ext == "pdf":
            pdf_written = path

    if audit:
        audit_figure(f, spec=spec, pdf_path=pdf_written, verbose=True)
    return written


# --------------------------------------------------------------------------
# Self-test: python nature_style.py -> 1:1 composite demo in ./pdf ./svg ./png
# --------------------------------------------------------------------------

if __name__ == "__main__":
    import numpy as np

    fig, spec = new_figure("double", height_mm=72)
    print(spec)

    # Unequal-width 2-panel composite + dedicated bottom legend row
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.14], width_ratios=[1.55, 1.0])
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_leg = fig.add_subplot(gs[1, :])

    rng = np.random.default_rng(0)
    x = np.linspace(0, 24, 200)
    items = list(SEMANTIC_EXAMPLE.items())[:3]
    means = []
    for i, (name, color) in enumerate(items):
        y = np.sin(x / 3 + i) + i * 0.4 + rng.normal(0, 0.03, x.size)
        ax_a.plot(x, y, color=color, label=name)
        means.append(float(np.mean(y)))

    ax_a.set_xlabel("Time (h)")
    ax_a.set_ylabel(r"Response (unit h$^{-1}$)")
    ax_a.set_xlim(0, 24)
    ax_a.set_xticks(range(0, 25, 6))
    clean_axes(ax_a)
    reference_line(ax_a, "zero")

    pos = np.arange(len(items))
    ax_b.bar(pos, means, color=[c for _, c in items], edgecolor="white",
             linewidth=0.3, width=0.58)
    ax_b.set_xticks(pos)
    ax_b.set_xticklabels([k.replace("Component ", "Comp. ") for k, _ in items])
    ax_b.set_ylabel(r"Mean response (unit h$^{-1}$)")
    clean_axes(ax_b)
    reference_line(ax_b, "zero")

    shared_legend(fig, ax=ax_leg, ncol=3)
    # Leave room at the top of the 1:1 canvas for bold panel letters
    if hasattr(fig, "get_layout_engine") and fig.get_layout_engine() is not None:
        fig.get_layout_engine().set(h_pad=0.04, w_pad=0.06,
                                    rect=(0.0, 0.0, 1.0, 0.94))
    label_panels(fig, [ax_a, ax_b])

    # Palette checks
    dc = diverging_cmap()
    got, want = mcolors.to_hex(dc(0.5)), DIVERGING[7]
    assert abs(lightness(got) - lightness(want)) < 0.5, \
        f"diverging_cmap put {got} at 0.5, expected the neutral {want}"
    print(f"\ndiverging_cmap: 0.5 -> {got} (neutral {want}, "
          f"L* {lightness(got):.1f})")
    palette_report(SEMANTIC_EXAMPLE, name="SEMANTIC_EXAMPLE")
    print()
    palette_report(CLASSES6, ordered=True, name="CLASSES6",
                   labels=[f"class {i + 1}" for i in range(len(CLASSES6))])
    print()

    save_all("demo_figure", fig, spec=spec)
    print("wrote pdf/, svg/, png/ demo_figure.*")
