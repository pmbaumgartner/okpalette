# Changelog

All notable changes to this project are documented here.

## Unreleased

## 1.1.2 - 2026-12-28

### Changed

- CLI help now explains each command and flag with examples. Usage errors
  point to the relevant help.
- The README covers `uvx`, `uv tool install`, and `uv run`, with a gallery
  of palette examples.

### Fixed

- The CLI now reports a short error when a requested palette size exceeds the
  native integer range.

## 1.1.1 - 2026-10-05

### Changed

- Centralized extension target-size handling in Rust while preserving Python
  and CLI output, including generated-only palettes.
- Unified internal constrained generation and selection for ordinary and
  label-aware palettes without changing the public APIs.
- Strengthened tests for RGB conversion, chroma bounds, extension semantics,
  and shared generation behavior.

## 1.1.0 - 2026-07-31

### Added

- A typed Rust API for palette generation, extension, label-aware assignment,
  color constraints, colorblind simulation, parsing, and rendering.
- crates.io package metadata and Rust 1.90 minimum-version verification.

### Changed

- The PyO3 bridge is optional behind the `python` Cargo feature.
- Python now configures a typed native generator instead of duplicating a long
  positional extension-function contract.
- Rust distance weights and candidate ranges are validated when constructed.
- `extend_palette()` accepts extra seed anchors without returning them.
- `target_size` now consistently means final palette size when Python or the CLI
  returns generated colors only.
- Python accepts all integer RGB triples as 8-bit RGB colors and accepts zero as
  an empty palette size, matching Rust.
- Rust exposes `OkPaletteError` as the preferred error name, validates custom
  grid steps at construction, and rejects empty background lists immediately.
