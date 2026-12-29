"""Checks src/board.py: one swipe at a time (R-1, R-2), and the board's guards (S-2). Run with: python -m unittest tests.test_board"""
import unittest

from src.board import Board
from src.enums import Directions
from src.tile import Tile


def grid(*rows):
    """A grid from rows written as text: grid("1 2 0 0", ...). Missing rows are empty."""
    rows = list(rows) + ["0 0 0 0"] * (4 - len(rows))
    return [[Tile(int(v)) for v in row.split()] for row in rows]


def values(g):
    return [" ".join(str(tile.get_value()) for tile in row) for row in g]


class Swipe(unittest.TestCase):
    def setUp(self):
        self.board = Board()

    def swipe(self, direction, *rows):
        return self.board.find_turn(direction, grid(*rows))

    def test_one_and_two_merge(self):
        result = self.swipe(Directions.LEFT, "1 2 0 0")
        self.assertEqual(values(result.grid)[0], "3 0 0 0")

    def test_only_one_merge_per_line(self):
        result = self.swipe(Directions.LEFT, "3 3 3 3")
        self.assertEqual(values(result.grid)[0], "6 3 3 0")

    def test_ones_dont_merge_but_still_slide(self):
        result = self.swipe(Directions.LEFT, "0 1 1 0")
        self.assertEqual(values(result.grid)[0], "1 1 0 0")

    def test_each_tile_moves_at_most_one_step(self):
        result = self.swipe(Directions.LEFT, "0 0 0 3")
        self.assertEqual(values(result.grid)[0], "0 0 3 0")

    def test_a_tile_doesnt_merge_with_one_it_slid_next_to(self):
        result = self.swipe(Directions.LEFT, "3 0 3 3")
        self.assertEqual(values(result.grid)[0], "3 3 3 0")

    def test_a_stuck_line_stays_while_another_moves(self):
        result = self.swipe(Directions.LEFT, "3 6 3 6", "0 3 0 0")
        self.assertEqual(values(result.grid)[:2], ["3 6 3 6", "3 0 0 0"])

    def test_each_direction(self):
        rows = ("0 0 0 0", "0 3 0 0", "0 0 0 0", "0 0 0 0")
        expected = {
            Directions.LEFT: ["0 0 0 0", "3 0 0 0", "0 0 0 0", "0 0 0 0"],
            Directions.RIGHT: ["0 0 0 0", "0 0 3 0", "0 0 0 0", "0 0 0 0"],
            Directions.UP: ["0 3 0 0", "0 0 0 0", "0 0 0 0", "0 0 0 0"],
            Directions.DOWN: ["0 0 0 0", "0 0 0 0", "0 3 0 0", "0 0 0 0"],
        }
        for direction, after in expected.items():
            self.assertEqual(values(self.swipe(direction, *rows).grid), after, direction.name)

    def test_spawn_cells_are_the_far_end_of_each_moved_line(self):
        rows = ("0 3 0 0", "0 0 0 0", "3 6 3 6", "0 0 0 3")
        self.assertEqual(self.swipe(Directions.LEFT, *rows).spawn_cells, [(0, 3), (3, 3)])
        self.assertEqual(self.swipe(Directions.RIGHT, *rows).spawn_cells, [(0, 0)])  # row 3 is already against the right wall
        self.assertEqual(self.swipe(Directions.UP, "0 0 0 0", "0 3 0 0").spawn_cells, [(3, 1)])
        self.assertEqual(self.swipe(Directions.DOWN, "0 3 0 0").spawn_cells, [(0, 1)])

    def test_nothing_moves_gives_none(self):
        self.assertIsNone(self.swipe(Directions.LEFT, "3 6 0 0"))

    def test_the_given_grid_is_not_changed(self):
        before = grid("0 3 0 0")
        self.board.find_turn(Directions.LEFT, before)
        self.assertEqual(values(before)[0], "0 3 0 0")


class Guards(unittest.TestCase):
    def setUp(self):
        self.board = Board()

    def test_set_grid_rejects_the_wrong_size(self):
        with self.assertRaises(ValueError):
            self.board.set_grid(grid("1 2 0 0")[:3])
        with self.assertRaises(ValueError):
            self.board.set_grid([row[:3] for row in grid()])

    def test_set_grid_rejects_cells_that_arent_tiles(self):
        bad = grid()
        bad[0][0] = 3
        with self.assertRaises(ValueError):
            self.board.set_grid(bad)

    def test_set_tile_refuses_an_occupied_cell(self):
        self.board.set_grid(grid("3 0 0 0"))
        self.assertFalse(self.board.set_tile(0, 0, Tile(1)))
        self.assertEqual(self.board.get_tile(0, 0).get_value(), 3)

    def test_get_grid_returns_a_copy(self):
        self.board.set_grid(grid("3 0 0 0"))
        copy = self.board.get_grid()
        copy[0][0] = Tile(6)
        self.assertEqual(self.board.get_tile(0, 0).get_value(), 3)


if __name__ == "__main__":
    unittest.main()
