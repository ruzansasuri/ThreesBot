"""Checks src/bots/scoring.py: each score on a small hand-made board. Run with: python -m unittest tests.test_scoring"""
import unittest

from src.bots import scoring
from src.enums import Directions
from src.tile import Tile


def grid(*rows):
    """A grid from rows written as text: grid("1 2 0 0", ...). Missing rows are empty."""
    rows = list(rows) + ["0 0 0 0"] * (4 - len(rows))
    return [[Tile(int(v)) for v in row.split()] for row in rows]


STUCK = ("3 6 3 6", "6 3 6 3", "3 6 3 6", "6 3 6 3")   # full, and no neighbours can merge


class EmptyCells(unittest.TestCase):
    def test_counts_empty_cells(self):
        self.assertEqual(scoring.empty_cells(grid("3 0 1 0", "0 2 0 0")), 13)

    def test_full_board_has_none(self):
        self.assertEqual(scoring.empty_cells(grid(*STUCK)), 0)


class SpaceScore(unittest.TestCase):
    def test_empty_cells_plus_mergeable_neighbours(self):
        # 14 empty cells; 1-2 side by side is one mergeable pair
        self.assertEqual(scoring.space_score(grid("1 2 0 0")), 15)

    def test_pairs_count_down_columns_too(self):
        # 14 empty cells; 3 above 3 is one mergeable pair
        self.assertEqual(scoring.space_score(grid("3 0 0 0", "3 0 0 0")), 15)

    def test_a_finished_game_scores_zero(self):
        self.assertEqual(scoring.space_score(grid(*STUCK)), 0)


class HighestMerge(unittest.TestCase):
    def test_the_largest_new_tile(self):
        self.assertEqual(scoring.highest_merge(grid("3 3 1 2"), grid("6 0 3 0")), 6)

    def test_no_merge_gives_zero(self):
        self.assertEqual(scoring.highest_merge(grid("0 3 0 0"), grid("3 0 0 0")), 0)


class DensestCorner(unittest.TestCase):
    def test_moves_towards_the_heaviest_quarter_score_true(self):
        before = grid("0 0 0 0", "0 0 0 0", "0 0 0 0", "0 0 0 48")    # down-right quarter is heaviest
        self.assertTrue(scoring.densest_corner(before, Directions.DOWN))
        self.assertTrue(scoring.densest_corner(before, Directions.RIGHT))

    def test_moves_away_from_it_score_false(self):
        before = grid("0 0 0 0", "0 0 0 0", "0 0 0 0", "0 0 0 48")
        self.assertFalse(scoring.densest_corner(before, Directions.UP))
        self.assertFalse(scoring.densest_corner(before, Directions.LEFT))


if __name__ == "__main__":
    unittest.main()
