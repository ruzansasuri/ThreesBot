import random
from typing import List, Tuple

from src.board import Board, NextMoves
from src.enums import Directions, GameState
from src.logs import Logs
from src.tile import Tile
from src.deck import Deck

logs = Logs()

class GameEngine:
    _board: Board = None
    _deck = None
    _next_tile = None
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

        new_grid = self._next_moves.get(direction)   # the precomputed result for this direction
        if new_grid is None:                         # nothing would move, or a bad direction
            return False

        self._board.set_grid(new_grid)               # this result becomes the real board
        self._moves += 1
        self._add_new_tile(direction)                # place the previewed tile, draw the next one
        self._update_score()
        self._check_game_state()                     # win check
        self._refresh_next_moves()                   # results for the next turn; sets GAME_OVER if none
        return True

    def _refresh_next_moves(self):
        """Work out every direction's result; the game is over if none of them do anything."""
        self._next_moves = self._board.get_next_moves()
        if all(grid is None for grid in self._next_moves.values()):
            self._state = GameState.GAME_OVER
    
    def setup_initial_state(self):
        """Place starting tiles on board (typically 9 tiles: four 1s, four 2s, one 3)."""
        if self._board is not None and self._deck is not None:
            start_tiles = self._deck.get_initial_state()
            self._board.set_start_tiles(start_tiles)
            self._next_tile = self._deck.draw_tile()
            self._state = GameState.ONGOING
            self._update_score()
            self._refresh_next_moves() 
        else:
            logs.getError("Board not initialized")


    def _add_new_tile(self, direction):
        """Place the previewed next tile on the opposite edge from the move direction,
        then generate the following preview."""
        empty_tiles = self._get_spawn_positions(direction)
        if len(empty_tiles) > 0 :
            row, col = random.choice(empty_tiles)

            # Place the tile that was previewed before this move
            self._board.set_tile(row, col, self._next_tile)

            # Pick the tile to preview for the next move
            self._next_tile = self._deck.draw_tile()

            return True  # Successfully added tile
        return False  # No space available; keep the same preview

    def _get_spawn_positions(self, direction: Directions) -> List[Tuple[int, int]]:
        """Get valid positions where new tiles can spawn based on move direction."""
        # New tiles spawn on the opposite edge of the move direction
        if direction == Directions.UP:
            return self._board.get_empty_positions_on_edge('bottom')
        elif direction == Directions.DOWN:
            return self._board.get_empty_positions_on_edge('top')
        elif direction == Directions.LEFT:
            return self._board.get_empty_positions_on_edge('right')
        elif direction == Directions.RIGHT:
            return self._board.get_empty_positions_on_edge('left')
        return []
    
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
        """Return dict with current score, moves, state, next tile, board."""
        if self._board is None:
            logs.getError("Board not initialized")
            return None

        return {
            "score": self._score,
            "moves": self._moves,
            "state": self._state,
            "next_tile": self._next_tile
        }
    
    def reset_game(self):
        """Clear board and reset state for new game."""
        self._board.reset()
        self._score = 0
        self._moves = 0
        self._state = GameState.ONGOING
        self._next_tile = None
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