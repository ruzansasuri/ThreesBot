"""Greedy bots: each scores the legal moves by the board right after them and plays the best."""
import random

from src.board import Grid
from src.bots import scoring
from src.bots.bot import Bot
from src.enums import Directions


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
        return scoring.empty_cells(after)


class HighestMergeBot(GreedyBot):
    """Biggest merged tile: the largest value there is more of after the move."""

    def score(self, info, direction, after):
        return scoring.highest_merge(info["board"], after)


class MostSpaceBot(GreedyBot):
    """Most empty cells, plus neighbours that could merge next turn."""

    def score(self, info, direction, after):
        return scoring.space_score(after)


class DensestCornerBot(GreedyBot):
    """Swipe towards the quarter with the highest total; anything else only when stuck."""

    def score(self, info, direction, after):
        return scoring.densest_corner(info["board"], direction)
