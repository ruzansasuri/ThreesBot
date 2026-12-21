"""Ways a bot can score a board. Each function takes whatever it needs and returns a number."""
from collections import Counter

from src.board import Grid
from src.enums import Directions


def empty_cells(grid: Grid) -> int:
    """How many cells are empty."""
    return sum(tile.is_empty() for row in grid for tile in row)


def space_score(grid: Grid) -> int:
    """Empty cells, plus neighbours that could merge next turn."""
    lines = [*grid, *zip(*grid)]    # rows, then columns
    pairs = sum(a.can_merge(b) for line in lines for a, b in zip(line, line[1:]))
    return empty_cells(grid) + pairs


def highest_merge(before: Grid, after: Grid) -> int:
    """Biggest merged tile: the largest value there is more of after the move."""
    def count(grid):
        return Counter(tile.get_value() for row in grid for tile in row)
    return max(count(after) - count(before), default=0)


def densest_corner(before: Grid, direction: Directions) -> bool:
    """Whether the move pushes towards the quarter with the highest total."""
    def total(rows, cols):
        return sum(before[r][c].get_value() for r in rows for c in cols)
    quarters = {
        (Directions.UP, Directions.LEFT): total((0, 1), (0, 1)),
        (Directions.UP, Directions.RIGHT): total((0, 1), (2, 3)),
        (Directions.DOWN, Directions.LEFT): total((2, 3), (0, 1)),
        (Directions.DOWN, Directions.RIGHT): total((2, 3), (2, 3)),
    }
    return direction in max(quarters, key=quarters.get)
