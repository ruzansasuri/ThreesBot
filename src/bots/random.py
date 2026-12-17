"""Baseline bot: no strategy."""
import random

from src.bots.bot import Bot
from src.enums import Directions


class RandomBot(Bot):
    """Any legal move."""

    def choose(self, info: dict) -> Directions:
        legal = [d for d, result in info["next_moves"].items() if result is not None]
        return random.choice(legal)
