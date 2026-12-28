from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any, Hashable, cast
from unittest.mock import patch

import pytest

from conftest import assert_rgb_palette, first_seen_label_palette, raw_label_palette
from okpalette import create_label_palette, create_label_palette_from_columns


def test_label_palette_returns_first_seen_label_mapping() -> None:
    labels: list[Hashable] = ["beta", "alpha", "beta", ("tuple", 1)]

    palette = create_label_palette([0.0, 1.0, 2.0, 3.0], labels, grid_size="coarse")

    assert list(palette) == ["beta", "alpha", ("tuple", 1)]
    assert len(set(palette.values())) == 3


def test_one_dimensional_rows_match_scalar_positions() -> None:
    positions = [0.0, 1.0, 10.0]
    labels = ["a", "b", "c"]
    rows = [(x,) for x in positions]

    assert raw_label_palette(rows, labels) == raw_label_palette(positions, labels)


def test_label_palette_supports_integer_tuple_and_fixed_labels() -> None:
    labels: list[Hashable] = [10, ("region", 1), 10, "other"]

    palette = create_label_palette(
        [(0.0, 0.0), (0.1, 0.0), (1.0, 0.0), (1.1, 0.0)],
        labels,
        fixed_colors={("region", 1): "#F00"},
        grid_size="coarse",
    )

    assert list(palette) == [10, ("region", 1), "other"]
    assert palette[("region", 1)] == "#ff0000"


def test_label_palette_formats_match_create_palette_formats() -> None:
    rgb = create_label_palette([0.0, 1.0], ["a", "b"], grid_size="coarse", format="rgb")
    rgb01 = create_label_palette([0.0, 1.0], ["a", "b"], grid_size="coarse", format="rgb01")

    assert_rgb_palette(rgb.values())
    assert_rgb_palette(rgb01.values(), normalized=True)


def test_label_palette_is_deterministic() -> None:
    positions = [(0.0, 0.0), (0.2, 0.0), (5.0, 0.0), (5.2, 0.0), (0.1, 0.0)]
    labels = ["a", "b", "c", "d", "a"]

    first = create_label_palette(positions, labels, grid_size="coarse")
    second = create_label_palette(positions, labels, grid_size="coarse")

    assert first == second


def test_label_palette_accepts_many_points_with_same_axis_coordinate() -> None:
    positions = [(0.0, float(index)) for index in range(33)]
    labels = [f"label-{index % 3}" for index in range(33)]

    palette = create_label_palette(positions, labels, max_points=None, grid_size=64)

    assert list(palette) == ["label-0", "label-1", "label-2"]


def test_dense_labels_preserve_position_aware_adjacency() -> None:
    def create_dense_palette(centers: tuple[float, float, float]) -> dict[str, str]:
        positions: list[float] = []
        labels: list[str] = []
        for label, center in zip(("a", "b", "c"), centers):
            for offset in range(33):
                positions.append(center + offset * 0.000_01)
                labels.append(label)
        return cast(
            dict[str, str],
            create_label_palette(
                positions,
                labels,
                neighbors=1,
                max_points=None,
                grid_size=64,
            ),
        )

    adjacent_ab = create_dense_palette((0.0, 1.0, 100.0))
    adjacent_ac = create_dense_palette((0.0, 100.0, 1.0))

    assert adjacent_ab["a"] == adjacent_ac["a"]
    assert adjacent_ab["b"] == adjacent_ac["c"]
    assert adjacent_ab["c"] == adjacent_ac["b"]


def test_empty_label_palette_returns_empty_dict() -> None:
    assert create_label_palette([], []) == {}


