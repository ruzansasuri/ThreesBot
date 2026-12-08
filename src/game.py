import random
from typing import List, Tuple
from src.board import Board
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
    _moves = 0
    _state = 0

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

        # Check if move is valid
        valid = self._is_valid_move(direction)
        if not valid:
            return False
        
        # Perform the move
        moved = self._execute_move(direction)
        if moved:
            self._moves += 1
            self._add_new_tile(direction)
            self._update_score()
            self._check_game_state()
            return True

        return False
    
    def setup_initial_state(self):
        """Place starting tiles on board (typically 9 tiles: four 1s, four 2s, one 3)."""
        if self._board is not None and self._deck is not None:
            self._board.set_start_tiles()
            self._next_tile = self._deck.draw_next_tile()
            self._state = GameState.ONGOING
            self._next_tile = self._generate_next_tile_chance()
        else:
            logs.getError("Board not initialized")

    def _generate_next_tile_chance(self):
        if len(self._deck) == 0:
            self._deck = []
        tile = random.choices(
            population=[1, 2, 3],
            weights=[0.245, 0.245, 0.01],
            k=1
        )[0]
        return tile
    
    def _get_next_tile_value_adaptive(self):
        """Adaptive tile generation based on board state."""
        # Count existing 1s and 2s
        ones, twos = self._board.count_ones_twos()
        
        # Adjust probabilities to maintain balance
        if ones > twos * 2:  # Too many 1s
            return 2
        elif twos > ones:    # Too many 2s  
            return 1
        else:
            # Default weighted random
            return self._generate_next_tile_chance()
    
    def _generate_next_tile_value(self):
        new_tile_value = self._get_next_tile_value_adaptive()
        return new_tile_value
    
    def _is_valid_move(self, direction):
        """Check if any tiles can move/merge in given direction."""
        return self._board.can_move(direction)

    def _execute_move(self, direction: Directions) -> bool:
        """Execute the move and return if anything actually moved."""
        return self._board.move(direction)
    
    def _add_new_tile(self, direction):
        """Place the previewed next tile on the opposite edge from the move direction,
        then generate the following preview."""
        empty_tiles = self._get_spawn_positions(direction)
        if len(empty_tiles) > 0 :
            row, col = random.choice(empty_tiles)

            # Place the tile that was previewed before this move
            self._board.set_tile(row, col, Tile(self._next_tile))

            # Pick the tile to preview for the next move
            self._next_tile = self._generate_next_tile_value()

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
        
        self.score = total
    
    def _check_game_state(self):
        """Check if the game is over or won."""
        if self._board.is_full() and not self._has_valid_moves():
            self.state = GameState.GAME_OVER
        
        # Optional: Check for win condition (e.g., reaching 6144 tile)
        max_tile = max((tile.get_value() for tile in self._board.get_all_tiles() if tile), default=0)
        if max_tile >= 6144:  # Adjust this threshold as needed
            self.state = GameState.WON

    def _has_valid_moves(self) -> bool:
        """Check if any valid moves remain."""
        for direction in Directions:
            if self._is_valid_move(direction):
                return True
        return False
    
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