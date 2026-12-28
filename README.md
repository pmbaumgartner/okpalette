# okpalette

[![PyPI](https://img.shields.io/pypi/v/okpalette)](https://pypi.org/project/okpalette/)
[![Python](https://img.shields.io/pypi/pyversions/okpalette)](https://pypi.org/project/okpalette/)
[![crates.io](https://img.shields.io/crates/v/okpalette)](https://crates.io/crates/okpalette)
[![docs.rs](https://img.shields.io/docsrs/okpalette)](https://docs.rs/okpalette)
[![CI](https://github.com/pmbaumgartner/okpalette/actions/workflows/ci.yml/badge.svg)](https://github.com/pmbaumgartner/okpalette/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/pmbaumgartner/okpalette/blob/main/LICENSE)

Fast, deterministic categorical color palettes for Python, Rust, and the command line.

![Twelve default okpalette colors](https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-default.png)

A **categorical palette** gives distinct colors to groups with no inherent order.
Plotting libraries also call these **qualitative palettes**. Use `okpalette` for
stable colors in plots, dashboards, or reports.

## Why okpalette?

- **Flexible palette size.** Go beyond fixed palettes like `tab10` or `tab20`. Choose any size up to the number of available candidate colors.
- **Deterministic.** The same inputs always produce the same colors, so charts stay consistent across runs and machines.
- **Stable extension.** Grow a palette or extend your brand colors without changing the colors you already use.
- **Position-aware color assignment.** Give nearby groups of points colors that are easier to tell apart.
- **Constraints.** Control lightness, chroma, and hue; keep colors separated from a background; optimize under colorblind simulations.
- **Lightweight.** No required Python dependencies. The core is written in Rust and is also available as a Rust crate.

See the [gallery](#gallery) for what each option produces.

**When not to use it:** `okpalette` is for categorical data. For ordered or
continuous values, use a sequential or diverging colormap instead. Beyond
roughly 20–30 categories, no palette stays easy to tell apart; consider grouping
categories or labeling them directly.

## Install

| Use | Install | CLI help |
| --- | --- | --- |
| [Run once](https://docs.astral.sh/uv/guides/tools/) | None | `uvx okpalette --help` |
| [CLI across projects](https://docs.astral.sh/uv/concepts/tools/) | `uv tool install okpalette` | `okpalette --help` |
| [Python library and CLI in a uv project](https://docs.astral.sh/uv/guides/projects/) | `uv add okpalette` | `uv run okpalette --help` |
| Active Python environment | `pip install okpalette` | `okpalette --help` |

`uvx` is shorthand for `uv tool run`. If uv warns about `PATH` after installing
the CLI, run `uv tool update-shell` and open a new terminal.

For Rust, run `cargo add okpalette`.

## Quickstart

Create colors for categories:

```python
from okpalette import create_palette

colors = create_palette(8)
# ["#000058", "#90ff00", "#ff38ff", ...]
```

Extend colors you already have:

```python
from okpalette import extend_palette

colors = extend_palette(["#0057b8", "#ffd700"], 8)
# ["#0057b8", "#ffd700", "#ff0070", ...]
```

Give nearby labels more distinct colors:

```python
from okpalette import create_label_palette

positions = [(0.0, 0.0), (0.2, 0.0), (5.0, 0.0), (5.2, 0.0)]
labels = ["control", "treated", "control", "outlier"]

colors = create_label_palette(positions, labels)
# {"control": "#90ff00", "treated": "#000058", "outlier": "#ff38ff"}
```

Generate eight colors with `uvx`.

```bash
uvx okpalette create 8
# {"colors":["#000058","#90ff00","#ff38ff","#886800","#1058ff","#88c8ff","#800078","#ffa038"],"format":"hex"}
```

## Gallery

Each palette preview below shows 12 color swatches. The options are explained in
[Extend Colors](#extend-colors), [Tune Appearance](#tune-appearance), and
[Map Labels To Colors](#map-labels-to-colors).

**Default:** `create_palette(12)`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-default.png" alt="Default palette preview" width="600">

**Extend brand colors (the first two are kept):** `extend_palette(["#0057b8", "#ffd700"], 12)`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-extend.png" alt="Palette preview with two existing brand colors followed by ten new colors" width="600">

**High contrast against a dark background:** `create_palette(12, background="#1e1e1e", background_contrast="wcag")`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-background.png" alt="Palette preview on a dark background with at least 3:1 contrast" width="600">

**Red-green colorblind-aware:** `create_palette(12, colorblind_mode="red-green")`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-red-green.png" alt="Palette preview optimized for red-green color vision deficiencies" width="600">

**Muted:** `create_palette(12, chroma=(0.02, 0.12))`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-muted.png" alt="Muted palette preview" width="600">

**Higher minimum chroma:** `create_palette(12, chroma=(0.10, None))`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-bright.png" alt="Palette preview with higher minimum chroma" width="600">

**Mid lightness:** `create_palette(12, lightness=(0.30, 0.80))`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-mid-lightness.png" alt="Palette preview with mid-range lightness" width="600">

**Warm hues:** `create_palette(12, hue=(330, 100))`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-warm.png" alt="Warm palette preview" width="600">

**Cool hues:** `create_palette(12, hue=(150, 280))`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-cool.png" alt="Cool palette preview" width="600">

**Coarse grid (faster search):** `create_palette(12, grid_size="coarse")`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-coarse.png" alt="Palette preview from a coarse RGB grid" width="600">

**Fine grid (wider search):** `create_palette(12, grid_size="fine")`

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/palette-fine.png" alt="Palette preview from a fine RGB grid" width="600">

**Position-aware labels:** `create_label_palette(positions, labels)`, compared with a colormap sampled in label order

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/label-palette-comparison.png" alt="Ten overlapping groups colored with Turbo in label order and with create_label_palette" width="600">

## Use With Plotting Libraries

`okpalette` has no required Matplotlib, Altair, or Plotly dependency. The
default output is a list of lowercase hex strings, which all three libraries
accept directly. Use `format="rgb01"` for Matplotlib APIs that specifically
expect normalized sRGB tuples.

Matplotlib color cycles and colormaps:

```python
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from okpalette import create_palette

colors = create_palette(6)

fig, ax = plt.subplots()
ax.set_prop_cycle(color=colors)
ax.plot(x, y1)
ax.plot(x, y2)

cmap = ListedColormap(create_palette(12), name="okpalette")
ax.scatter(x, y, c=values, cmap=cmap)
```

Altair categorical scales and raw color columns:

```python
import altair as alt
from okpalette import create_palette

categories = ["control", "treated", "outlier"]
colors = create_palette(len(categories))

chart = alt.Chart(data).mark_point().encode(
    x="x:Q",
    y="y:Q",
    color=alt.Color(
        "group:N",
        scale=alt.Scale(domain=categories, range=colors),
    ),
)

# When a dataframe column already contains okpalette hex strings:
chart = alt.Chart(data).mark_point().encode(
    x="x:Q",
    y="y:Q",
    color=alt.Color("color:N", scale=None),
)
```

Plotly Express discrete sequences and maps:

```python
import plotly.express as px
from okpalette import create_palette

categories = ["control", "treated", "outlier"]
colors = create_palette(len(categories))
color_map = dict(zip(categories, colors))

fig = px.scatter(
    data,
    x="x",
    y="y",
    color="group",
    color_discrete_map=color_map,
)
```

## Extend Colors

Use `extend_palette()` when you already have brand colors or a small palette.
Existing colors are kept as-is, and new colors are chosen to be distinct from
them.

```python
from okpalette import extend_palette

brand = ["#0057b8", "#ffd700"]
colors = extend_palette(brand, 12)

assert colors[:2] == ["#0057b8", "#ffd700"]
assert len(colors) == 12
```

Use existing colors as anchors without returning them:

```python
new_colors = extend_palette(brand, 10, include_existing=False)
```

Here `target_size=10` still describes the final palette size, so `new_colors`
contains eight generated colors when `brand` contains two colors.

## Map Labels To Colors

Use `create_label_palette()` for position-aware color assignment. The generator
selects a set of colors, then uses point positions to decide which label gets
each color. It favors greater color differences between nearby groups.

<img src="https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/label-palette-comparison.png" alt="Ten overlapping groups colored with Turbo in label order and with create_label_palette" width="600">

Each point above has a category label. All points with the same label share a
color. Sampling a colormap such as Turbo in label order (top) gives
neighboring groups nearly the same color, so they blur together.
`create_label_palette()` (bottom) assigns colors so overlapping groups stay
distinct. For a larger example,
see the [word scatterplot](https://raw.githubusercontent.com/pmbaumgartner/okpalette/main/examples/output/okpalette-word-scatter.png).

```python
from okpalette import create_label_palette

positions = [(0.0, 0.0), (0.2, 0.0), (5.0, 0.0), (5.2, 0.0)]
labels = ["control", "treated", "control", "outlier"]

colors = create_label_palette(positions, labels)
# {"control": "#90ff00", "treated": "#000058", "outlier": "#ff38ff"}
```

`positions` may be 1D scalars or 1D, 2D, or 3D coordinate rows, as lists,
tuples, NumPy arrays, or similar array-likes. Coordinates must be finite, and
`positions` and `labels` must have the same length. Labels may be strings,
integers, tuples, or other hashable Python objects. Python gives each distinct
label an integer ID in first-seen order. The returned dict keeps the original
labels as keys in that order.

Two options control how positions influence the assignment.

- With `neighbors=8`, each sampled point contributes up to eight neighbors.
  These are the nearest points with other labels. Several can belong to the same group.
- `max_points=50_000` limits the points used to find neighbors. Above that
  limit, the generator samples deterministically by label. It reserves one
  slot per label and divides extra slots in proportion to the points left in
  each group. It picks evenly spaced indices in each group's input order.
  Use `max_points=None` for all points.

Keep specific label colors fixed:

```python
colors = create_label_palette(
    positions,
    labels,
    fixed_colors={"control": "#0057b8"},
)
```

For pandas, polars, and other dataframe-like objects, read position and label
columns by duck typing (no dataframe dependency is required):

```python
from okpalette import create_label_palette_from_columns

colors = create_label_palette_from_columns(
    data,
    positions=["x", "y"],
    label="cluster",
)
```

## Tune Appearance

### Seed Colors And Colors To Avoid

Seed colors (`seed_colors`) and colors to avoid (`avoid_colors`) are **distance
anchors**. The generator favors new colors far from these anchors and excludes
exact matches. Neither option adds colors to the result.

Use seeds for colors that must also pass the WCAG background check when it is
enabled. Use `avoid_colors` for colors that can skip that check. To keep a
color in the result, [extend a palette](#extend-colors) or assign it to a
label with `fixed_colors`.

### Background Contrast

By default, palettes are generated without a background constraint. Pass both
`background` and `background_contrast` to check one or more backgrounds.

- `"wcag"` (alias `"high"`) requires a WCAG 2.2 non-text contrast ratio of at
  least `3:1` against every supplied background. It uses relative luminance
  and checks generated colors, seeds, existing colors and fixed label colors.
- `"normal"` filters candidate colors by weighted OKLab distance from every
  background, including any selected color vision deficiency simulations.

The background check alone cannot establish WCAG compliance for a whole
chart. Other adjacent colors, such as two touching bars, can also matter.

```python
colors = create_palette(
    32,
    background="#ffffff",
    background_contrast="normal",
)
```

Avoid other colors:

```python
colors = create_palette(
    16,
    avoid_colors=["#000000"],
    background=["#ffffff", "#f2f2f2"],
    background_contrast="wcag",
)
```

### Colorblind-Aware Generation

Opt into colorblind-aware generation when pairwise palette separability should
be tested under selected color vision deficiency simulations:

```python
colors = create_palette(12, colorblind_mode="all")
```

`colorblind_mode` may be `None`, `"protan"`, `"deutan"`, `"tritan"`,
`"red-green"`, or `"all"`. The `"red-green"` mode optimizes against protan and
deutan simulations without including tritan; `"daltonism"` is accepted as a
compatibility alias, but `"red-green"` is the preferred spelling. The feature
uses Machado, Oliveira, and Fernandes 2009 severity-`1.0` matrices on linear
sRGB and optimizes the worst-case OKLab distance across ordinary vision and the
selected simulations. It does not make a palette universally accessible or
colorblind-safe. With `background_contrast="wcag"` (alias `"high"`), the
contrast check uses the original sRGB colors and backgrounds.

### Lightness, Chroma, And Hue

```python
muted = create_palette(12, chroma=(0.02, 0.12))
higher_chroma = create_palette(12, chroma=(0.10, None))
mid_lightness = create_palette(12, lightness=(0.30, 0.80))

warm = create_palette(10, hue=(330, 100))
cool = create_palette(10, hue=(150, 280))
```

`lightness` is OKLab `L` in `0..1`. `chroma` limits how far a color lies from
gray in OKLCH. Use `None` to leave a bound open. `hue` is the OKLCH angle in
degrees from 0 to 360. A range can wrap around zero.

The weights control how the generator compares two colors. For differences
`dL`, `da` and `db` along the OKLab axes, the squared distance is
`lightness_weight * dL² + chroma_weight * (da² + db²)`.
Since `chroma_weight` applies to the a and b axes, it also weights hue
differences between colors of equal chroma.

### Grid Size

`grid_size` accepts a resolution preset or an integer step from 1 to 255 for
each RGB channel. Smaller steps generally give more candidates. Each channel
always includes 0 and 255, so a step of 250 gives three values (0, 250, 255)
and 27 possible colors before filtering.

```python
quick = create_palette(24, grid_size="coarse")  # step 16
default = create_palette(24, grid_size="medium")  # step 8
fine = create_palette(24, grid_size="fine")  # step 4
custom = create_palette(24, grid_size=12)
```

If constraints leave too few candidates, `okpalette` raises `ValueError` with a hint
to relax `lightness`, `chroma`, `hue`, or `grid_size`.

## Output Formats

Use `rgb` for 8-bit sRGB tuples (integers from 0 to 255) or `rgb01` for
normalized sRGB tuples (floats from 0 to 1). Normalization divides each
channel by 255 and keeps the sRGB encoding.

```python
rgb = create_palette(5, format="rgb")
# [(0, 0, 88), (144, 255, 0), ...]

rgb01 = create_palette(5, format="rgb01")
# [(0.0, 0.0, 0.34509803921568627), ...]
```

## Preview And Save

```python
from okpalette import create_palette, save_palette, view_palette

colors = create_palette(12)

view_palette(colors)
save_palette(colors, "palette.svg")
save_palette(colors, "palette.png")
```

`view_palette()` works in notebooks through `_repr_svg_()` and `_repr_png_()`.

For raw preview bytes:

```python
from okpalette import palette_png, palette_svg

svg = palette_svg(colors)
png = palette_png(colors)
```

## CLI

Use `okpalette --help` to list commands or `okpalette extend --help` for
command examples. Prefix either with `uvx` or `uv run` as shown [above](#install).

```bash
okpalette create 3
# {"colors":["#000058","#90ff00","#ff38ff"],"format":"hex"}
okpalette create 6 --background "#fff" --background-contrast wcag
okpalette extend 5 --color "#0057b8" --color "#ffd700"
```

- `create SIZE` generates a new palette.
- `extend TARGET_SIZE` counts existing colors toward the total. The example
  keeps two colors and adds three. Add `--generated-only` to print just the three.
- `install-skill` copies the [agent skill](#agent-skill) for Codex or Claude Code.

Quote colors that start with `#`. Both palette commands print JSON. Use
`--format rgb` for integer arrays (0–255) or `--format rgb01` for floats (0–1).
Errors go to stderr and leave stdout empty.

## Rust API

Rust crates can use the generator directly without depending on Python:

```toml
[dependencies]
okpalette = "1.1"
```

The one-shot functions use the same defaults as the Python API and CLI:

```rust
use okpalette::{extend_palette, generate_palette, Rgb8};

let colors = generate_palette(8).unwrap();
let brand = [
    "#0057b8".parse::<Rgb8>().unwrap(),
    "#ffd700".parse().unwrap(),
];
let extended = extend_palette(&brand, 8).unwrap();
```

Use `PaletteGenerator` for reusable, typed configuration:

```rust
use okpalette::{
    BackgroundContrast, CandidateConstraints, ChromaRange, ColorblindMode,
    DistanceWeights, GridSize, LightnessRange, PaletteGenerator, Rgb8,
};

let generator = PaletteGenerator::new()
    .grid_size(GridSize::Fine)
    .constraints(
        CandidateConstraints::new()
            .with_lightness(LightnessRange::new(0.2, 0.9).unwrap())
            .with_chroma(ChromaRange::new(Some(0.04), None).unwrap()),
    )
    .distance_weights(DistanceWeights::new(0.8, 1.2).unwrap())
    .backgrounds(
        [Rgb8::new(255, 255, 255)],
        BackgroundContrast::Normal,
    )
    .unwrap()
    .colorblind_mode(ColorblindMode::All);

let colors = generator.generate(12).unwrap();
// Generate 10 additional colors using the first two as distance anchors.
let new_colors = generator.generate_extension(&colors[..2], 10).unwrap();
```

`LabelPaletteRequest` supports position-aware color assignment. Typed colors,
constraints, parsing, and SVG/PNG rendering are also available from the crate
root; candidate search and label-assignment internals remain private. See the
full API on [docs.rs](https://docs.rs/okpalette).

## Agent Skill

```bash
okpalette install-skill --agent codex
okpalette install-skill --agent claude
```

Use `--dry-run` to preview the path or `--overwrite` to replace an existing
skill. Codex uses `$CODEX_HOME` (default `~/.codex`). Claude Code uses `~/.claude`.

## Python API Reference

```python
create_palette(
    palette_size,
    *,
    seed_colors=(),
    avoid_colors=None,
    background=None,
    background_contrast=None,
    lightness=(0.20, 0.90),
    chroma=(0.04, None),
    hue=None,
    grid_size="medium",
    lightness_weight=1.0,
    chroma_weight=1.0,
    colorblind_mode=None,
    format="hex",
)
```

```python
extend_palette(
    colors,
    target_size,
    *,
    include_existing=True,
    seed_colors=(),
    avoid_colors=None,
    background=None,
    background_contrast=None,
    lightness=(0.20, 0.90),
    chroma=(0.04, None),
    hue=None,
    grid_size="medium",
    lightness_weight=1.0,
    chroma_weight=1.0,
    colorblind_mode=None,
    format="hex",
)
```

```python
create_label_palette(
    positions,
    labels,
    *,
    fixed_colors=None,
    seed_colors=(),
    avoid_colors=None,
    background=None,
    background_contrast=None,
    lightness=(0.20, 0.90),
    chroma=(0.04, None),
    hue=None,
    grid_size="medium",
    lightness_weight=1.0,
    chroma_weight=1.0,
    colorblind_mode=None,
    neighbors=8,
    max_points=50_000,
    format="hex",
)
```

```python
create_label_palette_from_columns(data, *, positions, label, **create_label_palette_options)
```

```python
view_palette(palette, *, width=1246, height=154)
palette_svg(palette, *, width=1246, height=154)
palette_png(palette, *, width=1246, height=154)
save_palette(palette, path, *, width=1246, height=154)
```

## How It Works

`okpalette` uses **farthest point sampling**, a greedy Glasbey-style algorithm.
Seed colors, colors to avoid and backgrounds all serve as distance anchors.
For each candidate, the generator finds the distance to the nearest anchor or
previously selected color. It picks the candidate with the largest such
distance. Without anchors, the first pick is the first eligible grid color.

Distances are measured in OKLab. Lightness, chroma, and hue constraints are
applied through OKLab and OKLCH before colors are selected.

When `colorblind_mode` is enabled, candidate distances are scored as the minimum
of ordinary OKLab distance and the OKLab distance after each selected Machado
2009 severity-`1.0` simulation. This is a generation objective for palettes
tested under selected CVD simulations, not an accessibility certification.

For label palettes, `okpalette` builds a graph linking labels whose points
are neighbors. Close, frequent neighbors give a pair of labels more weight.
The graph guides assignment of the selected colors. Fixed colors stay with
their labels and serve as distance anchors when selecting the other colors.

The result is deterministic, fast, and stable when extending a palette. It is
not a global optimizer.

## Python And Wheels

`okpalette` supports Python 3.12 and newer. Prebuilt wheels use the Python
`cp312-abi3` stable ABI and are built for Linux `x86_64` and `aarch64`
manylinux2014, macOS `aarch64`, and Windows `x64`.

Other platforms install from the source distribution when a wheel is not
available, which requires Rust and the normal Python build toolchain. Intel
macOS, musllinux, Windows ARM64, and other secondary targets are not prebuilt
wheel targets.

## References

These references describe the methods and standards that inform `okpalette`.
They do not make generated palettes WCAG-compliant, colorblind-safe, or globally
optimal.

- Glasbey-style categorical palette generation:
  [lmcinnes/glasbey](https://github.com/lmcinnes/glasbey) and the
  [Colorcet categorical guide](https://colorcet.holoviz.org/user_guide/Categorical.html).
- OKLab and OKLCH:
  [A perceptual color space for image processing](https://bottosson.github.io/posts/oklab/)
  and
  [MDN OKLCH documentation](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/color_value/oklch).
- WCAG 2.2 contrast:
  [WCAG 2.2](https://www.w3.org/TR/WCAG22/),
  [Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html),
  and
  [relative luminance](https://www.w3.org/TR/WCAG22/#dfn-relative-luminance).
- Color vision deficiency simulation:
  [Machado, Oliveira, and Fernandes 2009](https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/Machado_Oliveira_Fernandes_CVD_Vis2009_final.pdf)
  and the
  [CVD simulation project page](https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html).

## Development

The extension module is built with [maturin](https://www.maturin.rs/). Before
sending changes, run:

```bash
cargo fmt
cargo clippy --all-targets --all-features -- -D warnings
cargo test
uv run --extra dev ruff check .
uv run --extra dev ty check
```

README images are regenerated with:

```bash
uv run --extra dev python examples/readme_images.py
uv run --extra dev python examples/okpalette_word_scatter.py
```

See the [changelog](https://github.com/pmbaumgartner/okpalette/blob/main/CHANGELOG.md)
for release history. `okpalette` is released under the
[MIT License](https://github.com/pmbaumgartner/okpalette/blob/main/LICENSE).
