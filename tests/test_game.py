"""Checks src/game.py one call at a time: score (R-3), a single move (R-2, R-4), game over (R-6) and copies handed out (S-7).
Run with: python -m unittest tests.test_game"""
import random
import unittest

from src.enums import Directions, GameState
from src.game import GameEngine
from src.tile import Tile


def grid(*rows):
    """A grid from rows written as text: grid("1 2 0 0", ...). Missing rows are empty."""
    rows = list(rows) + ["0 0 0 0"] * (4 - len(rows))
    return [[Tile(int(v)) for v in row.split()] for row in rows]


def game_with(*rows) -> GameEngine:
    """A started game whose board is replaced by the given rows."""
    game = GameEngine()
    game.setup_initial_state()
    game.get_board().set_grid(grid(*rows))
    game._update_score()
    game._refresh_next_moves()
    return game


STUCK = ("3 6 3 6", "6 3 6 3", "3 6 3 6", "6 3 6 3")   # full, and no neighbours can merge


class Score(unittest.TestCase):
    def setUp(self):
        random.seed(1)

    def test_each_tile_value(self):
        for value, points in ((3, 3), (6, 9), (12, 27), (24, 81), (768, 19683)):
            self.assertEqual(game_with(f"{value} 0 0 0").get_game_info()["score"], points, value)

    def test_ones_and_twos_score_nothing(self):
        self.assertEqual(game_with("1 2 0 0").get_game_info()["score"], 0)

    def test_the_score_is_the_sum_of_the_tiles(self):
        self.assertEqual(game_with("3 6 0 0", "12 1 0 0").get_game_info()["score"], 3 + 9 + 27)


class OneMove(unittest.TestCase):
    def setUp(self):
        random.seed(1)

    def test_an_illegal_direction_is_refused(self):
        game = game_with("3 6 0 0")
        self.assertFalse(game.make_move(Directions.LEFT))
        self.assertEqual(game.get_game_info()["moves"], 0)

    def test_the_previewed_tile_lands_in_a_spawn_cell(self):
        game = game_with("0 3 0 0", "0 6 0 0")
        game._next_tiles = [Tile(2)]
        expected = game.get_board().find_turn(Directions.LEFT)
        self.assertTrue(game.make_move(Directions.LEFT))
        board = game.get_board()
        landed = [cell for cell in expected.spawn_cells if board.get_tile(*cell).get_value() == 2]
        self.assertEqual(len(landed), 1)

    def test_a_board_with_no_move_is_game_over(self):
        game = game_with(*STUCK)
        self.assertEqual(game.get_game_info()["state"], GameState.GAME_OVER)

    def test_no_move_is_played_after_game_over(self):
        game = game_with(*STUCK)
        for direction in Directions:
            self.assertFalse(game.make_move(direction))


class Copies(unittest.TestCase):
    def setUp(self):
        random.seed(1)

    def test_changing_the_board_from_get_game_info_doesnt_change_the_game(self):
        game = game_with("3 0 0 0")
        game.get_game_info()["board"][0][0] = Tile(6)
        self.assertEqual(game.get_board().get_tile(0, 0).get_value(), 3)

    def test_changing_next_tiles_from_get_game_info_doesnt_change_the_game(self):
        game = game_with("3 0 0 0")
        game._next_tiles = [Tile(2)]
        game.get_game_info()["next_tiles"][0] = Tile(1)
        self.assertEqual(game._next_tiles[0].get_value(), 2)

    def test_changing_next_moves_from_get_game_info_doesnt_change_the_game(self):
        game = game_with("0 3 0 0")
        game.get_game_info()["next_moves"][Directions.LEFT].grid[0][0] = Tile(6)
        self.assertEqual(game._next_moves[Directions.LEFT].grid[0][0].get_value(), 3)


if __name__ == "__main__":
    unittest.main()