@pytest.mark.parametrize(
    "call",
    [
        lambda: create_label_palette([0.0], ["a", "b"]),
        lambda: create_label_palette([(0.0, 0.0), (1.0,)], ["a", "b"]),
        lambda: create_label_palette([0.0, (1.0,)], ["a", "b"]),
        lambda: create_label_palette([()], ["a"]),
        lambda: create_label_palette([(0.0, 1.0, 2.0, 3.0)], ["a"]),
        lambda: create_label_palette([math.nan], ["a"]),
        lambda: create_label_palette([0.0], [[1]]),
        lambda: create_label_palette([0.0], ["a"], neighbors=0),
        lambda: create_label_palette([0.0], ["a"], neighbors=cast(Any, True)),
        lambda: create_label_palette([0.0], ["a"], max_points=0),
        lambda: create_label_palette([0.0], ["a"], max_points=cast(Any, True)),
        lambda: create_label_palette([0.0], ["a"], fixed_colors={"missing": "#fff"}),
    ],
)
def test_label_palette_invalid_inputs_raise_value_error(call: object) -> None:
    with pytest.raises(ValueError):
        cast(Any, call)()


def test_label_palette_rejects_too_small_sampling_budget_for_label_count() -> None:
    x = [0.0, 1.0, 2.0]
    labels = ["a", "b", "c"]
    with pytest.raises(ValueError, match="max_points"):
        create_label_palette(x, labels, max_points=2)
    with pytest.raises(ValueError, match="max_points"):
        create_label_palette_from_columns(
            {"x": x, "label": labels}, positions=["x"], label="label", max_points=2
        )


def test_label_palette_default_sampling_budget() -> None:
    # Check the forwarded default without generating a 50,001-color palette on failure.
    with patch("okpalette._generate_label_palette_hex", return_value=["#123456"]) as generate:
        create_label_palette([0.0], ["a"])
        assert generate.call_args.kwargs["max_points"] == 50_000

        generate.reset_mock()
        create_label_palette_from_columns(
            {"x": [0.0], "label": ["a"]}, positions=["x"], label="label"
        )
        assert generate.call_args.kwargs["max_points"] == 50_000


class ColumnWithToNumpy:
    def __init__(self, values: list[object]) -> None:
        self._values = values

    def to_numpy(self) -> tuple[object, ...]:
        return tuple(self._values)


class ColumnWithToList:
    def __init__(self, values: list[object]) -> None:
        self._values = values

    def to_list(self) -> list[object]:
        return self._values


class FakeFrame:
    def __init__(self) -> None:
        self.columns = {
            "x": ColumnWithToNumpy([0.0, 0.1, 5.0, 5.1]),
            "y": ColumnWithToList([0.0, 0.0, 0.0, 0.0]),
            "label": ["left", "right", "left", "other"],
        }

    def __getitem__(self, key: Hashable) -> object:
        return self.columns[cast(str, key)]


def test_label_palette_from_columns_uses_dataframe_duck_typing() -> None:
    palette = create_label_palette_from_columns(
        FakeFrame(),
        positions=["x", "y"],
        label="label",
        grid_size="coarse",
    )

    assert list(palette) == ["left", "right", "other"]


def test_label_palette_from_columns_uses_every_position_axis() -> None:
    x = [0.0, 1.0, 2.0, 3.0]
    y = [0.0, 100.0, 0.0, 100.0]
    labels = ["a", "b", "c", "d"]
    data = {"x": x, "y": y, "zero": [0.0] * 4, "label": labels}
    expected = create_label_palette(list(zip(x, y)), labels, neighbors=1, grid_size="coarse")

    # The last axis changes which labels are nearest neighbors.
    assert expected != create_label_palette(x, labels, neighbors=1, grid_size="coarse")
    for axes in (["x", "y"], ["x", "zero", "y"]):
        assert create_label_palette_from_columns(
            data, positions=axes, label="label", neighbors=1, grid_size="coarse"
        ) == expected


def test_label_palette_from_one_column_preserves_fixed_rgb_colors() -> None:
    data = {"x": [0.0, 1.0], "label": ["brand", "other"]}
    palette = create_label_palette_from_columns(
        data,
        positions=["x"],
        label="label",
        fixed_colors={"brand": "#123456"},
        format="rgb",
    )

    assert palette["brand"] == (18, 52, 86)


def test_label_palette_from_columns_rejects_mismatched_columns() -> None:
    frame = {"x": [0.0], "label": ["a", "b"]}

    with pytest.raises(ValueError, match="length"):
        create_label_palette_from_columns(frame, positions=["x"], label="label")


