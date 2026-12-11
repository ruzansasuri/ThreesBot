import random
from typing import List, Tuple

from src.board import Board, NextMoves
from src.enums import Directions, GameState
from src.logs import Logs
from src.tile import Tile
from src.deck import Deck

logs = Logs()

BONUS_MIN_MAX_TILE = 48     # bonus tiles start once the board has a 48
BONUS_CHANCE = 1 / 21       # chance the next tile is a bonus instead of a deck card
BONUS_HINT_SIZE = 3         # the preview shows up to 3 possible bonus values

class GameEngine:
    _board: Board = None
    _deck = None
    _next_tiles = None          # choices for the next tile: [tile], or up to 3 possible bonus tiles
    _score = 0
    _state = 0
    _moves = 0
    _next_moves: NextMoves = None

    def __init__(self, length=4, width=4):
        """Initialize game with board and tile class, set up initial state."""
        self._board = Board(length, width)
        self._deck = Deck()
            
    def make_move(self, direction: Directions):
        """
        Attempt to make a move in the given direction.

        Args:
            direction: Direction to move
            
        Returns:
            bool: True if move was successful, False otherwise
        """
        if self._state != GameState.ONGOING:
            return False

        result = self._next_moves.get(direction)     # the precomputed result for this direction
        if result is None:                           # nothing would move, or a bad direction
            return False

        self._board.set_grid(result.grid)            # this result becomes the real board
        self._moves += 1
        self._add_new_tile(result.spawn_cells)       # place the previewed tile in a moved line, draw the next one
        self._update_score()
        self._check_game_state()                     # win check
        self._refresh_next_moves()                   # results for the next turn; sets GAME_OVER if none
        return True

    def _refresh_next_moves(self):
        """Work out every direction's result; the game is over if none of them do anything."""
        self._next_moves = self._board.get_next_moves()
        if all(result is None for result in self._next_moves.values()):
            self._state = GameState.GAME_OVER
    
    def setup_initial_state(self):
        """Place starting tiles on board (typically 9 tiles: four 1s, four 2s, one 3)."""
        if self._board is not None and self._deck is not None:
            start_tiles = self._deck.get_initial_state()
            self._board.set_start_tiles(start_tiles)
            self._draw_next_tile()
            self._state = GameState.ONGOING
            self._update_score()
            self._refresh_next_moves() 
        else:
            logs.getError("Board not initialized")


    def _add_new_tile(self, spawn_cells: List[Tuple[int, int]]):
        """Place the previewed next tile at the far end of a randomly chosen line that moved,
        then draw the following preview."""
        row, col = random.choice(spawn_cells)

        # Place one of the previewed choices (only one unless it's a bonus)
        self._board.set_tile(row, col, random.choice(self._next_tiles))

        # Pick the tile to preview for the next move
        self._draw_next_tile()

    def _draw_next_tile(self):
        """Set the choices for the next tile.
        Once the board has a 48, 1 in 21 draws is a bonus (up to 3 possible values);
        otherwise a single deck card. The deck is untouched on bonus draws."""
        max_tile = self._board.get_max_tile()
        if max_tile >= BONUS_MIN_MAX_TILE and random.random() < BONUS_CHANCE:
            self._next_tiles = self._bonus_choices(max_tile)
        else:
            self._next_tiles = [self._deck.draw_tile()]

    @staticmethod
    def _bonus_choices(max_tile: int) -> List[Tile]:
        """Up to 3 consecutive bonus values from 6 to max_tile / 8; the tile placed is one of them.
        48 -> [6], 96 -> [6, 12], 384 -> 3 in a row from [6, 12, 24, 48]."""
        values = []
        value = 6
        while value <= max_tile // 8:
            values.append(value)
            value *= 2
        if len(values) > BONUS_HINT_SIZE:
            start = random.randint(0, len(values) - BONUS_HINT_SIZE)
            values = values[start:start + BONUS_HINT_SIZE]
        return [Tile(v) for v in values]

    def _update_score(self):
        """Update the current score based on board state."""
        # Score is typically sum of all tiles >= 3
        total = 0
        for tile in self._board.get_all_tiles():
            if tile:
                value = tile.get_value()
                if value >= 3:
                    # Threes scoring: 3^(log2(value/3) + 1)
                    if value == 3:
                        total += 3
                    else:
                        # For merged tiles: 6, 12, 24, etc.
                        power = (value // 3).bit_length() - 1
                        total += 3 ** (power + 1)
        
        self._score = total

    def _check_game_state(self):
        """Check if the game is won. Game over is handled by _refresh_next_moves."""
        max_tile = max((tile.get_value() for tile in self._board.get_all_tiles()), default=0)
        if max_tile >= 6144:  # Adjust this threshold as needed
            self._state = GameState.WON
    
    def get_game_info(self):
        """Everything a player or bot needs to choose a move.

        Returns a dict with:
            board:      copy of the current grid (list of rows of Tile)
            next_tiles: what the next move may place: [tile] normally, or up to 3 possible bonus tiles
            next_moves: Directions -> MoveResult (grid + spawn_cells), or None if that direction does nothing
            score, moves, state
        """
        if self._board is None:
            logs.getError("Board not initialized")
            return None

        return {
            "board": self._board.get_grid(),
            "next_tiles": self._next_tiles,
            "next_moves": self._next_moves,
            "score": self._score,
            "moves": self._moves,
            "state": self._state,
        }
    
    def reset_game(self):
        """Clear board and reset state for new game."""
        self._board.reset()
        self._score = 0
        self._moves = 0
        self._state = GameState.ONGOING
        self._next_tiles = None
        self.setup_initial_state()

    def display(self):
        self._board.print_board()

    def parse_move_lrud(self, move):
        """Convert user input to Direction enum."""
        move_map = {
            'l': (Directions.LEFT, 'Left'),
            'r': (Directions.RIGHT, 'Right'), 
            'u': (Directions.UP, 'Up'),
            'd': (Directions.DOWN, 'Down')
        }
        return move_map.get(move) or (None, None)

def main():
    game = GameState()
    game.printCurrentState()
    logs.getInfo(game.generate_next_tile())
    # game.start()

if __name__ == "__main__":
    main()