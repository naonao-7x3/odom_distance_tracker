# Copyright (c) 2026 Naomi Miura
# SPDX-License-Identifier: Apache-2.0

"""Pure-Python planar distance accumulator for odometry positions."""

from math import hypot, isfinite
from typing import Optional, Tuple


class DistanceAccumulator:
    """Accumulate 2D travel distance from consecutive x/y positions.

    The first valid position establishes a baseline and contributes zero
    distance. Resetting clears the total and baseline, so the next valid
    position establishes a fresh baseline.
    """

    def __init__(self) -> None:
        self._last_position: Optional[Tuple[float, float]] = None
        self._total_distance = 0.0

    @property
    def total_distance(self) -> float:
        """Return the accumulated planar distance in meters."""
        return self._total_distance

    def update(self, x: float, y: float) -> float:
        """Add the distance from the previous position and return the total.

        Raises:
            ValueError: If either coordinate is NaN or infinite. The current
                baseline and accumulated distance remain unchanged.
        """
        x_value = float(x)
        y_value = float(y)
        if not isfinite(x_value) or not isfinite(y_value):
            raise ValueError("Position coordinates must be finite numbers")

        current_position = (x_value, y_value)
        if self._last_position is not None:
            dx = current_position[0] - self._last_position[0]
            dy = current_position[1] - self._last_position[1]
            self._total_distance += hypot(dx, dy)

        self._last_position = current_position
        return self._total_distance

    def reset(self) -> None:
        """Clear the total and wait for a new baseline position."""
        self._total_distance = 0.0
        self._last_position = None
