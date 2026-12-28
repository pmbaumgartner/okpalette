from __future__ import annotations

import json
import tomllib
from functools import partial
from pathlib import Path
from typing import Any

import pytest

from conftest import HEX_COLOR_RE
from okpalette import _cli, create_palette
from okpalette.skill_installer import load_packaged_skill


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        (
            [],
            (
                "create",
                "extend",
                "install-skill",
                "uvx okpalette create --help",
                "uv tool install okpalette",
                "uv run okpalette create 8",
            ),
        ),
        (["create"], ("Number of colors", "empty palette", "okpalette create 8")),
        (
            ["extend"],
            ("Final size, including existing colors", "--generated-only", "okpalette extend 5"),
        ),
        (
            ["install-skill"],
            ("Codex", "Claude Code", "Replace", "without writing", "--agent codex --dry-run"),
        ),
    ],
)
def test_help_describes_commands_and_examples(
    command: list[str], expected: tuple[str, ...], capsys: pytest.CaptureFixture[str]
) -> None:
    assert _cli.main([*command, "--help"]) == 0

    captured = capsys.readouterr()
    assert captured.err == ""
    help_text = " ".join(captured.out.split())
    assert "usage:" in help_text
    for phrase in expected:
        assert phrase in help_text


@pytest.mark.parametrize("command", [[], ["create"], ["extend"], ["install-skill"]])
def test_missing_arguments_point_to_help(
    command: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    assert _cli.main(command) == 2

    captured = capsys.readouterr()
    assert captured.out == ""
    assert " ".join(["okpalette", *command, "--help"]) in captured.err


@pytest.mark.parametrize("command", ["create", "extend"])
def test_palette_help_explains_inputs_and_output(
    command: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _cli.main([command, "--help"]) == 0

    # argparse can wrap a hyphenated flag or value in a narrow terminal.
    help_text = " ".join(capsys.readouterr().out.split()).replace("- ", "-")
    assert "JSON" in help_text
    assert "3 or 6 hex digits" in help_text
    assert "hex strings (default)" in help_text
    assert "0 to 255" in help_text
    assert "0 to 1" in help_text
    assert "Requires --background-contrast" in help_text
    assert "3:1" in help_text
    assert "red-green (alias daltonism)" in help_text


def test_create_outputs_json_hex_palette(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = _cli.main(["create", "3"])

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 0
    assert captured.err == ""
    assert payload["format"] == "hex"
    assert len(payload["colors"]) == 3
    assert all(HEX_COLOR_RE.fullmatch(color) for color in payload["colors"])


@pytest.mark.parametrize("output_format", ["rgb", "rgb01"])
def test_create_serializes_tuple_formats_as_json_arrays(
    output_format: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = _cli.main(["create", "2", "--format", output_format])

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 0
    assert payload["format"] == output_format
    assert all(isinstance(color, list) and len(color) == 3 for color in payload["colors"])


def test_create_accepts_common_palette_options(capsys: pytest.CaptureFixture[str]) -> None:
    generate = partial(
        create_palette,
        seed_colors=["#ff0000"],
        background="#ffffff",
        background_contrast="normal",
        colorblind_mode="red-green",
    )
    excluded = generate(1)[0]
    exit_code = _cli.main(
        [
            "create",
            "3",
            "--seed-color",
            "#ff0000",
            "--avoid-color",
            excluded,
            "--background",
            "#ffffff",
            "--background-contrast",
            "normal",
            "--colorblind-mode",
            "red-green",
        ]
    )

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 0
    assert captured.err == ""
    assert len(payload["colors"]) == 3
    assert excluded not in payload["colors"]
    assert payload["colors"] == generate(3, avoid_colors=[excluded])


def test_create_accepts_daltonism_alias(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = _cli.main(["create", "3", "--colorblind-mode", "daltonism"])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.err == ""
    assert json.loads(captured.out)["colors"] == create_palette(3, colorblind_mode="red-green")


def test_extend_outputs_json_and_preserves_existing_colors(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = _cli.main(["extend", "4", "--color", "#ff0000", "--color", "#00ff00"])

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 0
    assert payload["format"] == "hex"
    assert len(payload["colors"]) == 4
    assert payload["colors"][:2] == ["#ff0000", "#00ff00"]


@pytest.mark.parametrize(
    ("output_format", "channels"),
    [("rgb", [0, 128, 255]), ("rgb01", [0.0, 128 / 255, 1.0])],
)
def test_extend_serializes_existing_color_in_requested_format(
    output_format: str, channels: list[float], capsys: pytest.CaptureFixture[str]
) -> None:
    assert _cli.main(["extend", "1", "--color", "#0080ff", "--format", output_format]) == 0

    captured = capsys.readouterr()
    assert captured.err == ""
    assert json.loads(captured.out) == {"format": output_format, "colors": [channels]}


def test_extend_generated_only_omits_existing_colors(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = _cli.main(
        ["extend", "4", "--color", "#ff0000", "--color", "#00ff00", "--generated-only"]
    )

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 0
    assert len(payload["colors"]) == 2
    assert "#ff0000" not in payload["colors"]
    assert "#00ff00" not in payload["colors"]


def test_extend_generated_only_at_existing_size(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = _cli.main(["extend", "1", "--color", "#f00", "--generated-only"])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert json.loads(captured.out)["colors"] == []
    assert captured.err == ""


@pytest.mark.parametrize("generated_only", [False, True])
def test_extend_rejects_target_below_existing_size(
    generated_only: bool, capsys: pytest.CaptureFixture[str]
) -> None:
    args = ["extend", "1", "--color", "#f00", "--color", "#0f0"]
    if generated_only:
        args.append("--generated-only")
    exit_code = _cli.main(args)

    captured = capsys.readouterr()
    assert exit_code == 1
    assert captured.out == ""
    assert "target_size" in captured.err
    assert "Traceback" not in captured.err


def test_extend_accepts_extra_seed_colors_without_returning_them(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = _cli.main(["extend", "4", "--color", "#ff0000", "--seed-color", "#00ff00"])

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 0
    assert len(payload["colors"]) == 4
    assert payload["colors"][0] == "#ff0000"
    assert "#00ff00" not in payload["colors"]


def test_api_validation_failure_leaves_stdout_empty(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = _cli.main(["create", "3", "--background", "#ffffff"])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert captured.out == ""
    assert "background_contrast must be provided" in captured.err
    assert "Traceback" not in captured.err


@pytest.mark.parametrize(
    "args", [["create", str(2**64)], ["extend", str(2**64), "--color", "#f00"]]
)
def test_oversized_palette_reports_a_short_error(
    args: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    assert _cli.main(args) == 1

    captured = capsys.readouterr()
    assert captured.out == ""
    assert len(captured.err.splitlines()) == 1
    assert captured.err.startswith("error: ")


def test_invalid_arguments_leave_stdout_empty(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = _cli.main(["extend", "4"])

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.out == ""
    assert "error:" in captured.err
    assert "Traceback" not in captured.err


def test_install_skill_dry_run_reports_target_and_writes_nothing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    codex_home = tmp_path / "codex-home"
    monkeypatch.setenv("CODEX_HOME", str(codex_home))

    exit_code = _cli.main(["install-skill", "--agent", "codex", "--dry-run"])

    captured = capsys.readouterr()
    destination = codex_home / "skills" / "okpalette" / "SKILL.md"
    assert exit_code == 0
    assert captured.out == f"Would install codex skill: {destination}\n"
    assert captured.err == ""
    assert not destination.exists()


def test_install_skill_overwrite_replaces_existing_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv("CODEX_HOME", str(tmp_path))
    destination = tmp_path / "skills" / "okpalette" / "SKILL.md"
    destination.parent.mkdir(parents=True)
    destination.write_text("existing\n", encoding="utf-8")

    args = ["install-skill", "--agent", "codex"]
    assert _cli.main(args) == 1
    assert destination.read_text(encoding="utf-8") == "existing\n"
    assert "--overwrite" in capsys.readouterr().err

    assert _cli.main([*args, "--overwrite"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out == f"Installed codex skill: {destination}\n"
    assert destination.read_text(encoding="utf-8") == load_packaged_skill()


def test_console_script_entry_point_is_declared() -> None:
    pyproject = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))

    assert pyproject["project"]["scripts"] == {"okpalette": "okpalette._cli:main"}
    assert callable(getattr(_cli, "main"))


def test_main_uses_sys_argv_when_argv_is_omitted(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr("sys.argv", ["okpalette", "create", "1"])

    exit_code = _cli.main()

    captured = capsys.readouterr()
    payload: dict[str, Any] = json.loads(captured.out)
    assert exit_code == 0
    assert payload["format"] == "hex"
    assert len(payload["colors"]) == 1
