# Copyright (c) 2026 Naomi Miura
# SPDX-License-Identifier: Apache-2.0

"""Unit tests for the distance accumulation algorithm."""

import math

import pytest

from odom_distance_tracker.distance_accumulator import DistanceAccumulator


def test_first_position_sets_baseline_without_adding_distance() -> None:
    accumulator = DistanceAccumulator()

    assert accumulator.update(1.0, 2.0) == pytest.approx(0.0)


def test_straight_line_distance_is_accumulated() -> None:
    accumulator = DistanceAccumulator()
    accumulator.update(0.0, 0.0)

    assert accumulator.update(3.0, 0.0) == pytest.approx(3.0)
    assert accumulator.update(5.0, 0.0) == pytest.approx(5.0)


def test_diagonal_distance_uses_euclidean_length() -> None:
    accumulator = DistanceAccumulator()
    accumulator.update(0.0, 0.0)

    assert accumulator.update(3.0, 4.0) == pytest.approx(5.0)


def test_path_length_is_sum_of_each_segment() -> None:
    accumulator = DistanceAccumulator()
    accumulator.update(0.0, 0.0)
    accumulator.update(3.0, 0.0)

    assert accumulator.update(3.0, 4.0) == pytest.approx(7.0)


def test_reset_clears_total_and_establishes_new_baseline() -> None:
    accumulator = DistanceAccumulator()
    accumulator.update(0.0, 0.0)
    accumulator.update(3.0, 4.0)

    accumulator.reset()
    assert accumulator.total_distance == pytest.approx(0.0)
    assert accumulator.update(100.0, 100.0) == pytest.approx(0.0)
    assert accumulator.update(101.0, 100.0) == pytest.approx(1.0)


@pytest.mark.parametrize(
    "bad_value", [math.nan, math.inf, -math.inf]
)
def test_non_finite_coordinate_is_rejected_without_changing_state(bad_value) -> None:
    accumulator = DistanceAccumulator()
    accumulator.update(0.0, 0.0)

    with pytest.raises(ValueError):
        accumulator.update(bad_value, 10.0)

    assert accumulator.update(3.0, 4.0) == pytest.approx(5.0)
