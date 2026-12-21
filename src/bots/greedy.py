"""Greedy bots: each scores the legal moves by the board right after them and plays the best."""
import random
from collections import Counter

from src.board import Grid
from src.bots.bot import Bot
from src.enums import Directions


def empty_cells(grid: Grid) -> int:
    return sum(tile.is_empty() for row in grid for tile in row)


class GreedyBot(Bot):
    """Plays the legal move with the highest score; ties are broken at random."""

    def score(self, info: dict, direction: Directions, after: Grid) -> int:
        raise NotImplementedError

    def choose(self, info: dict) -> Directions:
        scores = {d: self.score(info, d, result.grid)
                  for d, result in info["next_moves"].items() if result is not None}
        best = max(scores.values())
        return random.choice([d for d, s in scores.items() if s == best])


class MostMergesBot(GreedyBot):
    """Most merges. Each merge frees one cell, so that's the most empty cells."""

    def score(self, info, direction, after):
        return empty_cells(after)


class HighestMergeBot(GreedyBot):
    """Biggest merged tile: the largest value there is more of after the move."""

    def score(self, info, direction, after):
        def count(grid):
            return Counter(tile.get_value() for row in grid for tile in row)
        return max(count(after) - count(info["board"]), default=0)


class MostSpaceBot(GreedyBot):
    """Most empty cells, plus neighbours that could merge next turn."""

    def score(self, info, direction, after):
        lines = [*after, *zip(*after)]    # rows, then columns
        pairs = sum(a.can_merge(b) for line in lines for a, b in zip(line, line[1:]))
        return empty_cells(after) + pairs


class DensestCornerBot(GreedyBot):
    """Swipe towards the quarter with the highest total; anything else only when stuck."""

    def score(self, info, direction, after):
        def total(rows, cols):
            return sum(info["board"][r][c].get_value() for r in rows for c in cols)
        quarters = {
            (Directions.UP, Directions.LEFT): total((0, 1), (0, 1)),
            (Directions.UP, Directions.RIGHT): total((0, 1), (2, 3)),
            (Directions.DOWN, Directions.LEFT): total((2, 3), (0, 1)),
            (Directions.DOWN, Directions.RIGHT): total((2, 3), (2, 3)),
        }
        return direction in max(quarters, key=quarters.get)
