"""Checks the deck record (N-3). Run with: python -m unittest tests.test_deck_counter"""
import unittest

from src.bots.deck_counter import DeckCounter


class DeckCounterRecord(unittest.TestCase):
    def setUp(self):
        self.counter = DeckCounter()

    def test_starts_empty(self):
        self.assertEqual(self.counter.remaining(), {1: 0, 2: 0, 3: 0})

    def test_fill_gives_a_full_deck(self):
        self.counter.fill()
        self.assertEqual(self.counter.remaining(), {1: 4, 2: 4, 3: 4})

    def test_remove_takes_one_card(self):
        self.counter.fill()
        self.counter.remove(2)
        self.assertEqual(self.counter.remaining(), {1: 4, 2: 3, 3: 4})

    def test_remove_raises_when_used_up(self):
        self.counter.fill()
        for _ in range(4):
            self.counter.remove(1)
        with self.assertRaises(ValueError):
            self.counter.remove(1)

    def test_removing_the_last_card_refills(self):
        self.counter.fill()
        for value in (1, 2, 3):
            for _ in range(4):
                self.counter.remove(value)
        self.assertEqual(self.counter.remaining(), {1: 4, 2: 4, 3: 4})

    def test_remaining_is_a_copy(self):
        self.counter.fill()
        self.counter.remaining()[3] = 0
        self.assertEqual(self.counter.remaining(), {1: 4, 2: 4, 3: 4})


if __name__ == "__main__":
    unittest.main()
