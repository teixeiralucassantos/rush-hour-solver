# rush-hour-solver

A Rush Hour traffic puzzle solver - built entirely from scratch -
searches board configurations with breadth-first search, where
each move slides one car any number of free cells along its own
fixed axis.

## Decisions worth knowing

- **A move is a whole slide, not one cell**: a car can travel as
  far as the empty cells in front of it allow in a single logical
  move. Generating every legal landing position for every car (for
  however far each can travel) avoids wasting search states on
  "almost the same" one-cell-apart positions.
- **State representation**: each car is `(row, col, length,
  orientation)` for its topmost/leftmost cell; the full board state
  is the tuple of every car's position, sorted by a stable id - two
  moments with every car in the same place are the same BFS node.
- **Why BFS finds the shortest solution**: every slide is one move
  regardless of distance traveled, so the first configuration BFS
  reaches that satisfies the win condition needed the fewest
  possible moves.

## Usage

```python
from rush_hour_solver import Car, solve

cars = [Car("X", 2, 2, 2, "H"), Car("A", 0, 4, 3, "V")]
solve(cars, target_id="X", size=6)   # [("A", 1, 4), ("X", 2, 4)], or None
```

## Tests

`pytest` (5 tests, including a two-blocker puzzle and a
permanently-boxed-in unsolvable case) plus an end-to-end demo: a
multi-car jam, a full-column immovable blocker, and a minimality
spot-check.

- `test_every_returned_move_sequence_is_independently_replayable`
  is the strongest available correctness check - every move is
  independently verified legal (no collisions, same axis, in
  bounds) and the final state is independently checked against the
  win condition, rather than trusting the solver's own bookkeeping.

## Known limitations

- Only horizontal target cars exiting via the right edge are
  supported (the classic Rush Hour convention) - a vertical target
  or an exit on another edge would need the win condition
  generalized.
- Plain BFS with no heuristic - fine for small jams, but a puzzle
  with many cars and a long optimal solution could explore a large
  number of states before finding it.
