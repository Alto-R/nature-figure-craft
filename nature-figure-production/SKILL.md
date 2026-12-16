---
name: nature-figure-production
description: >-
  Produce, style and audit submission-ready 1:1 composite research figures once
  the chart type is settled. Use for Nature-family artwork, matplotlib styling,
  multi-panel GridSpec layouts, distributions, forest plots, compositions, fits,
  densities, timelines, matrices, Sankey flows, small multiples, maps, quadrant
  plots and chord diagrams, or when a figure looks unprofessional or bare.
  Applies exact 88/180 mm widths, uniform journal typography, aligned panel
  letters, in-figure shared legends, editable PDF/SVG plus PNG previews,
  automated PDF audits and visual self-inspection. For chart-type selection use
  chart-type-chooser first. Excludes slides, posters, dashboards and conceptual
  schematics without data.
license: CC-BY-4.0
---

# Nature Figure Production

## Client compatibility

Use this skill in Claude Code or OpenAI Codex with the same workflow and resources.
Resolve `assets/` and `references/` relative to this `SKILL.md`, not the user's
working directory. Copy the needed plotting modules into the user's figure-code
directory, or add the installed `assets/` directory to the script's import path.
Run plotting scripts in the user's project and keep exports there.

In Codex, invoke explicitly with `$nature-figure-production` or let the client
select it. Reuse the data paths, chosen claim, filters, chart type and encoding
plan already agreed with `chart-type-chooser` or in another client session.
When the chart type is already fixed, use this skill directly.

## Overview

Most figure advice stops at "use Arial and 300 dpi". That is not what gets a figure
through production. Nature-branded journals impose a **physical** specification —
exact column widths in millimetres, a tight printed type-size window, an
editable-vector requirement, and a 50 MB per-file cap — and a **house style** that
reviewers read as a signal of competence long before they read the data.

This skill covers three layers, in the order they must be decided:

1. **Spec layer** — non-negotiable print-engineering constraints (exact 88/180 mm
   1:1 canvas, printed font bounds, editable TrueType vector, RGB, 50 MB cap).
2. **Style layer** — unified typography across panels, clean axes, semantic colour,
   and Nature-family multi-panel composition.
3. **Production layer** — **single-script 1:1 composite output** directly from
   source data, paired with an automated PDF/font audit and a mandatory visual
   self-inspection loop. (Modular panel export is reserved only for cross-tool
   figures that combine incompatible engines such as R `circlize` or external
   photographs/schematics.)

Layers 1 and 2 mostly take things away. That is the right default and it is also the
easy failure: a figure can pass every rule here and still be one nobody reads. Step 3d
runs once in the other direction — what is this figure still missing — before export.

Load references on demand:

