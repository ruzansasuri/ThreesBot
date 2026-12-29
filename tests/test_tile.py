"""Checks src/tile.py: which values exist, which tiles merge, and what a merge gives. Run with: python -m unittest tests.test_tile"""
import unittest

from src.tile import EMPTY, Tile, VALID_VALUES


class Values(unittest.TestCase):
    def test_valid_values_are_accepted(self):
        for value in VALID_VALUES:
            self.assertEqual(Tile(value).get_value(), value)

    def test_impossible_values_are_rejected(self):
        for value in (-3, 4, 9, 15, 18, 100):
            with self.assertRaises(ValueError):
                Tile(value)

    def test_empty_is_zero(self):
        self.assertTrue(EMPTY.is_empty())
        self.assertFalse(Tile(3).is_empty())


class CanMerge(unittest.TestCase):
    def test_one_and_two_merge_either_way(self):
        self.assertTrue(Tile(1).can_merge(Tile(2)))
        self.assertTrue(Tile(2).can_merge(Tile(1)))

    def test_ones_and_twos_dont_merge_with_themselves(self):
        self.assertFalse(Tile(1).can_merge(Tile(1)))
        self.assertFalse(Tile(2).can_merge(Tile(2)))

    def test_equal_tiles_of_three_or_more_merge(self):
        for value in (3, 6, 12, 768):
            self.assertTrue(Tile(value).can_merge(Tile(value)))

    def test_unequal_tiles_of_three_or_more_dont_merge(self):
        self.assertFalse(Tile(3).can_merge(Tile(6)))
        self.assertFalse(Tile(12).can_merge(Tile(6)))

    def test_one_or_two_dont_merge_with_three(self):
        self.assertFalse(Tile(1).can_merge(Tile(3)))
        self.assertFalse(Tile(3).can_merge(Tile(2)))

    def test_empty_merges_with_nothing(self):
        for value in (0, 1, 2, 3):
            self.assertFalse(EMPTY.can_merge(Tile(value)))
            self.assertFalse(Tile(value).can_merge(EMPTY))


class Merge(unittest.TestCase):
    def test_merge_gives_the_sum(self):
        self.assertEqual(Tile(1).merge(Tile(2)).get_value(), 3)
        self.assertEqual(Tile(3).merge(Tile(3)).get_value(), 6)
        self.assertEqual(Tile(384).merge(Tile(384)).get_value(), 768)

    def test_merge_of_a_pair_that_cant_merge_is_none(self):
        self.assertIsNone(Tile(1).merge(Tile(1)))
        self.assertIsNone(Tile(3).merge(Tile(6)))


if __name__ == "__main__":
    unittest.main()
