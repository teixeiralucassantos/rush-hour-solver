from rush_hour_solver import Car, solve

SIZE = 6


def _replay(cars, moves, target_id, size):
    """Independently applies the move sequence, checking each
    move's legality from scratch (no collisions, same axis, stays
    in bounds) rather than trusting the solver's own bookkeeping."""
    current = {car.car_id: car for car in cars}
    for car_id, new_row, new_col in moves:
        car = current[car_id]
        occupied = set()
        for other_id, other in current.items():
            if other_id != car_id:
                occupied.update(other.cells())
        moved_car = car.moved(new_row, new_col)

        if any(cell in occupied for cell in moved_car.cells()):
            return False
        if car.orientation == "H" and new_row != car.row:
            return False
        if car.orientation == "V" and new_col != car.col:
            return False
        if any(not (0 <= r < size and 0 <= c < size) for r, c in moved_car.cells()):
            return False

        current[car_id] = moved_car

    target = current[target_id]
    return target.col + target.length - 1 == size - 1


class TestBasicSolving:
    def test_a_target_already_at_the_exit_needs_zero_moves(self):
        cars = [Car("X", 2, 4, 2, "H")]
        assert solve(cars, "X", SIZE) == []

    def test_a_single_blocker_puzzle_is_solved_and_the_solution_is_valid(self):
        cars = [
            Car("X", 2, 2, 2, "H"),
            Car("A", 0, 4, 3, "V"),
        ]
        moves = solve(cars, "X", SIZE)
        assert moves is not None
        assert _replay(cars, moves, "X", SIZE)

    def test_a_two_blocker_puzzle_is_solved_and_the_solution_is_valid(self):
        cars = [
            Car("X", 2, 0, 2, "H"),
            Car("A", 0, 2, 3, "V"),
            Car("B", 3, 1, 2, "H"),
        ]
        moves = solve(cars, "X", SIZE)
        assert moves is not None
        assert _replay(cars, moves, "X", SIZE)


class TestUnsolvablePuzzles:
    def test_a_target_permanently_boxed_in_is_unsolvable(self):
        """A vertical car spanning the entire column it occupies
        can never be moved out of the way by any sequence of other
        moves, so if it permanently blocks the target's path, no
        solution can exist."""
        cars = [
            Car("X", 2, 2, 2, "H"),
            Car("A", 0, 4, 6, "V"),
        ]
        assert solve(cars, "X", SIZE) is None


class TestMoveSequenceValidity:
    def test_every_returned_move_sequence_is_independently_replayable(self):
        """The core correctness property: whatever move sequence
        the solver returns must be independently replayable move
        by move, with every move legal and the final state meeting
        the win condition."""
        cars = [
            Car("X", 2, 2, 2, "H"),
            Car("A", 0, 4, 3, "V"),
        ]
        moves = solve(cars, "X", SIZE)
        assert moves is not None
        assert _replay(cars, moves, "X", SIZE)
