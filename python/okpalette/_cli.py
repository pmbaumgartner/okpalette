from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, NoReturn, cast

from . import create_palette, extend_palette
from ._format import Palette
from ._types import BackgroundContrast, ColorblindMode, ColorFormat, ColorLike
from .skill_installer import AgentName, install_skill

_COLOR_FORMATS = ("hex", "rgb", "rgb01")
_BACKGROUND_CONTRASTS = ("normal", "wcag", "high")
_COLORBLIND_MODES = ("protan", "deutan", "tritan", "red-green", "daltonism", "all")
_AGENTS = ("codex", "claude")


@dataclass(frozen=True)
class _PaletteCliOptions:
    format: ColorFormat
    seed_colors: Sequence[ColorLike]
    avoid_colors: Sequence[ColorLike] | None
    background: Sequence[ColorLike] | None
    background_contrast: BackgroundContrast | None
    colorblind_mode: ColorblindMode | None


class _ParserExit(Exception):
    def __init__(self, status: int) -> None:
        self.status = status


class _ArgumentError(Exception):
    def __init__(self, parser: argparse.ArgumentParser, message: str) -> None:
        self.parser = parser
        super().__init__(message)


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise _ArgumentError(self, message)

    def exit(self, status: int = 0, message: str | None = None) -> NoReturn:
        if message:
            stream = sys.stderr if status else sys.stdout
            print(message, file=stream, end="")
        raise _ParserExit(status)


def build_parser() -> argparse.ArgumentParser:
    parser = _ArgumentParser(
        prog="okpalette",
        description="Generate deterministic color palettes for categorical data.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples\n"
            "  okpalette create 8\n"
            "  okpalette extend --help\n\n"
            "With uv\n"
            "  Run once         uvx okpalette create --help\n"
            "  Install the CLI  uv tool install okpalette\n"
            "  Project version  uv run okpalette create 8"
        ),
    )
    subparsers = parser.add_subparsers(
        title="commands",
        metavar="COMMAND",
        dest="command",
        required=True,
        parser_class=_ArgumentParser,
    )

    create = subparsers.add_parser(
        "create",
        help="Generate a new palette as JSON.",
        description="Generate SIZE colors and print the palette as JSON.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples\n"
            "  okpalette create 8\n"
            '  okpalette create 6 --background "#fff" --background-contrast wcag'
        ),
    )
    create.add_argument(
        "size", type=int, metavar="SIZE", help="Number of colors. Use 0 for an empty palette."
    )
    _add_common_palette_options(create)
    create.set_defaults(func=_create_command)

    extend = subparsers.add_parser(
        "extend",
        help="Add colors to an existing palette and print JSON.",
        description="Extend the palette and print JSON with existing colors first, in order.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Keep two colors and add three\n"
            '  okpalette extend 5 --color "#0057b8" --color "#ffd700"'
        ),
    )
    extend.add_argument(
        "target_size",
        type=int,
        metavar="TARGET_SIZE",
        help="Final size, including existing colors.",
    )
    extend.add_argument(
        "--color",
        dest="colors",
        action="append",
        required=True,
        metavar="HEX",
        help="Repeat for each existing color.",
    )
    extend.add_argument(
        "--generated-only",
        action="store_true",
        help="Print only the new colors.",
    )
    _add_common_palette_options(extend)
    extend.set_defaults(func=_extend_command)

    install = subparsers.add_parser(
        "install-skill",
        help="Install the skill for Codex or Claude Code.",
        description="Install the okpalette skill and print its path.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Preview the destination\n  okpalette install-skill --agent codex --dry-run",
    )
    install.add_argument(
        "--agent",
        choices=_AGENTS,
        required=True,
        help="Codex ($CODEX_HOME or ~/.codex) or Claude Code (~/.claude).",
    )
    install.add_argument("--overwrite", action="store_true", help="Replace an existing skill.")
    install.add_argument(
        "--dry-run", action="store_true", help="Print the path without writing files."
    )
    install.set_defaults(func=_install_skill_command)

    return parser