- **[references/spec.md](references/spec.md)** — official final-artwork requirements, size tables, format rules
- **[references/style.md](references/style.md)** — typography, aligned panel letters, axes, in-figure legends, colour system, colormap selection
- **[references/panels.md](references/panels.md)** — the recurring data-panel families: distributions, coefficients, compositions, fits, density panels, state timelines, matrices, flow panels, small-multiple grids
- **[references/palettes.md](references/palettes.md)** — palette gallery: worked diverging, sequential, ordinal, qualitative, semantic, 2×2 and region-fill schemes, with hexes, the job each does, and the measured lightness that makes it check out
- **[references/composition.md](references/composition.md)** — ten reusable multi-panel layout templates, flagged by whether they need coordinates
- **[references/quadrant.md](references/quadrant.md)** — region plots: where the dividing lines come from, sensitivity, naming, layering, marginals, insets, the embedded legend-as-schematic
- **[references/maps.md](references/maps.md)** — map panels: the layer stack, basemap presets, points vs polygons, implementation traps, which layer to turn on. Skip if the data has no coordinates
- **[references/workflow.md](references/workflow.md)** — single-script 1:1 composite pipeline, layout engineering, visual QA loop, cross-tool exceptions, pre-submission checklist
- **[assets/nature_style.py](assets/nature_style.py)** — drop-in 1:1 module: `new_figure()`, `figure_spec()`, `apply_style()`, `label_panels()`, `shared_legend()`, `audit_figure()`, `save_all()`, plus all palette constants, `diverging_cmap()`, `palette_report()`
- **[assets/nature_panels.py](assets/nature_panels.py)** — the recurring panel families: `violin_box()`, `forest()`, `stacked_bars()`, `grouped_bars()`, `fit_line()`, `density_field()`, `runs()`, `state_bands()`, `matrix_panel()`, plus `auto_unit()`, `headroom()`, `stat_box()`, `ragged_grid()`, `tidy_grid()`
- **[assets/nature_map.py](assets/nature_map.py)** — map panel layers (works directly inside composite `GridSpec` slots): `map_axes()`, `polygon_overlay()`, `choropleth()`, `density_field()`, `value_points()`, `add_colorbar()`, `marginal_profile()`, `pick_cmap()`
- **[assets/nature_quadrant.py](assets/nature_quadrant.py)** — region plots: `threshold()`, `gmm_threshold()`, `sensitivity()`, `regions()`, `region_background()`, `divider()`, `bubble_scatter()`, `marginal_axes()`, `marginal_dist()`, `zoom_inset()`, `label_points()`, `counts_table()`, `partition_legend(ax=...)`
- **[assets/nature_chord.R](assets/nature_chord.R)** — chord diagram (R `circlize`, cross-tool exception): magnitude-encoded ribbon opacity, sub-threshold ribbons hidden without shrinking sectors, printed-pt label sizing, cairo vector PDF export, opt-in grouping

Each Python asset runs a 1:1 self-test on synthetic data (`python nature_style.py`,
`python nature_panels.py`, `python nature_quadrant.py`); R chord runs via
`Rscript nature_chord.R`.

## When to use this skill

- Any matplotlib / seaborn / cartopy single-panel or multi-panel figure destined
  for a journal.
- A global or regional map panel (standalone or inside a multi-panel `GridSpec`)
  — use the layer stack in Step 3b rather than starting from a blank basemap.
- Preparing, laying out, or fixing final artwork before submission or at revision.
- A figure that is technically clean but reads as bare, crowded, or misaligned —
  Steps 3d and 6.
- Auditing an existing figure against journal requirements.

## When NOT to use this skill

- Deciding **which chart type** to draw. Use `chart-type-chooser` first, then come back here.
- Slides, posters, or web dashboards. Different constraints entirely.
- Pure conceptual schematics with no data (Figure 1 motivated examples, method
  overviews). Draw those in Illustrator / Figma / PowerPoint; only the spec layer
  applies.

---

## Core procedure

### Step 0 — Fix the 1:1 figure canvas and one unified typography hierarchy

Build the complete figure directly at **exact final printed dimensions (1:1)** —
no scaling conversions, no separate panel/legend exports, and no post-hoc assembly
for standard quantitative figures.

| Target layout | Exact canvas width | Typical max height (<300-word caption) |
|---|---|---|
| Single column | **88 mm** (`3.46 in`) | ≤ 130 mm (up to 180–220 mm for short captions) |
| Double column | **180 mm** (`7.09 in`) | ≤ 185 mm (up to 210–225 mm for short captions) |

```python
from nature_style import new_figure, clean_axes, shared_legend, label_panels, save_all

fig, spec = new_figure("double", height_mm=120)     # exact 180 x 120 mm, 1:1
gs = fig.add_gridspec(2, 2, height_ratios=[1.2, 1.0], width_ratios=[1.5, 1.0])
...
label_panels(fig, axes)
save_all("fig2", fig, spec=spec)                    # writes pdf/ svg/ png/ + runs audit
```

**One typography hierarchy governs the entire composite figure.** Every subplot in a
journal figure shares the same tick, axis-label and legend size — never vary tick
sizes between narrow and wide panels within the same figure, or the result looks
pasted together.

| Preset | Body / annotations | Axis labels, ticks, legends | Panel letters (`a, b, c`) | When to use |
|---|---:|---:|---:|---|
| **`journal`** (default) | **7.0 pt** | **6.5 pt** | **8.5 pt bold** | Submission-ready Nature-family figures; every non-letter text object sits strictly inside Nature's official **5–7 pt** artwork window without crowding 3–4 column grids |
| **`readable`** | **8.5 pt** | **8.0 pt** | **9.5 pt bold** | Sparse single-column plots, preprints, or talks where slightly larger type is wanted |

