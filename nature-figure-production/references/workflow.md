# Production workflow

How a submission-ready multi-panel journal figure is built end-to-end. This layer
separates a script that *plots correctly* from one that produces an exact, aligned,
editable publication figure in a single command.

## Table of contents

1. The core principle: one script, one 1:1 figure
2. Repository layout
3. The shared style module
4. Multi-panel layout engineering
5. Triple-format export without width drift
6. Visual self-inspection loop
7. Single source of truth for data & reproducibility
8. File-size management
9. Exception: cross-tool & mixed-media assembly
10. Pre-submission audit checklist

---

## 1. The core principle: one script, one 1:1 figure

**Produce the complete multi-panel figure directly in one script at exact final
printed width (88 mm or 180 mm).**

Earlier workflows split every panel and legend into separate files and relied on
manual assembly in Illustrator. With modern `GridSpec` / `SubFigure` layout engines
and closed-loop visual self-inspection, direct 1:1 composite generation is faster,
cleaner, and strictly more reproducible:

- **One command regenerates the entire figure** from `source_data.xlsx` during peer
  review or data updates — zero manual re-alignment drift.
- **One unified typography scale** governs every panel, colorbar, legend and
  annotation automatically.
- **No scaling arithmetic (`draw_scale` / `placed_mm`)**: 6.5 pt in code is 6.5 pt
  on the printed page.
- **Full vector editability survives intact** (`pdf.fonttype = 42`,
  `svg.fonttype = 'none'`), so an author or art editor can still open the exported
  PDF or SVG in Illustrator to nudge a single label if ever needed.

Modular panel export is reserved strictly for **cross-tool exceptions** (§9): e.g.
combining an R `circlize` chord diagram, a Plotly Sankey, a micrograph, or a
hand-drawn conceptual schematic with Python data panels.

## 2. Repository layout

```
project/
├── source_data.xlsx          # single source of truth (also the journal's Source Data)
├── result/                   # model / analysis outputs
└── figures/
    ├── nature_style.py       # shared 1:1 style + paper semantic colour dictionary
    ├── fig1.py               # one script per complete main or SI figure
    ├── fig2.py
    ├── suppfig7.py
    ├── pdf/                  # 1:1 vector PDF, for journal submission
    ├── svg/                  # 1:1 vector SVG, for Word embedding or fine vector edits
    └── png/                  # 300 dpi raster preview, for visual QA & collaborators
```

## 3. The shared style module

One module imported by every figure script, holding both the 1:1 style presets and
the paper's fixed semantic colour dictionaries. Changing a rule or colour once
updates every main and supplementary figure identically.

```python
from nature_style import (new_figure, clean_axes, label_panels, shared_legend,
                          save_all, SEMANTIC_EXAMPLE)

fig, spec = new_figure("double", height_mm=125)   # exact 180 x 125 mm, 1:1
```

See `../assets/nature_style.py` for the drop-in implementation.

## 4. Multi-panel layout engineering

Direct composite figures look published — rather than cramped or uneven — when five
layout constraints are honoured up front:

### 4.1 Narrative hierarchy and panel ratios

- Give the figure **one visual anchor (Hero panel)** — typically `a` (global map,
  core quadrant, headline trajectory) occupying ~35–50% of the canvas — and place
  supporting decomposition or validation panels in reading order (left-to-right,
  top-to-bottom).
- Keep main figures focused (typically **2–6 primary panels**; a homogeneous
  small-multiple array counts as one unit).

### 4.2 Aspect-ratio budgeting for fixed-aspect panels

Maps (e.g. Robinson ≈ 2:1), correlation matrices (`aspect='equal'`), and square
quadrants lock their own height-to-width ratio. If dropped into an arbitrary
`GridSpec` slot, matplotlib shrinks them inside the cell and leaves wide empty bands.

