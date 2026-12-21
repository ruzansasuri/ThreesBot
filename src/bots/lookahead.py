"""What-if moves on copies of a board. Never touches the real game."""
from src.board import Board, Grid, MoveResult
from src.enums import Directions
from src.tile import Tile


class Lookahead:
    def __init__(self):
        self._board = Board()  # only used to run find_turn on copies

    def moves(self, grid: Grid) -> dict[Directions, MoveResult]:
        """Each legal direction's result for this grid."""
        results = {d: self._board.find_turn(d, grid) for d in Directions}
        return {d: r for d, r in results.items() if r is not None}

    def place(self, grid: Grid, cell: tuple[int, int], tile: Tile) -> Grid:
        """A copy of grid with tile at cell."""
        new = [row[:] for row in grid]
        new[cell[0]][cell[1]] = tile
        return new