**Axis labels, tick labels and legend text are intentionally one size** (`tick`). An
axis label set larger than its own ticks reads as a mini-heading (which is the
caption's job), and an oversized legend competes with the data. `body` (+0.5 pt) is
reserved for in-plot statistics and key callouts. Hard printed bounds are **5–10 pt**
(panel letters ≤ **10.5 pt**).

### Step 1 — Apply the global 1:1 style block

`new_figure()` calls `apply_style(spec)` automatically. Paste the block inline only
if you cannot import `nature_style.py`:

```python
import matplotlib.pyplot as plt

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 7.0,            # 1:1 printed pt (journal preset)
    'axes.labelsize': 6.5,       # axis label = tick = legend, uniform across panels
    'axes.titlesize': 6.5,
    'xtick.labelsize': 6.5,
    'ytick.labelsize': 6.5,
    'legend.fontsize': 6.5,
    'figure.titlesize': 8.5,     # bold panel letters a, b, c
    'axes.linewidth': 0.6,
    'xtick.major.width': 0.6,
    'ytick.major.width': 0.6,
    'xtick.major.size': 2.5,
    'ytick.major.size': 2.5,
    'xtick.direction': 'out',
    'ytick.direction': 'out',
    'lines.linewidth': 1.0,
    'lines.markersize': 3.0,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'standard',  # CRITICAL: keep exact 88/180 mm canvas
    'pdf.fonttype': 42,          # TrueType -> text stays editable (REQUIRED)
    'ps.fonttype': 42,
    'svg.fonttype': 'none',      # keep SVG text editable
    'axes.unicode_minus': False,
    'mathtext.fontset': 'custom',
    'mathtext.rm': 'Arial',
    'mathtext.it': 'Arial:italic',
    'mathtext.bf': 'Arial:bold',
    'mathtext.default': 'regular',
})
```

Two non-negotiables inside this block:

1. **`pdf.fonttype = 42` and `svg.fonttype = 'none'`** keep every glyph as editable
   text rather than Type 3 outlines.
2. **`savefig.bbox = 'standard'` (never blind `bbox_inches='tight'`)**. On a 1:1
   composite figure, `bbox_inches='tight'` silently widens or narrows the exported
   PDF whenever a label or external legend sticks out. When the journal rescales a
   198 mm PDF back down to 180 mm, every font size and line weight drifts. Fit the
   whole layout cleanly inside the fixed 88/180 mm canvas using `constrained_layout`
   or explicit `GridSpec` margins, then verify the exported PDF's real `/MediaBox`
   dimensions with `audit_figure()`.

### Step 2 — Define a semantic colour dictionary before plotting

One physical quantity gets one colour, fixed for the entire paper — main text,
supplement, and response-to-reviewers alike. Readers learn the code from Figure 1 and
stop consulting legends.

```python
QUANTITY = {
    'Component A': '#4C72B0',
    'Component B': '#DDAA33',
    'Component C': '#808080',
    'Component D': '#8172B3',
    'Component E': '#d47d49',
    'Component F': '#C44E52',
}
```

Rules: ≤6 saturated colours; give the elements the figure is arguing about more
visual weight than the rest; dual-encode (colour + linestyle / marker / hatch) so the
figure survives greyscale printing.

Pick the *shape* of the scheme before the hues, and pick it from the variable:
diverging only where there is a real midpoint, sequential where there is not,
an ordered ramp for ranked categories, a qualitative set only for unranked ones.
**[references/palettes.md](references/palettes.md)** has worked schemes ready to
copy, and the same schemes are importable from `nature_style.py`:

```python
from nature_style import DIVERGING, diverging_cmap, CLASSES6, NPG, palette_report

cmap = diverging_cmap()                       # neutral pinned to 0.5, not 0.583
palette_report(QUANTITY, name='QUANTITY')     # check L* separation before it spreads
```

Rules for colour and colormap selection: `references/style.md` §9–13.

### Step 3 — Compose the multi-panel layout and apply house style

#### Multi-panel composition rules (Nature-family craft)

- **Hero + supporting rhythm**: Give the primary panel (usually `a` — global map,
  core quadrant, main trajectory) 35–50% of the figure area and arrange decomposition
  or heterogeneity panels in reading order (left-to-right, top-to-bottom). Avoid
  uniform grids of unrelated equal boxes.
- **Budget `GridSpec` ratios for fixed-aspect panels**: Maps (Robinson ≈ 2:1),
  square quadrants (1:1), and correlation matrices (`aspect='equal'`) lock their own
  proportions. Back-calculate `width_ratios`, `height_ratios`, and overall `height_mm`
  from those natural ratios so matplotlib does not leave awkward blank bands around
  them.
- **Consistent gutters**: Use tight gaps (1–2 mm) between coupled panels sharing an
  axis (map + marginals, trajectory + endpoint) and uniform wider gutters (5–8 mm)
  between independent panels.
- **Physically aligned panel letters**: Use `label_panels(fig, axes)` (or physical
  mm offsets via `panel_letter()`). **Do not use `ax.text(-0.14, 1.06, ...,
  transform=ax.transAxes)` across unequal panels** — a fraction of axes width/height
  shifts in mm whenever panels differ in size, causing misaligned `a, b, c`.
  `label_panels()` snaps same-row letters to one horizontal baseline and same-column
  letters to one vertical edge, including across fixed-aspect matrices and marginals.
- **In-figure legends and colorbars**:
  - **Direct-label first** when 2–4 series are cleanly separated or regions are
    named — eliminates eye travel to a legend.
  - **One shared legend per encoding**: Never repeat the same legend in multiple
    panels. Reserve a dedicated narrow `GridSpec` row or cell and pass `ax=ax_leg` to
    `shared_legend(fig, ax=ax_leg, ncol=...)` so the layout engine reserves exact
    space and prevents overlap or clipping.
  - **Keep distinct encodings local**: If panel `a` encodes regions and panels `c–d`
    encode cost components, place each legend beside its own panel group rather than
    merging unrelated keys.
  - **Share colorbars across identical quantities**: Unify `vmin`/`vmax` and place
    one slim colorbar (aspect ~25–40, 3–5 ticks, `extend='both'` when clipped).

#### Per-axes house-style checklist

- [ ] No verbose `ax.set_title()` on data panels (brief variable/scenario headers
      above small-multiple columns are allowed at tick size, unbolded)
- [ ] Axis labels in **Sentence case** with units in parentheses as **negative
      exponents**: `r'Flux (mol m$^{-2}$ s$^{-1}$)'`, never `mol/m2/s`
- [ ] Tick values in 0.1–999; convert units (`auto_unit`) rather than showing `1e-3`
- [ ] `clean_axes(ax)`: top and right spines off (or `box=True` for matrices/quadrants)
- [ ] Grid on y only (`ls='--'`, `lw=0.4`, `alpha=0.3`); x grid off
- [ ] Legend `frameon=False`, no legend title
- [ ] Reference line where one exists (zero, 1:1 diagonal, median, break-even)
- [ ] Dense marks separated with white hairlines (`edgecolor='white', lw=0.2–0.3`)
- [ ] Only outer axes of a shared grid carry axis labels (`share_outer_labels` /
      `tidy_grid` + `fig.supylabel`)
- [ ] Scatter with n > ~5,000 or dense mesh: `rasterized=True` (keeps PDF ≤ 50 MB)

### Step 3a — The recurring panel families

Most panels belong to one of a handful of **families**, each with two or three
decisions that a styling pass cannot see because nothing looks obviously broken when
they are wrong. Full recipes in **[references/panels.md](references/panels.md)**;
code in `assets/nature_panels.py`.

```python
from nature_panels import violin_box, forest, stacked_bars, fit_line, density_field

violin_box(ax, groups, labels=names, show_n=True)   # Tukey whiskers, real n
forest(ax, names, beta, ci_lo, ci_hi, order=ORDER)  # bounds, not distances
stacked_bars(ax, x, components)                     # total as its own mark
fit_line(ax, x, y)                                  # band stops at the data
```

Key decisions:

1. **Violins hide `n` and fake their whiskers.** Redraw whiskers at Tukey 1.5 × IQR
   and print `n` whenever groups are unbalanced.
2. **`xerr` wants distances; `conf_int()` returns bounds.** `forest()` takes bounds.
3. **A stacked bar shows composition, not totals.** Draw the total as its own
   line-and-marker layer (`total=True`).
4. **A confidence band stops where the data stops**, and the caption names whether
   it is a CI on the fitted line or a prediction interval.
5. **Above ~5,000 points a scatter is a silhouette.** Switch to `density_field()`
   with a colour bar.
6. **Intervals, never asterisks.** Colour by whether the interval excludes the
   reference (`panels.md` §4).
7. **A ragged bottom row breaks the outer-ring label rule.** Test `i + n_cols >= n`
   (`tidy_grid()`), not `row == n_rows - 1`.

Sankey and alluvial panels are covered in `panels.md` §11.

### Step 3b — Maps: five layers, chosen against the claim

Skip this step if the data has no coordinates. Full recipe in
**[references/maps.md](references/maps.md)**; code in `assets/nature_map.py`.
`map_axes()` accepts `fig=` and `subplot_spec=` so map panels drop straight into a
composite figure's `GridSpec`:

```python
from nature_style import new_figure, label_panels, save_all
from nature_map import use_basemap, map_axes, value_points, add_colorbar

use_basemap("published_linework")
fig, spec = new_figure("double", height_mm=115)
gs = fig.add_gridspec(2, 2, height_ratios=[1.5, 1.0])
_, ax_map = map_axes(fig=fig, subplot_spec=gs[0, :])
sc = value_points(ax_map, lon, lat, value)
add_colorbar(fig, ax_map, sc, "Value (unit)")
```

The four map decisions that matter:

1. **Preset.** Prefer `published_linework` (near-white land, near-black hairline
   coastline, no frame, labelled graticule) over `global_points` for global point
   maps. **Frame and graticule are a pair** — never mix halves on Robinson.
2. **Points or polygons**, decided by unit of observation, not taste.
3. **Which layers to turn on** — see `maps.md` §8.
4. **Colormap from the data** (`pick_cmap`): diverging centred on the reference when
   values straddle it, sequential otherwise, never rainbow.

### Step 3c — Chart families that carry their own geometry

#### Region plots (quadrants)

Full method in **[references/quadrant.md](references/quadrant.md)**; code in
`assets/nature_quadrant.py`. The four rules:

1. **It is a classifier displayed over a scatter**, not a scatter with stray lines.
   Delete the points — if the panel still says something, it is a region plot.
2. **Every dividing line carries a stated rule.** Definitional (`y = x`, zero, a
   standard) > model-derived (mixture crossing with ΔBIC) > distributional (median
   with sensitivity recount) > eyeballed (never). State rule and number in caption.
3. **The background is the classifier evaluated on a grid** (`region_background`),
   so fill and counts share one code path.
4. **The legend is a thumbnail of the partition**, drawn directly into a `GridSpec`
   slot or corner inset of the composite figure via `partition_legend(part, ax=ax_leg)`.

```python
from nature_quadrant import (threshold, regions, region_background, divider,
                             bubble_scatter, partition_legend)

t = threshold(df.cost, "median", unit="USD kWh$^{-1}$")
part = regions([("Viable, low cost",  lambda x, y: y >= x and x <= t.value),
                ("Viable, high cost", lambda x, y: y >= x)],
               default="Unviable")
region_background(ax, part, xlim, ylim)
divider(ax, x=t.value, diagonal=True)
bubble_scatter(ax, df.cost, df.price, size=df.flow)
partition_legend(part_thumb, ax=ax_leg, dividers=dict(x=0.5, diagonal=True))
```

#### Chord diagrams (R `circlize`, cross-tool exception)

Code in `assets/nature_chord.R`. Kept in R because `circlize` solves sector
allocation and ribbon geometry cleanly.

- **Readable at ~10–15 sectors, decorative above ~30.** Aggregate or switch to
  Sankey / transition matrix.
- **Hide small ribbons with alpha = 0, never by dropping rows** (which shrinks
  sector totals).
- **Opacity carries magnitude** (sqrt scale); **colour carries a category**.
- **Grouping is opt-in** (`group=` or `group_fun=`) with small within-group and
  large between-group gaps.
- `cell.padding = c(0,0,0,0)` prevents silent dropping of small sectors.
- Export via `cairo_pdf()` (never `pdf()` + extrafont) so Arial embeds cleanly.
- Pair with `chord_legend()` when combining into a cross-tool figure (`workflow.md` §9).

### Step 3d — Add what the figure is missing (cold read)

A figure has two failure modes: **cluttered** and **bare**. Every step above strips
waste, which can leave a compliant figure that tells the reader nothing. Before
finalising, inspect the rendered PNG cold and answer four questions:

1. **Where am I?** On a map: could a reader locate the regions without the caption?
   On a plot: do axis labels, ticks and units stand on their own?
2. **What am I supposed to look at first?** Does visual weight (size, colour
   saturation, `zorder`) land on the finding rather than the background?
3. **What is missing that I would have to ask for?** Units, `n`, a reference line,
   a colour bar, an outlier label, map borders/graticule (`maps.md` §8), marginals
   or a zoom inset (`quadrant.md` §7–8).
4. **Would I stop on this figure while skimming?** Does each panel make a clear visual
   argument without relying on decoration (no 3D, drop shadows, or empty gradients)?

If a question fails, add the missing informative layer and record why.

### Step 4 — In-script annotations and editable-vector discipline

Because the script produces the complete 1:1 figure directly, **put all legitimate
figure text in the script** — while keeping strict editorial restraint and preserving
full vector editability:

| Put in the script | Keep OUT of the plot area |
|---|---|
| Bold panel letters (`a, b, c`) via `label_panels()` | Verbose `ax.set_title()` headers (use the caption instead) |
| Data-derived statistics (`stat_box`: `n`, `R²`, `P`, slope, bar-top totals, threshold values) | Explanatory prose sentences ("higher is better", method summaries) |
| Selective direct labels on key curves, regions, or focal outliers (`label_points`) | Labelling every point in a dense cloud |
| Concise reference markers, arrows, or bracket indicators for key transitions | Decorative boxes, shadows, or redundant legends |

**The simplicity test**: if a panel needs a sentence of prose drawn on top of it to
be understood, fix the chart type or encoding rather than writing on the plot.

Every text object, arrow, and bracket emitted by matplotlib with `pdf.fonttype = 42`
and `svg.fonttype = 'none'` remains an independent editable vector object — so
authors or journal art editors can still adjust wording or nudge a label in
Illustrator without re-running the analysis.

### Step 5 — Export 1:1 (`PDF` + `SVG` + `PNG`) and run the automated audit

```python
from nature_style import save_all

save_all("fig2", fig, spec=spec)     # -> pdf/fig2.pdf, svg/fig2.svg, png/fig2.png
```

`save_all()` exports with `tight=False` (`bbox_inches=None`) to preserve exact
88/180 mm dimensions and automatically runs `audit_figure()` to verify:

1. **Actual exported PDF width** matches the target 88 mm or 180 mm within ±2% (zero
   `bbox_inches='tight'` drift);
2. **Every rendered `Text` artist** falls inside `5–10 pt` (panel letters ≤ 10.5 pt),
   flagging any hard-coded `fontsize=` overrides;
3. **Cross-panel typographic uniformity** — warns if tick or axis-label sizes differ
   across subplots inside the same figure;
4. **File size ≤ 50 MB** (use `rasterized=True` on >5,000-point scatters or dense
   meshes).

**Cross-tool exception**: Only when a figure combines incompatible rendering engines
(R `circlize` chord diagram, Plotly Sankey, photograph/micrograph, or hand-drawn
conceptual schematic), export each component at its exact final placed width in mm
and assemble in Illustrator or PowerPoint (`references/workflow.md` §9).

### Step 6 — Visual self-inspection loop (MANDATORY before delivery)

Never treat a zero-error script run as finished. Open and **visually inspect the
exported 300 dpi PNG** (and check embedded fonts in the PDF itself) before
delivering:

1. **Zero overlap or clipping**: No colliding tick labels, no axis labels crashing
   into neighbouring panels, no panel letters hitting y-ticks/ylabels/colorbars, no
   legends covering data, and no labels clipped at the 88/180 mm canvas boundary.
2. **Alignment and proportions**: Same-row and same-column panel letters and axis
   spines align cleanly; no awkward blank bands around fixed-aspect maps or matrices;
   margins and gutters feel even.
3. **Hierarchy and readability**: One consistent font scale across all panels;
   legends, colorbars and direct labels read effortlessly at 1:1; passes the cold
   read in Step 3d.
4. **PDF integrity**: Confirm fonts are embedded TrueType (not Type 3 outlines) and
   the PDF matches the PNG preview.

If anything collides, clips, or looks unbalanced, **fix the layout code, re-export,
and visually re-inspect** until both the visual pass and `audit_figure()` pass clean.

### Step 7 — Run the pre-submission audit

Walk through the checklist in `references/workflow.md` §10. Report every violation
with severity (`CRITICAL` / `MAJOR` / `MINOR`) and the exact fix.

---

## Non-negotiables (CRITICAL if violated)

| Rule | Why |
|---|---|
| Vector (`PDF`/`EPS`/`AI`, plus `SVG`) for charts, schematics, maps, line art | PNG/JPG rejected as final artwork |
| Exact canvas width: 88 mm or 180 mm (exported PDF `/MediaBox` verified within ±2%) | Fixed column grid; silent `tight` resizing rescales fonts on submission |
| All printed text 5–10 pt (default `journal` preset 6.5–7.0 pt, inside Nature's 5–7 pt guide; bold panel letters 8.5–10.5 pt), Arial or Helvetica, uniform across panels | Legibility, journal compliance, and cohesive composite polish |
| `pdf.fonttype = 42` and `svg.fonttype = 'none'`, all PDF fonts embedded | Text must remain editable; unembedded fonts render as garbage |
| RGB for original research | Colour-mode requirement |
| Raster components ≥ 300 dpi, never upsampled | Upsampling adds no information |
| No drop shadow, 3D rotation, bevel, or meaningless gradient | Rasterises on export; reads as chartjunk |
| Overlays (arrows, scale bars, labels) on a raster base stay independent vector objects | Explicit mixed-figure requirement |
| ≤ 50 MB per final figure file | Hard submission limit |
| Third-party imagery cleared for rights; no web-scraped images | Legal requirement |

## Integrity rules

- Never invent data to make a figure look better. Every mark traces to a data file.
- Regenerate figures from the **published source-data file**, not intermediate
  results, so figure numbers never drift from the text.
- Honest axis ranges. If a truncated axis is necessary, mark the break explicitly.
- Error bars must be labelled in the caption as SD, SE, or CI, with `n` stated.
- Say what is shown: if a panel shows medians rather than means, the caption says so.

## Output format

When this skill produces or audits a figure, report:

1. **Figure specification & PDF audit** — target canvas (`88` or `180` × `H` mm),
   actual exported PDF dimensions and file size, typography preset (`journal` or
   `readable`), and `audit_figure()` result (including cross-panel uniformity)
2. **Layout & panel inventory** — `GridSpec` / `SubFigure` structure, panel ratios,
   each panel's letter (`a, b, ...`) and chart type, legend/colorbar placement, and
   output filenames (`pdf/`, `svg/`, `png/`)
3. **Colour assignment** — the semantic dictionary and ramps used
4. **Geometry-specific checks (Step 3c)**, when present — for region plots: rule and
   value per divider, class counts (including empty classes), sensitivity recount;
   for chords: sector count, visibility cutoff, hidden-ribbon count, full-total check
5. **Cold-read & visual self-inspection (Steps 3d & 6)** — what layers were added,
   what the visual inspection of the rendered PNG/PDF caught, and what layout fixes
   were applied (or explicit confirmation of zero defects)
6. **Audit & severity summary** — spec checklist pass/fail; `n CRITICAL, m MAJOR,
   k MINOR`, top three fixes first
