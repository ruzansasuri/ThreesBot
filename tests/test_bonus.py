"""Checks the bonus tile rule (R-8). Run with: python -m unittest tests.test_bonus"""
import random
import unittest

from src.game import GameEngine
from src.tile import EMPTY, Tile


def game_with(largest: int) -> GameEngine:
    """A game whose board holds a single tile of the given value."""
    game = GameEngine()
    game.setup_initial_state()
    grid = [[EMPTY] * 4 for _ in range(4)]
    grid[0][0] = Tile(largest)
    game.get_board().set_grid(grid)
    return game


def draw(game: GameEngine) -> list[int]:
    """Draw the next tile and return the choices the player would see."""
    game._draw_next_tile()
    return [tile.get_value() for tile in game._next_tiles]


class BonusTiles(unittest.TestCase):
    def setUp(self):
        random.seed(1)

    def test_no_bonus_before_48(self):
        for largest in (3, 6, 12, 24):
            game = game_with(largest)
            for _ in range(5_000):
                self.assertIn(draw(game), ([1], [2], [3]))

    def test_one_in_21_draws_is_a_bonus(self):
        game = game_with(48)
        draws = 100_000
        bonuses = sum(draw(game)[0] >= 6 for _ in range(draws))
        self.assertAlmostEqual(bonuses / draws, 1 / 21, delta=0.003)

    def test_bonus_leaves_the_deck_alone(self):
        game = game_with(48)
        for _ in range(20_000):
            cards = len(game._deck._tiles)
            if draw(game)[0] >= 6:
                self.assertEqual(len(game._deck._tiles), cards)

    def test_choices_for_each_largest_tile(self):
        expected = {
            48: {(6,)},
            96: {(6, 12)},
            192: {(6, 12, 24)},
            384: {(6, 12, 24), (12, 24, 48)},
            768: {(6, 12, 24), (12, 24, 48), (24, 48, 96)},
        }
        for largest, windows in expected.items():
            seen = {tuple(tile.get_value() for tile in GameEngine._bonus_choices(largest))
                    for _ in range(1_000)}
            self.assertEqual(seen, windows)


if __name__ == "__main__":
    unittest.main()