def _add_common_palette_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--format",
        choices=_COLOR_FORMATS,
        default="hex",
        help="hex strings (default), rgb integer arrays (0 to 255) or rgb01 float arrays (0 to 1).",
    )
    parser.add_argument(
        "--colorblind-mode",
        choices=_COLORBLIND_MODES,
        metavar="MODE",
        help=(
            "Optimize for protan, deutan, tritan or all three simulations ('all'). "
            "Use red-green (alias daltonism) for protan and deutan. Off by default."
        ),
    )
    colors = parser.add_argument_group(
        "color inputs",
        'Use 3 or 6 hex digits with optional #. Quote "#fff" in a shell.',
    )
    colors.add_argument(
        "--seed-color",
        dest="seed_colors",
        action="append",
        metavar="HEX",
        help=(
            "Exclude this seed and favor distant colors. "
            "Seeds must pass any WCAG check. Repeatable."
        ),
    )
    colors.add_argument(
        "--avoid-color",
        dest="avoid_colors",
        action="append",
        metavar="HEX",
        help="Like --seed-color, but skip the WCAG check for this color. Repeatable.",
    )
    colors.add_argument(
        "--background",
        dest="background",
        action="append",
        metavar="HEX",
        help="Requires --background-contrast. Repeatable.",
    )
    colors.add_argument(
        "--background-contrast",
        choices=_BACKGROUND_CONTRASTS,
        metavar="MODE",
        help=(
            "Requires --background. Use wcag (alias high) for at least 3:1 contrast "
            "on each background or normal for weighted OKLab distance."
        ),
    )


def _palette_options(args: argparse.Namespace) -> _PaletteCliOptions:
    return _PaletteCliOptions(
        format=cast(ColorFormat, args.format),
        seed_colors=cast(Sequence[ColorLike], args.seed_colors or ()),
        avoid_colors=cast(Sequence[ColorLike] | None, args.avoid_colors),
        background=cast(Sequence[ColorLike] | None, args.background),
        background_contrast=cast(BackgroundContrast | None, args.background_contrast),
        colorblind_mode=cast(ColorblindMode | None, args.colorblind_mode),
    )


def _create_command(args: argparse.Namespace) -> int:
    options = _palette_options(args)
    colors = create_palette(
        cast(int, args.size),
        seed_colors=options.seed_colors,
        avoid_colors=options.avoid_colors,
        background=options.background,
        background_contrast=options.background_contrast,
        colorblind_mode=options.colorblind_mode,
        format=options.format,
    )
    _write_palette(colors, options.format)
    return 0


def _extend_command(args: argparse.Namespace) -> int:
    options = _palette_options(args)
    include_existing = not cast(bool, args.generated_only)
    existing_colors = cast(Sequence[ColorLike], args.colors)
    colors = extend_palette(
        existing_colors,
        cast(int, args.target_size),
        include_existing=include_existing,
        seed_colors=options.seed_colors,
        avoid_colors=options.avoid_colors,
        background=options.background,
        background_contrast=options.background_contrast,
        colorblind_mode=options.colorblind_mode,
        format=options.format,
    )
    _write_palette(colors, options.format)
    return 0


def _install_skill_command(args: argparse.Namespace) -> int:
    agent = cast(AgentName, args.agent)
    result = install_skill(
        agent,
        overwrite=cast(bool, args.overwrite),
        dry_run=cast(bool, args.dry_run),
    )
    action = "Would install" if result.dry_run else "Installed"
    print(f"{action} {agent} skill: {result.path}")
    return 0


def _write_palette(colors: Palette, output_format: ColorFormat) -> None:
    json.dump(
        {"colors": colors, "format": output_format},
        sys.stdout,
        separators=(",", ":"),
    )
    print()


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    tokens = list(sys.argv[1:] if argv is None else argv)
    try:
        args = parser.parse_args(tokens)
        command = cast(Any, args).func
        return int(command(args))
    except _ArgumentError as error:
        print(error.parser.format_usage(), file=sys.stderr, end="")
        print(f"error: {error}", file=sys.stderr)
        print(f"Run '{error.parser.prog} --help' for examples.", file=sys.stderr)
        return 2
    except _ParserExit as exit_error:
        return exit_error.status
    except (ImportError, OSError, OverflowError, TypeError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
