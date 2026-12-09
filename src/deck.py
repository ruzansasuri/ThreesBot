import random

from src.tile import Tile
from src.logs import Logs, LEVELS


logs = Logs()

class Deck:
    """A class representing a deck of tiles in Threes!."""
    _tiles = None

    def get_initial_state(self):
        self.new_deck(3)
        ini_board = [Tile(x + 1) for x in range(3)]
        self.shuffle()
        for _ in range(6):
            ini_board.append(self._tiles.pop())
        return ini_board


    def shuffle(self):
        random.shuffle(self._tiles)

    def draw_tile(self):
        if not self._tiles:
            logs.getWarning("No more tiles to draw. New deck.")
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
    logs.getInfo(f"Board: {deck.get_initial_state()}")
    logs.getInfo(f"Deck: {deck}")
    # logs.getInfo(f"one tile: {deck}")

if __name__ == "__main__":
    logs.setLevel(LEVELS.DEBUG)
    main()