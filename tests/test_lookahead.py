"""Checks src/bots/lookahead.py: what-if moves match the engine and never change their input.
Run with: python -m unittest tests.test_lookahead"""
import unittest

from src.board import Board
from src.bots.lookahead import Lookahead
from src.enums import Directions
from src.tile import Tile


def grid(*rows):
    """A grid from rows written as text: grid("1 2 0 0", ...). Missing rows are empty."""
    rows = list(rows) + ["0 0 0 0"] * (4 - len(rows))
    return [[Tile(int(v)) for v in row.split()] for row in rows]


def values(g):
    return [[tile.get_value() for tile in row] for row in g]


class Moves(unittest.TestCase):
    def test_moves_match_find_turn(self):
        start = grid("1 2 0 3", "0 3 3 0", "6 0 0 1", "0 0 2 0")
        moves = Lookahead().moves(start)
        for direction in Directions:
            expected = Board().find_turn(direction, start)
            if expected is None:
                self.assertNotIn(direction, moves)
            else:
                self.assertEqual(values(moves[direction].grid), values(expected.grid))
                self.assertEqual(moves[direction].spawn_cells, expected.spawn_cells)

    def test_only_legal_moves_are_returned(self):
        moves = Lookahead().moves(grid("3 0 0 0"))   # can't move up or left
        self.assertEqual(set(moves), {Directions.RIGHT, Directions.DOWN})


class Place(unittest.TestCase):
    def test_place_puts_the_tile_on_a_copy(self):
        start = grid()
        after = Lookahead().place(start, (2, 3), Tile(1))
        self.assertEqual(after[2][3].get_value(), 1)
        self.assertTrue(start[2][3].is_empty())


if __name__ == "__main__":
    unittest.main()