**Rule**: back-calculate `height_ratios`, `width_ratios`, and total `height_mm` from
the fixed-aspect panel's natural proportion (e.g. a 180 mm wide Robinson map needs
~85–90 mm of height; a 90 mm wide square matrix needs ~90 mm of height including ticks
and colorbar).

### 4.3 Dedicated slots for shared legends and colorbars

- **Prefer direct labels** on 2–4 clean curves or named regions instead of a legend.
- **Never repeat identical legends** across sibling panels. Reserve a narrow
  dedicated `GridSpec` row or column (`height_ratios=[..., 0.12]`) and call
  `shared_legend(fig, ax=ax_leg, ncol=...)`. Unlike floating `fig.legend(...)`, a
  dedicated grid slot is sized by `constrained_layout`, so it cannot collide with
  x-axis labels or drift outside the canvas.
- **Keep independent encodings local**: if panel `a` uses a region palette and
  panels `c–d` use a cost-component palette, place each legend adjacent to its own
  panel group (or inside its `SubFigure`).
- **Share one colorbar** for panels encoding the same continuous quantity with
  unified `vmin`/`vmax`. Use `cax=` or a slim `aspect=25–40` bar with 3–5 ticks and
  `extend='both'` whenever extreme values are clipped.

### 4.4 Physically aligned panel letters (`a, b, c`)

Do **not** place panel letters with `ax.text(-0.14, 1.06, ..., transform=ax.transAxes)`
when panels differ in width or height: `-0.14` of a 180 mm panel is 25 mm while
`-0.14` of a 50 mm panel is 7 mm, producing staggered letters and collisions.

Call `label_panels(fig, axes)` after layout is built:

```python
if hasattr(fig, "get_layout_engine") and fig.get_layout_engine() is not None:
    fig.get_layout_engine().set(h_pad=0.05, w_pad=0.05, rect=(0.0, 0.0, 1.0, 0.95))
label_panels(fig, [ax_a, ax_b, ax_c, ax_d])
```

`label_panels()` resolves the final layout, aligns each bold lowercase letter to its
panel's tight left edge (clear of y-labels and y-ticks), and snaps same-row and
same-column letters onto razor-straight baselines — even when a row mixes an
`aspect='equal'` matrix, a map, or a marginal histogram.

### 4.5 Gutters and outer-ring labels

- Coupled sub-panels sharing an axis (map + marginal profiles, trajectory + endpoint)
  use tight gaps (1–2 mm) and suppress duplicate tick labels.
- Independent panels use uniform gutters (~5–8 mm) so tick labels never touch
  neighbouring spines.
- For grids of homogeneous panels, keep axis labels on the outer ring only
  (`share_outer_labels` or `tidy_grid` for ragged bottom rows, plus `fig.supylabel`).

## 5. Triple-format export without width drift

**The `bbox_inches='tight'` trap.** On a 1:1 composite figure, passing
`bbox_inches='tight'` silently expands or shrinks the exported PDF whenever any
label, panel letter, or legend extends beyond `figsize`. When typesetters scale a
198 mm PDF back to 180 mm, every font size and line weight shrinks (~0.91×).

`save_all()` therefore defaults to `tight=False` (`bbox_inches=None`) and immediately
runs `audit_figure()` on the exported PDF:

```python
save_all("fig2", fig, spec=spec)   # writes pdf/, svg/, png/ + verifies PDF MediaBox
```

Why all three formats:

- **PDF** — exact 1:1 editable vector deliverable for journal submission.
- **SVG** — lossless vector for Word embedding (`asvg:svgBlip`) or rare manual
  micro-adjustments in Illustrator / Figma.
- **PNG** (300 dpi) — for closed-loop visual self-inspection and quick collaborator
  previews.

If `audit_figure()` reports a PDF width drift > 2% or clipped labels, adjust
`GridSpec` margins / `height_mm` / `constrained_layout` pads rather than turning on
`tight=True`.

## 6. Visual self-inspection loop

