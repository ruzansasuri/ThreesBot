import random
from dataclasses import dataclass
from typing import Dict, List, Tuple

from src.enums import GameState
from src.enums import Directions
from src.logs import LEVELS, Logs
from src.tile import Tile, EMPTY

Grid = List[List[Tile]]


@dataclass(frozen=True)
class MoveResult:
    """Outcome of one swipe: the board after it, and where the next tile may spawn
    (the far-end cell of every line that moved)."""
    grid: Grid
    spawn_cells: List[Tuple[int, int]]


NextMoves = Dict[Directions, MoveResult | None]

logs = Logs()


class Board:
    _board = None
    _lenght = None
    _width = None

    def __init__(self, length=4, width=4) -> None:
        self._board = [[EMPTY for _ in range(width)] for _ in range(length)] # Initialize an empty board 
        self._numTiles = 0
        self.length = length
        self.width = width

    def reset(self) -> None:
        self.force_state([[0 for _ in range(self.width)] for _ in range(self.length)])

    def force_state(self, state) -> bool:
        if len(state) != self.length or any(len(row) != self.width for row in state):
            return False
        self._board = state
        self._numTiles = sum(1 for row in state for cell in row if not cell.is_empty())
        return True
    
    def set_start_tiles(self, initial_tiles: List[Tile]) -> bool:
        for tile in initial_tiles:
            random_pos = (random.randint(0, self.length - 1), random.randint(0, self.width - 1))
            while self.is_occupied(*random_pos):
                random_pos = (random.randint(0, self.length - 1), random.randint(0, self.width - 1))
            self.set_tile(random_pos[0], random_pos[1], tile)

        self._numTiles = len(initial_tiles)
        return True
    
    def get_tile(self, row, col) -> Tile:
        if not self._is_valid_position(row, col):
            return None
        return self._board[row][col]
    
    def is_occupied(self, row, col) -> bool:
        if self._is_valid_position(row, col) is False:
            logs.getError(f"is_occupied: Coordinates ({row}, {col}) out of bounds")
            return False
        return self._board[row][col] is not None and not self._board[row][col].is_empty()
    
    def set_tile(self, row, col, tile: Tile = None) -> bool:
        if not self._is_valid_position(row, col):
            logs.getError(f"set_tile: Coordinates ({row}, {col}) out of bounds")
            return False
        if self.is_occupied(row, col):
            logs.getWarning(f"set_tile: Position ({row}, {col}) is already occupied")
            return False
        self._board[row][col] = tile
        self._numTiles += 1
        return True
    
    def count_ones_twos(self):
        ones = sum(1 for row in self._board for tile in row if tile.get_value() == 1)
        twos = sum(1 for row in self._board for tile in row if tile.get_value() == 2)
        return ones, twos
    
    def can_move(self, direction: Directions) -> bool:
        # Check if any move is possible in the given direction
        for row in range(len(self._board)):
            for col in range(len(self._board[row])):
                tile = self.get_tile(row, col)
                # Skip empty cells
                if not tile or tile.is_empty():
                    continue
                
                # Check if this tile can move in the given direction
                if self._can_tile_move(row, col, direction):
                    return True
        
        return False
    
    def _can_tile_move(self, row, col, direction: Directions):
        """
        Check if a specific tile can move in the given direction.
        
        Args:
            row, col: Position of the tile
            direction: Direction to check
            
        Returns:
            bool: True if tile can move
        """
        current_tile = self.get_tile(row, col)
        
        # Get the next position in the direction
        next_row, next_col = row - direction.value[0], col - direction.value[1]  
        
        # If next position is out of bounds, can't move
        if not self._is_valid_position(next_row, next_col):
            return False
        
        next_tile = self.get_tile(next_row, next_col)
        
        # Can move if next position is empty
        if next_tile.is_empty():
            return True
        
        # Can move if tiles can merge (Threes rules)
        return self._can_tiles_merge(current_tile, next_tile)
    
    def _can_tiles_merge(self, tile1: Tile, tile2: Tile) -> bool:
        if not tile1 or not tile2:
            return False
        return tile1.can_merge(tile2)

    def _is_valid_position(self, row, col):
        return 0 <= row < self.length and 0 <= col < self.width
    
    def merge_tiles(self, tile1: Tile, tile2: Tile) -> Tuple[Tile, Tile]:
        if not tile1 or not tile2:
            return None
        return EMPTY, tile1.merge(tile2)
        
    def move(self, direction: Directions) -> bool:
        """
        Move and merge tiles in the given direction.
        The term next_tile might be confusing. Think of it as a FIFO queue. 
        We start at the beginning and the "next item" will be the one that moves into the current items spot.
        
        Args:
            direction: Direction to move (DIRECTIONS enum)
        Returns:
            bool: True if any tiles moved or merged
        """
        moved = False
        if direction in (Directions.UP, Directions.LEFT):
            primary_range = range(self.length)
            secondary_range = range(self.length)
        else:  # DOWN or RIGHT
            primary_range = range(self.length - 1, -1, -1)
            secondary_range = range(self.length - 1, -1, -1)
        
        logs.getDebug(f"p: {primary_range}, s: {secondary_range}")
        # Process each line (row or column) independently
        for primary_idx in primary_range:
            for secondary_idx in secondary_range:
                # Determine actual row/col based on direction
                if direction in (Directions.UP, Directions.DOWN):
                    row, col = secondary_idx, primary_idx
                else:  # LEFT or RIGHT
                    row, col = primary_idx, secondary_idx
        
                curr_tile = self._board[row][col]
                
                # Find the furthest valid position for this tile
                current_row, current_col = row, col
                
                next_row = current_row + direction.value[0]
                next_col = current_col + direction.value[1]

                
                logs.getDebug(f"r{row}, c{col}")
                logs.getDebug(f"nr{next_row}, nc{next_col}")
                
                if not self._is_valid_position(next_row, next_col):
                    logs.getDebug("nr, nc not valid")
                    continue

                next_tile = self._board[next_row][next_col]
                # Ignore if next tile is empty
                if next_tile.is_empty():
                    logs.getDebug("nr, nc empty")
                    continue

                # Check for movement
                if curr_tile.is_empty() and not next_tile.is_empty():
                    self._board[current_row][current_col] = self._board[next_row][next_col]
                    self._board[next_row][next_col] = EMPTY
                    moved = True
                    logs.getDebug("moved without merge")
                
                # Check for merge
                if curr_tile.can_merge(next_tile):
                    print(curr_tile.get_value(), next_tile.get_value())
                    self._board[current_row][current_col] = curr_tile.merge(next_tile)
                    next_tile = EMPTY
                    self._board[next_row][next_col] = next_tile
                    moved = True
                    logs.getDebug(f"merged into {curr_tile}")

        if moved:
            logs.getInfo(f"Board changed after moving {direction.name}")
        else:
            logs.getWarning(f"No tiles moved when moving {direction.name}")

        return moved

    def get_next_moves(self) -> NextMoves:
        """Play out every direction. Value is a MoveResult, or None if that direction does nothing."""
        next_moves = {}
        for direction in Directions:
            next_moves[direction] = self.find_turn(direction)
            logs.getDebug(f"{direction.name}: {next_moves[direction]}")
        return next_moves

    def get_grid(self) -> Grid:
        """A copy of the current board. Tiles are immutable, so copying the rows is enough."""
        return [row[:] for row in self._board]

    def set_grid(self, grid: Grid) -> None:
        self._board = grid
        self._numTiles = sum(1 for row in grid for tile in row if not tile.is_empty())

    def find_turn(self, direction: Directions, grid: Grid=None) -> MoveResult | None:
            """
            Move and merge tiles in the given direction.
            The term next_tile might be confusing. Think of it as a FIFO queue.
            We start at the beginning and the "next item" will be the one that moves into the current items spot.

            Args:
                direction: Direction to move (DIRECTIONS enum)
            Returns:
                MoveResult(grid, spawn_cells) if something moved, None if nothing moved.
                spawn_cells holds the far-end (row, col) of each line that moved.
            """
            grid = [row[:] for row in (grid if grid is not None else self._board)]

            spawn_cells = []
            if direction in (Directions.UP, Directions.LEFT):
                primary_range = range(self.length)
                secondary_range = range(self.length)
            else:  # DOWN or RIGHT
                primary_range = range(self.length - 1, -1, -1)
                secondary_range = range(self.length - 1, -1, -1)
            
            # logs.getDebug(f"p: {primary_range}, s: {secondary_range}")
            # Process each line (row or column) independently
            for primary_idx in primary_range:
                line_moved = False
                for secondary_idx in secondary_range:
                    # Determine actual row/col based on direction
                    if direction in (Directions.UP, Directions.DOWN):
                        row, col = secondary_idx, primary_idx
                    else:  # LEFT or RIGHT
                        row, col = primary_idx, secondary_idx

                    curr_tile = grid[row][col]
                    
                    # Find the furthest valid position for this tile
                    current_row, current_col = row, col
                    
                    next_row = current_row + direction.value[0]
                    next_col = current_col + direction.value[1]
    
                    
                    # logs.getDebug(f"r{row}, c{col}")
                    # logs.getDebug(f"nr{next_row}, nc{next_col}")
                    
                    if not self._is_valid_position(next_row, next_col):
                        # logs.getDebug("nr, nc not valid")
                        continue
    
                    next_tile = grid[next_row][next_col]
                    # Ignore if next tile is empty
                    if next_tile.is_empty():
                        # logs.getDebug("nr, nc empty")
                        continue
    
                    # Check for movement
                    if curr_tile.is_empty() and not next_tile.is_empty():
                        grid[current_row][current_col] = grid[next_row][next_col]
                        grid[next_row][next_col] = EMPTY
                        line_moved = True
                        # logs.getDebug("moved without merge")
                    # Check for merge
                    elif curr_tile.can_merge(next_tile):
                        # print(curr_tile.get_value(), next_tile.get_value())
                        grid[current_row][current_col] = curr_tile.merge(next_tile)
                        next_tile = EMPTY
                        grid[next_row][next_col] = next_tile
                        line_moved = True
                        # logs.getDebug(f"merged into {curr_tile}")

                # After the inner loop, (row, col) is the far end of this line,
                # which the move just emptied: the only place a new tile can enter it.
                if line_moved:
                    spawn_cells.append((row, col))

            return MoveResult(grid, spawn_cells) if spawn_cells else None

    def get_all_tiles(self) -> List[Tile]:
        return [tile for row in self._board for tile in row if tile and not tile.is_empty()]

    def get_max_tile(self) -> int:
        """Value of the largest tile on the board, 0 if empty."""
        return max((tile.get_value() for tile in self.get_all_tiles()), default=0)

    def is_full(self) -> bool:
        return self._numTiles >= self.length * self.width

    def print_board(self, score=None, moves=None) -> None:
        """
        Print a Threes game board with dynamic column width to handle large numbers.
        
        Args:
            board: 4x4 list of lists representing the game board
            score: Optional score to display
            moves: Optional move count to display
        """
        # Find the maximum number of digits needed
        max_value = max(
            tile.get_value() 
            for row in self._board 
            for tile in row
        )   
             
        if max_value == 0:
            cell_width = 3  # Minimum width for empty cells
        else:
            cell_width = max(3, len(str(max_value)))  # At least 3 characters wide
        
        # Print header info if provided
        if score is not None or moves is not None:
            header_parts = []
            if score is not None:
                header_parts.append(f"Score: {score}")
            if moves is not None:
                header_parts.append(f"Moves: {moves}")
            print(" | ".join(header_parts))
        
        # Calculate total board width for borders
        inner_width = cell_width * 4 + 3  # 4 cells + 3 separators
        border = "+" + "=" * inner_width + "+"
        print(border)
        
        # Print each row
        for row in self._board:
            print("|", end="")
            for i, tile in enumerate(row):
                if tile.is_empty():
                    # Empty cell
                    content = " " * cell_width
                else:
                    # Center the number in the cell
                    content = str(tile.get_value()).center(cell_width)
                
                print(content, end="")
                
                # Add separator except for last column
                if i < 3:
                    print("|", end="")
            
            print("|")  # End of row
        
        print(border)
        print()  # Extra line for spacing


############################Tests############################
def forced_states_test():
    print(f"====== FORCED STATES TEST ======")
    states = GameState
    for state in states[:10]:
        print(f"=== {state['name']} ===")
        board = Board()
        board.force_state(state['board'])
        board.print_board(score=12345, moves=67)

def random_start_test():
    print(f"====== RANDOM START TEST ======")
    board = Board()
    board.set_start_tiles()
    print('Game Ready!')
    board.print_board(score=0, moves=0)

def main():
    logs.setLevel(LEVELS.DEBUG)
    # forced_states_test()
    random_start_test()

if __name__ == "__main__":
    main()