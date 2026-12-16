<div align="center">

# nature-figure-craft 📐

**Research figures are two problems, not one: which chart to draw, and how to draw it so it survives submission.**

Two research-figure skills for **Claude Code and OpenAI Codex**, plus four plotting modules that work on their own.

![Skills](https://img.shields.io/badge/skills-2-4C72B0)
![Claude Code](https://img.shields.io/badge/Claude_Code-supported-D97757)
![Codex](https://img.shields.io/badge/OpenAI_Codex-supported-00A087)
![Python](https://img.shields.io/badge/python-3.9%2B-3C5488)
![matplotlib](https://img.shields.io/badge/matplotlib-%E2%89%A53.5-0B75B3)
![R](https://img.shields.io/badge/R-circlize-982B2D)
![Code license](https://img.shields.io/badge/code-MIT-00A087)
![Docs license](https://img.shields.io/badge/docs-CC%20BY%204.0-00A087)
[![CI](https://github.com/Alto-R/nature-figure-craft/actions/workflows/ci.yml/badge.svg)](https://github.com/Alto-R/nature-figure-craft/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Alto-R/nature-figure-craft?color=DDAA33)](https://github.com/Alto-R/nature-figure-craft/releases)

**[中文](README.md)** | **[English](README-EN.md)**

</div>

---

## 🙋 About

I'm [Churui Huang](https://alto-r.github.io/), a postgraduate at Peking University. My research interests sit at the intersection of energy and transport systems · energy geography · urban computing · optimization · artificial intelligence.

This is what accumulated from my own submissions: the palettes, the layout rules, the map layer ordering, how a region plot's dividing lines get justified, and the 1:1 multi-panel composition and visual-QA constraints — most of it comes from figures I actually drew for manuscripts.

**It keeps growing.** Every new paper and every new batch of figures adds whatever I got wrong and whatever rule came out of it — `palettes.md` in particular is meant to thicken over time.

What changed in each release is in [CHANGELOG.md](CHANGELOG.md). Issues pointing out what's wrong are welcome — see [Contributing](#-contributing).

---

<div align="center">

| | | |
|:--:|:--:|:--:|
| [🧭 What this is](#-what-this-is) | [⚖️ Division of labour](#-division-of-labour) | [🚀 Install](#-install) |
| [🗂️ Layout](#-layout) | [🎨 Palette gallery](#-palette-gallery) · [🧱 Panel recipes](#-panel-recipe-gallery) | [🧩 Using the style module alone](#-using-the-style-module-alone) |
| [💡 The short version](#-the-short-version) | [🤝 Contributing](#-contributing) | [📄 License](#-license) |

</div>

---

## 🧭 What this is

Most bad figures are not badly *rendered* — they are badly *chosen*. A beautifully styled grouped bar chart of a time series is still the wrong figure. So the work is split in two, one skill each:

- **`chart-type-chooser`** — used *before* any plotting code. It profiles the data first, then asks what one sentence the figure has to make the reader remember, and returns two or three candidate chart types, the rejected alternatives *with reasons*, an encoding plan, and an anti-pattern check. Covers ~70 chart types across nine communicative intents.
- **`nature-figure-production`** — used *after* the chart type is fixed. It builds complete 1:1 multi-panel figures directly in one script to Nature-family final-artwork specifications (exact 88/180 mm widths, uniform journal typography across panels, editable vector, RGB, 50 MB cap) and house style, adds recipes for the recurring panel families (distributions, coefficients, compositions, fits, densities, state timelines, matrices) and geometry-heavy families (maps, region plots, chord diagrams), and pairs physically aligned panel letters and in-figure shared legends with automated PDF audits and visual self-inspection.

Neither makes the scientific judgement for you. They handle the part after it — getting that judgement onto the page reliably.

## ⚖️ Division of labour

| | `chart-type-chooser` | `nature-figure-production` |
|---|---|---|
| **Answers** | *Which* chart | How to make it publication-grade |
| **Input** | One sentence the reader should remember + data structure | A chosen chart type + data |
| **Output** | 2–3 candidates + reasons + rejected options + encoding plan | Sizes, style code, exported artwork, submission audit |
| **When** | **Before** writing any plotting code | **After** the chart type is settled |

> Standard order: `chart-type-chooser` → `nature-figure-production`.

## 🚀 Install

Both clients use the same `SKILL.md`, references and plotting modules. Each skill also includes `agents/openai.yaml` with a display name, short description and default prompt for Codex.

Clone the repository and install the Python dependencies first:

```bash
git clone https://github.com/Alto-R/nature-figure-craft.git
cd nature-figure-craft
python -m pip install -r requirements.txt
```

Choose the installation directory for your client:

| Client | User scope (all projects) | Project scope (copy into the target project) |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |

### Claude Code

macOS / Linux:

```bash
mkdir -p ~/.claude/skills
cp -r chart-type-chooser        ~/.claude/skills/
cp -r nature-figure-production  ~/.claude/skills/
```

Windows PowerShell:

```powershell
$skillsDir = Join-Path $HOME '.claude/skills'
New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null
Copy-Item -Recurse -Force -Path chart-type-chooser, nature-figure-production -Destination $skillsDir
```

### OpenAI Codex

macOS / Linux:

```bash
mkdir -p ~/.agents/skills
cp -r chart-type-chooser        ~/.agents/skills/
cp -r nature-figure-production  ~/.agents/skills/
```

Windows PowerShell:

```powershell
$skillsDir = Join-Path $HOME '.agents/skills'
New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null
Copy-Item -Recurse -Force -Path chart-type-chooser, nature-figure-production -Destination $skillsDir
```

Copy each complete skill directory, including `agents/`, `references/` and `assets/`. See the [official OpenAI documentation](https://developers.openai.com/codex/skills/) for Codex discovery paths and invocation. If a newly installed skill does not appear, restart the client and check again.

### Use and handoff

Ask normally in Claude Code or Codex, for example, "help me choose a chart for this data" or "prepare this figure for submission"; the client can select a matching skill. In Codex CLI / the IDE extension, you can also list skills with `/skills` or invoke them explicitly with `$`:

```text
$chart-type-chooser Profile data.csv, recommend chart types for regional differences, and explain the tradeoffs.
$nature-figure-production Use the agreed chart type and encoding plan to build a 1:1 composite figure, export PDF, SVG and PNG, audit dimensions/fonts, and visually inspect the layout.
```

Carry the agreed claim, data paths, filters, chart type and encoding plan into the production step. To continue in another Claude Code / Codex session, provide those decisions and the existing plotting scripts. Chord diagrams additionally need R and `circlize`; maps need `cartopy` / `geopandas`, and `.xlsx` input needs `openpyxl`.

For Codex contributions to this repository, the root [AGENTS.md](AGENTS.md) describes the layout, editing conventions and validation commands.

## 🗂️ Layout

```
nature-figure-craft/
│
├── chart-type-chooser/                 # skill 1: choosing
│   ├── SKILL.md
│   ├── agents/openai.yaml              # Codex display metadata and default prompt
│   ├── references/
│   │   ├── catalog.md                  # nine intents x ~70 chart types
│   │   ├── decision-rules.md           # structure gates, encoding-channel ranking, tie-breaks
│   │   └── antipatterns.md             # symptom -> cause -> prescription
│   └── assets/
│       └── profile_data.py             # data profile: column types, group sizes, open vs settled decisions
│
└── nature-figure-production/           # skill 2: drawing
    ├── SKILL.md
    ├── agents/openai.yaml              # Codex display metadata and default prompt
    ├── references/
    │   ├── spec.md                     # final-artwork spec (88/180 mm, landed type, vector, 50 MB)
    │   ├── style.md                    # typography, units, colour rules, colormap selection
    │   ├── palettes.md                 # palette gallery (below)
    │   ├── panels.md                   # panel recipe gallery (below)
    │   ├── composition.md              # ten multi-panel layout templates
    │   ├── quadrant.md                 # region plots: where dividers come from, naming, layers, legend
    │   ├── maps.md                     # map panels: layer stack, basemap presets, points vs polygons
    │   └── workflow.md                 # 1:1 composite pipeline, layout rules, visual QA + pre-submission checklist
    └── assets/
        ├── nature_style.py             # new_figure() / apply_style() / label_panels() / shared_legend()
        │                               #   / audit_figure() / save_all() + all palettes, palette_report()
        ├── nature_panels.py            # panel families: violin / forest / stack / fit / density / state bands / matrix
        ├── nature_map.py               # five map layers (drops straight into composite GridSpec): basemap / polygons / field / points / marginals
        ├── nature_quadrant.py          # region plots: thresholds / backgrounds / bubbles / insets / embedded legend
        └── nature_chord.R              # chord diagrams (circlize, cross-tool exception): opacity-encoded flow, vector export
```

Four of the assets carry their own 1:1 self-test on synthetic data — run them and you get demo figures:

```bash
python nature_style.py      # 1:1 double-column composite demo + PDF audit + palette report
python nature_panels.py     # demo_panels.png (eight panel families) / demo_panels_timeline.png
python nature_quadrant.py   # demo_quadrant.png (composite with embedded partition legend & zoom inset)
Rscript nature_chord.R      # demo_chord_ungrouped.* / _grouped.* / _legend.pdf
```

> `nature_map.py` has no self-test — it needs cartopy and real coordinates, and there is no meaningful synthetic example to build.

## 🎨 Palette gallery

`references/palettes.md` is a set of **copy-ready** colour schemes, each with the job it does and the reason it works, all exported as constants from `nature_style.py`:

| Kind | Constants | Where it goes |
|---|---|---|
| Diverging | `DIVERGING` (13-step), `DIVERGING_WARM`, `DIVERGING_GAP` | Signed quantities, anomalies, residuals, differences from a baseline |
| Sequential | `SEQ_BLUE` / `SEQ_GREEN` / `SEQ_RED` / `SEQ_TEAL` | One hue per physical quantity; teal reserved for the quiet second layer |
| Ordinal | `CLASSES6`, `SCENARIO` | Ranked categories, so the colour itself encodes rank |
| Qualitative | `NPG` / `AAAS` / `NEJM` / `JAMA` | Unranked categories — pick one set per paper |
| Semantic | Cost / technology / fleet example dicts | One physical quantity, one colour, fixed for the whole paper |
| 2 × 2 | `TWO_FACTOR` | Two crossed binary factors: hue carries one, lightness the other |
| Region | `REGION_FILL` / `REGION_MARK` | Quadrant backgrounds and the marks that sit on them, given as pairs |

Every scheme comes with measured CIE L\* values rather than "looks about right":

```python
from nature_style import DIVERGING, diverging_cmap, CLASSES6, palette_report

cmap = diverging_cmap()                          # neutral pinned to 0.5, not the default 0.583
palette_report(CLASSES6, ordered=True)           # names the steps that collide in greyscale
```

## 🧱 Panel recipe gallery

`references/panels.md` turns the panel types that keep recurring into **components**, each with the decision it turns on and the failure it prevents. Code lives in `nature_panels.py`:

| Recipe | Call | The decision that matters |
|---|---|---|
| Distributions | `violin_box()` | Whiskers redrawn at Tukey 1.5×IQR — the default extrema encode sample size, not spread |
| Coefficients | `forest()` | Pass interval **bounds**, not error distances; one row order shared across the grid |
| Compositions | `stacked_bars()` | Draw the total as its own mark — only the bottom segment shares a baseline |
| Grouped comparison | `grouped_bars()` | Dodge offsets centred on the tick; intervals, never asterisks |
| Fits | `fit_line()` | The band stops where the data stops; name CI-on-the-line vs prediction interval |
| Density | `density_field()` | Past ~5,000 points a scatter is a silhouette; it needs a colour bar |
| State timelines | `runs()` + `state_bands()` | Close the run still open at the end; one legend entry per regime |
| Matrices | `matrix_panel()` | Centre the colour scale; suppress numbers that will not fit |
| Sankey / alluvial | see §11 | Pin the node coordinates or the figure reshapes on every re-run |
| Small-multiple grids | `ragged_grid()` / `tidy_grid()` | With a ragged last row the test is `i + n_cols >= n` |

One command renders all eight families:

```bash
python nature_panels.py     # demo_panels.png + demo_panels_timeline.png
```

## 🧩 Using the style module alone

No skill install needed — just drop `nature_style.py` into your project:

```bash
cp nature-figure-production/assets/nature_style.py  your_project/figures/
cd your_project/figures && python nature_style.py     # self-test, writes demo figures
```

```python
from nature_style import (new_figure, clean_axes, shared_legend,
                          label_panels, save_all)

fig, spec = new_figure("double", height_mm=72)   # exact 180 x 72 mm 1:1 canvas
gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.14], width_ratios=[1.55, 1.0])
ax_a = fig.add_subplot(gs[0, 0])
ax_b = fig.add_subplot(gs[0, 1])
ax_leg = fig.add_subplot(gs[1, :])
...
clean_axes(ax_a); clean_axes(ax_b)
shared_legend(fig, ax=ax_leg, ncol=3)            # dedicated legend slot, zero overlap
label_panels(fig, [ax_a, ax_b])                  # physically aligned a, b across panels
save_all("fig1", fig, spec=spec)                 # writes pdf/ svg/ png/ + runs PDF audit
```

The load-bearing idea: **build 1:1 at the exact final printed width (88 or 180 mm) with one unified typography scale across the whole figure.** The default `journal` preset (7.0 pt annotations, 6.5 pt axes/ticks/legends, 8.5 pt bold panel letters) lands strictly inside Nature's 5–7 pt artwork guide; `save_all()` disables blind `bbox_inches='tight'` width drift by default and runs `audit_figure()` to verify the exported PDF `/MediaBox` width, font bounds, and cross-panel typographic uniformity.

## 💡 The short version

**On appearance**
> Pin the hard spec first → push everything unimportant into grey → spend saturation on one or two things → delete freely (titles, frames, gridlines, legend boxes, repeated axis labels) → then go back and *add*: reference lines, units, n, colour bars, map layers. A figure has two failure modes, cluttered and bare, and only the first one is visible to a checklist.

**On choosing**
> Write down the one sentence the figure should make a reader remember. If you cannot write it, do not draw the figure.

## 🤝 Contributing

Bug reports, rule proposals and pull requests are welcome; [CONTRIBUTING.md](CONTRIBUTING.md) covers what makes each one actionable. Every push runs [CI](https://github.com/Alto-R/nature-figure-craft/actions/workflows/ci.yml): the self-tests on Linux, Windows and macOS (Python 3.9 and 3.13), and the chord diagram in R with a check that every font in its PDF is embedded. To run the same suite locally:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

## 📄 License

- **Code** — the Python and R modules, tests and workflows — is under the [MIT License](LICENSE).
- **Documentation and skill content** — `SKILL.md`, `references/`, the READMEs — is under [CC BY 4.0](LICENSE-docs). Code samples inside the documentation may also be used under MIT.

Up to v0.1.0 the whole repository was CC BY 4.0. From v0.2.0 the code is MIT, since Creative Commons advises against using its licenses for software.

---

<div align="center">
<sub>Specifications come from journals' published artwork guidelines; the judgement calls are mine and represent no journal's official position.</sub>
</div>