def test_position_aware_fixture_beats_first_seen_assignment(
    separated_label_fixture: tuple[list[tuple[float, float]], list[str]],
) -> None:
    positions, labels = separated_label_fixture
    position_aware = raw_label_palette(positions, labels)
    first_seen = first_seen_label_palette(labels)

    assert set(position_aware.values()) == set(first_seen.values())
    assert _fixture_quality(position_aware) > _fixture_quality(first_seen)


def test_label_palette_separates_salient_grid_neighbors() -> None:
    positions: list[tuple[float, float]] = []
    labels: list[str] = []
    for row in range(3):
        for column in range(3):
            label = f"r{row + 1}c{column + 1}"
            for dx in (-0.1, 0.0, 0.1):
                for dy in (-0.1, 0.0, 0.1):
                    positions.append((float(column) + dx, -float(row) + dy))
                    labels.append(label)

    palette = create_label_palette(positions, labels, neighbors=4, max_points=None)

    target_distances = [
        _oklab_distance(palette["r2c2"], palette["r2c3"]),
        _oklab_distance(palette["r2c2"], palette["r3c2"]),
    ]
    assert min(target_distances) > 0.55


def test_label_palette_preserves_palette_set_with_background_contrast(
    separated_label_fixture: tuple[list[tuple[float, float]], list[str]],
) -> None:
    positions, labels = separated_label_fixture
    position_aware = raw_label_palette(
        positions,
        labels,
        background=["#ffffff", "#000000"],
        background_contrast="high",
        grid_size=32,
    )
    first_seen = first_seen_label_palette(
        labels,
        background=["#ffffff", "#000000"],
        background_contrast="high",
        grid_size=32,
    )

    assert set(position_aware.values()) == set(first_seen.values())
    assert "#ffffff" not in position_aware.values()
    assert "#000000" not in position_aware.values()


def test_high_background_contrast_rejects_failing_fixed_color() -> None:
    with pytest.raises(ValueError, match=r"fixed_colors color #ffffff.*background #ffffff"):
        raw_label_palette(
            [(0.0, 0.0)],
            ["a"],
            fixed_colors={"a": "#ffffff"},
            background="#ffffff",
            background_contrast="high",
        )


def _fixture_quality(mapping: Mapping[str, str]) -> float:
    return _oklab_distance_squared(mapping["a"], mapping["c"]) + _oklab_distance_squared(
        mapping["b"], mapping["d"]
    )


def _oklab_distance_squared(left: str, right: str) -> float:
    left_oklab = _hex_to_oklab(left)
    right_oklab = _hex_to_oklab(right)
    return sum(
        (left_value - right_value) ** 2 for left_value, right_value in zip(left_oklab, right_oklab)
    )


def _oklab_distance(left: object, right: object) -> float:
    return math.sqrt(_oklab_distance_squared(cast(str, left), cast(str, right)))


def _hex_to_oklab(color: str) -> tuple[float, float, float]:
    red = _srgb_to_linear(int(color[1:3], 16))
    green = _srgb_to_linear(int(color[3:5], 16))
    blue = _srgb_to_linear(int(color[5:7], 16))

    linear_l = 0.412_221_46 * red + 0.536_332_55 * green + 0.051_445_995 * blue
    linear_m = 0.211_903_5 * red + 0.680_699_5 * green + 0.107_396_96 * blue
    linear_s = 0.088_302_46 * red + 0.281_718_85 * green + 0.629_978_7 * blue

    l_root = linear_l ** (1.0 / 3.0)
    m_root = linear_m ** (1.0 / 3.0)
    s_root = linear_s ** (1.0 / 3.0)

    return (
        0.210_454_26 * l_root + 0.793_617_8 * m_root - 0.004_072_047 * s_root,
        1.977_998_5 * l_root - 2.428_592_2 * m_root + 0.450_593_7 * s_root,
        0.025_904_037 * l_root + 0.782_771_77 * m_root - 0.808_675_77 * s_root,
    )


def _srgb_to_linear(channel: int) -> float:
    value = channel / 255.0
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4