A script that exits cleanly with 0 font violations can still have overlapping labels,
a clipped legend, or an awkward whitespace band around a map. **Before considering
any figure finished, visually inspect the rendered 300 dpi PNG** (and check the
exported PDF's fonts and `/MediaBox`):

1. **Zero overlap**: check every tick label, rotated category name, bar-top value,
   direct point label, stat box, legend entry, colorbar tick, and panel letter.
2. **Zero clipping**: confirm nothing touches or gets cut off at the 88/180 mm
   canvas border.
3. **Alignment & balance**: verify same-row/column spines and `a, b, c` letters align
   and no fixed-aspect panel leaves an unintended blank stripe.
4. **Cold-read check (`SKILL.md` Step 3d)**: confirm units, `n`, reference lines,
   colour bars, and orientation cues are present.
5. **PDF font & rendering parity**: verify all PDF fonts are embedded TrueType (not
   Type 3) and match the PNG preview.

Iterate in code and re-render until every visual check and `audit_figure()` pass.

## 7. Single source of truth for data & reproducibility

Regenerate every figure directly from the **published source-data file**, never from
intermediate ad-hoc outputs:

```python
from pathlib import Path
HERE = Path(__file__).resolve().parent      # cwd-independent
SRC  = HERE.parent / 'source_data.xlsx'
df   = pd.read_excel(SRC, sheet_name='Fig2')
```

Consequences:

- Numbers in the figure, Source Data file, and manuscript text can never drift apart.
- Every figure regenerates in one command from a clean checkout.
- No manual post-hoc edits to data values in a vector editor: if a number, bar, or
  point must change, fix the script and re-run.
- Pin dependencies (`requirements.txt`) so matplotlib updates do not silently shift
  layouts.
- Comment any derived plotting metric inline so reviewers can audit the definition.

## 8. File-size management

The 50 MB per-figure submission cap is real, and vector scatter layers are the usual
culprit.

| Situation | Remedy |
|---|---|
| Scatter with n > ~5,000 | `ax.scatter(..., rasterized=True)` — marks rasterise at 300 dpi; axes, fit lines and text stay editable vector |
| High-resolution raster basemap | Downsample to printed size at 300 dpi before plotting |
| Full-resolution coastlines on a global map | Use `'110m'` globally; save `'50m'`/`'10m'` for regional extents |
| Dense 2D heatmap / pcolormesh | `pcolormesh(..., rasterized=True)` |

`rasterized=True` fully satisfies the mixed-figure rule: raster data at ≥ 300 dpi
underneath independent editable vector axes and text.

## 9. Exception: cross-tool & mixed-media assembly

Use modular panel export **only** when a single figure genuinely combines
incompatible rendering engines that cannot share one Python canvas:

- **R `circlize` chord diagram (`assets/nature_chord.R`)** + Python panels;
- **Plotly Sankey / alluvial** (`panels.md` §11) + Python panels;
- **Conceptual schematic / system topology / photograph / micrograph** (Illustrator,
  Figma, BioRender, microscope) + Python data panels (common in Figure 1).

Rules when this exception applies:

1. **Draw each Python/R component at its exact target placed width in mm** (1:1,
   using the same `journal` font preset: 6.5 pt ticks/axes, 7.0 pt annotations) so no
   component needs rescaling on import and typography matches seamlessly across tools.
2. **Assemble on an exact 88 mm or 180 mm RGB artboard** in **Adobe Illustrator**
   (preferred) or **PowerPoint** (acceptable if every object stays live vector).
   Never assemble in Word or flatten in Photoshop.
3. Place PDFs/SVGs as vector (`File > Place`), align panels on a grid with uniform
   3–5 mm gutters, add matching 8.5 pt Arial bold panel letters if not already placed,
   and save working `.ai` plus submission `.pdf`.
4. **Icon provenance for schematics**: version reusable SVG/PNG icons under
   `figures/icons/` with a `README.md` recording each icon's source and licence for
   the journal's Third Party Rights form.
5. Open the assembled PDF, zoom to 800%, and confirm all text stays crisp, selectable,
   and embedded.

---

## 10. Pre-submission audit checklist

Run every item before submission. Mark CRITICAL failures first.

### Specification & PDF integrity
- [ ] Exported PDF `/MediaBox` width is 88 mm or 180 mm (within ±2%, no `tight` drift)
- [ ] Height is within the caption-dependent ceiling (`spec.md` §3)
- [ ] All printed text is within 5–10 pt (`journal` preset 6.5–7.0 pt sits inside
      Nature's official 5–7 pt window; bold panel letters 8.5–10.5 pt)
- [ ] Axis labels, tick labels and legend text are **uniform across all panels** in
      the figure (`audit_figure()` reports zero uniformity notes)
- [ ] Arial or Helvetica throughout, including mathtext (`$^{-1}$`, `CO$_2$`)
- [ ] RGB colour mode (original research)
- [ ] Charts/maps/schematics exported as vector PDF (plus SVG), never PNG/JPG
- [ ] Raster components ≥ 300 dpi, never upsampled
- [ ] Text, arrows and overlays stay editable vector; nothing flattened
- [ ] File size ≤ 50 MB
- [ ] `pdf.fonttype = 42` and `svg.fonttype = 'none'` set
- [ ] Every font in the PDF is embedded (`pdffonts` or `pypdf`), and the PDF itself
      was inspected — not only the PNG preview

### Composite layout & visual QA
- [ ] Rendered 300 dpi PNG visually inspected: zero overlapping ticks, labels,
      bar values, callouts, legends, colorbars, or panel letters
- [ ] Zero elements clipped at the 88/180 mm canvas edges
- [ ] Panel letters lowercase, bold, no parentheses, aligned across rows and columns
      (`label_panels()` or physical mm offsets)
- [ ] Fixed-aspect panels (maps, matrices, quadrants) budgeted into `GridSpec` ratios
      with no awkward blank bands
- [ ] Shared legends placed once per encoding (never duplicated per panel); direct
      labels used where cleaner
- [ ] Shared continuous scales use one `vmin`/`vmax` and one slim colorbar
- [ ] Inner panels of homogeneous grids carry no duplicate axis labels

### House style
- [ ] No verbose `set_title()` on data panels
- [ ] Axis labels sentence case, units in parentheses, negative exponents
- [ ] Tick values in 0.1–999 (`auto_unit`), or `useMathText=True`
- [ ] Top and right spines removed (or `box=True` used consistently for matrices/quadrants)
- [ ] Grid y-only, dashed, alpha ≤ 0.3
- [ ] Legend `frameon=False`, no legend title
- [ ] Tick direction consistent across the whole paper

### Colour
- [ ] ≤ 6 saturated colours
- [ ] Semantic colours identical to every other figure in the paper
- [ ] Colour-blind safe; no red/green as the only distinction
- [ ] Dual encoding (colour + linestyle / marker / hatch)
- [ ] No `jet` / `rainbow`
- [ ] Diverging colormap centred on a meaningful zero (`diverging_cmap` / `TwoSlopeNorm`)
- [ ] Log norm used for long-tailed count data

### Honesty
- [ ] Axis ranges not truncated to exaggerate; breaks marked if used
- [ ] Error bars defined in the caption (SD / SE / CI) with `n`
- [ ] Distributions shown, not just means
- [ ] Clipped colour ranges shown with `extend='both'`
- [ ] Independent y-limits in small multiples disclosed in the caption
- [ ] Every number in the figure traceable to `source_data.xlsx`

### Caption
- [ ] First sentence states the finding, not the setup
- [ ] Self-contained; all abbreviations defined
- [ ] 2–5 sentences
- [ ] Statistical tests, `n`, and error definitions stated

### Decoration & completeness
- [ ] No 3D, no drop shadow, no bevel, no meaningless gradient
- [ ] Cold-read pass (`SKILL.md` Step 3d) passed: every necessary reference line,
      colour bar, unit, `n`, and map layer is present
