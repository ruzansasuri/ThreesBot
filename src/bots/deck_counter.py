"""Card counting: remembers what's left in the deck and gives the odds of the next tile."""
from collections import Counter


class DeckCounter:
    """Remembers what's left in the deck and gives the odds of the next tile."""

    def __init__(self, info):
        start = Counter(tile.get_value() for row in info["board"] for tile in row)
        self.left = {v: 4 - start[v] for v in (1, 2, 3)}  # 12-card deck minus the 9 on the board
        self.seen(info["next_tiles"])

    def seen(self, next_tiles):
        """Call with each new preview."""
        if len(next_tiles) == 1 and next_tiles[0].get_value() <= 3:   # bonus tiles don't touch the deck
            if sum(self.left.values()) == 0:
                self.left = {1: 4, 2: 4, 3: 4}                        # deck refilled
            self.left[next_tiles[0].get_value()] -= 1

    def odds(self):
        """Chance of each value for the tile after the preview."""
        total = sum(self.left.values())
        if total == 0:
            return {1: 1/3, 2: 1/3, 3: 1/3}                          # next draw comes from a fresh 4/4/4 deck
        return {v: n / total for v, n in self.left.items()}
