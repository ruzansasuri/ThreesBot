import random

from src.tile import Tile
from src.logs import Logs


logs = Logs()

class Deck:
    """A class representing a deck of tiles in Threes!."""

    def __init__(self):
        self._tiles = []

    def get_initial_state(self):
        """The 9 starting tiles, dealt from a normal 12-card deck. The 3 left over are the first previews."""
        self.new_deck()
        self.shuffle()
        return [self._tiles.pop() for _ in range(9)]


    def shuffle(self):
        random.shuffle(self._tiles)

    def draw_tile(self):
        if not self._tiles:
            logs.debug("No more tiles to draw. New deck.")
            self.new_deck()
            self.shuffle()
        return self._tiles.pop()
    
    # def add_tile(self, tile):
    #     self._tiles.append(tile)

    def is_empty(self):
        return len(self._tiles) == 0

    def new_deck(self, each_count=4):
        self._tiles = []
        for _ in range(each_count):
            self._tiles.append(Tile(1))
        for _ in range(each_count):
            self._tiles.append(Tile(2))
        for _ in range(each_count):
            self._tiles.append(Tile(3))
    
    def getTiles(self):
        if self._tiles is None:
            return "None"
        return self._tiles

    def __str__(self):
        # Calls valuey.__str__() on each item and joins them
        formatted_items = ", ".join(str(item) for item in self._tiles)
        return f"[{formatted_items}]"
    
def main():
    deck = Deck()
    logs.info(f"Board: {deck.get_initial_state()}")
    logs.info(f"Deck: {deck}")
    # logs.info(f"one tile: {deck}")

if __name__ == "__main__":
    logs.start()
    main()