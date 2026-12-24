"""A Rush Hour traffic puzzle solver - built from scratch -
searches the space of board configurations with breadth-first
search, where each move slides one car any number of free cells
along its own fixed axis.

## Why a "move" is a whole slide, not a single cell

A car can only move along the axis it's already oriented on
(horizontal cars slide left/right, vertical cars slide up/down),
and it can slide as far as the empty cells in front of it allow in
one logical move - sliding from one end of a 4-cell gap to the
other is one move, not four. Generating every legal landing
position for every car, for however far each one can travel, is
what keeps the search from wasting states on "almost the same"
positions one cell apart that a human player would never consider
separately.

## Representing a car

Each car is `(row, col, length, orientation)` for its own topmost
or leftmost cell - `orientation` fixes whether `length` extends
across columns (`'H'`) or down rows (`'V'`). The full board state
for the search is the tuple of all cars' positions (sorted by a
stable car id), so two moments where every car sits in the same
place are the same BFS node regardless of how either position was
reached.

## The win condition

The target car (conventionally the one that must escape) is
horizontal and wins the moment its rightmost cell reaches the
board's rightmost column - the classic "drive the red car out
through the exit" rule. BFS exploring configurations in order of
how many moves it took to reach them guarantees the first winning
configuration found needed the fewest possible moves.
"""

from __future__ import annotations

from collections import deque

__all__ = ["Car", "solve"]


class Car:
    __slots__ = ("car_id", "row", "col", "length", "orientation")

    def __init__(self, car_id, row, col, length, orientation):
        self.car_id = car_id
        self.row = row
        self.col = col
        self.length = length
        self.orientation = orientation

    def cells(self):
        if self.orientation == "H":
            return [(self.row, self.col + i) for i in range(self.length)]
        return [(self.row + i, self.col) for i in range(self.length)]

    def moved(self, new_row, new_col):
        return Car(self.car_id, new_row, new_col, self.length, self.orientation)


def _occupied_cells(cars):
    occupied = {}
    for car in cars:
        for cell in car.cells():
            occupied[cell] = car.car_id
    return occupied


def _state_key(cars):
    return tuple(sorted((car.car_id, car.row, car.col) for car in cars))


def _legal_moves(cars, size):
    """Yields `(car_index, new_row, new_col)` for every car, every
    reachable slide position along its own axis."""
    occupied = _occupied_cells(cars)

    for index, car in enumerate(cars):
        own_cells = set(car.cells())

        if car.orientation == "H":
            col = car.col - 1
            while col >= 0 and (car.row, col) not in occupied:
                yield (index, car.row, col)
                col -= 1
            col = car.col + 1
            while col + car.length - 1 < size and (car.row, col + car.length - 1) not in occupied:
                yield (index, car.row, col)
                col += 1
        else:
            row = car.row - 1
            while row >= 0 and (row, car.col) not in occupied:
                yield (index, row, car.col)
                row -= 1
            row = car.row + 1
            while row + car.length - 1 < size and (row + car.length - 1, car.col) not in occupied:
                yield (index, row, car.col)
                row += 1


def _has_won(cars, target_id, size):
    for car in cars:
        if car.car_id == target_id:
            return car.col + car.length - 1 == size - 1
    return False


def solve(cars, target_id, size: int = 6):
    """`cars` is a list of `Car`. Returns a list of `(car_id,
    new_row, new_col)` moves that gets the target car (horizontal,
    id `target_id`) to the board's right edge, or `None` if
    unreachable."""
    start = list(cars)
    if _has_won(start, target_id, size):
        return []

    visited = {_state_key(start)}
    queue = deque([(start, [])])

    while queue:
        current_cars, path = queue.popleft()

        for index, new_row, new_col in _legal_moves(current_cars, size):
            next_cars = list(current_cars)
            next_cars[index] = current_cars[index].moved(new_row, new_col)

            key = _state_key(next_cars)
            if key in visited:
                continue
            visited.add(key)

            move = (current_cars[index].car_id, new_row, new_col)
            new_path = path + [move]

            if _has_won(next_cars, target_id, size):
                return new_path

            queue.append((next_cars, new_path))

    return None
