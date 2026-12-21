"""Card counting: a record of what's left in the deck. The bot decides when to change it."""


class DeckCounter:
    """A record of the deck: how many 1s, 2s and 3s are left."""

    def __init__(self):
        self._left = {1: 0, 2: 0, 3: 0}  # a deck, starting empty

    def fill(self):
        """A full deck by the rules: four 1s, four 2s, four 3s."""
        self._left = {1: 4, 2: 4, 3: 4}

    def remaining(self):
        """The current deck, as a copy: {1: count, 2: count, 3: count}."""
        return dict(self._left)

    def remove(self, value):
        """Take one tile of this value out of the deck. Taking the last one refills it, as the next card comes from a fresh deck."""
        if self._left.get(value, 0) == 0:
            raise ValueError(f"no {value} left in the deck")
        self._left[value] -= 1
        if sum(self._left.values()) == 0:
            self.fill()
