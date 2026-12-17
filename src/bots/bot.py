"""The base for every bot: one instance plays one game."""
from src.enums import Directions


class Bot:
    """Sees the game through info and picks a move. The runner makes a new one for every game."""

    def choose(self, info: dict) -> Directions:
        raise NotImplementedError
