"""Checks src/deck.py: a full deck, refilling, and the starting deal (R-5, R-9). Run with: python -m unittest tests.test_deck"""
import random
import unittest
from collections import Counter

from src.deck import Deck


def counts(tiles):
    return Counter(tile.get_value() for tile in tiles)


class DeckTiles(unittest.TestCase):
    def setUp(self):
        random.seed(1)
        self.deck = Deck()

    def test_new_deck_is_four_of_each(self):
        self.deck.new_deck()
        self.assertEqual(counts(self.deck._tiles), {1: 4, 2: 4, 3: 4})

    def test_a_new_deck_object_starts_empty(self):
        self.assertTrue(self.deck.is_empty())

    def test_drawing_from_an_empty_deck_refills_it_first(self):
        tile = self.deck.draw_tile()
        self.assertIn(tile.get_value(), (1, 2, 3))
        self.assertEqual(len(self.deck._tiles), 11)

    def test_starting_deal_is_nine_tiles_with_three_left(self):
        start = self.deck.get_initial_state()
        self.assertEqual(len(start), 9)
        self.assertEqual(len(self.deck._tiles), 3)

    def test_starting_deal_and_leftovers_make_one_full_deck(self):
        start = self.deck.get_initial_state()
        self.assertEqual(counts(start) + counts(self.deck._tiles), {1: 4, 2: 4, 3: 4})


if __name__ == "__main__":
    unittest.main()
