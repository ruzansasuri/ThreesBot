"""Expectimax: looks depth moves ahead, averaging over random tiles, and plays the best move."""
import copy
import random

from src.bots import scoring
from src.bots.bot import Bot
from src.bots.deck_counter import DeckCounter
from src.bots.lookahead import Lookahead
from src.tile import Tile


class ExpectimaxBot(Bot):
    def __init__(self, depth=2, score=scoring.space_score):
        self.depth = depth
        self.score = score
        self.lookahead = Lookahead()
        self.counter = DeckCounter()

    def choose(self, info):
        self.track_deck(info)
        best_move, depth = None, 1
        while self.keep_going(depth):  # Y later: only this condition changes
            best_move = self.best_move(info, depth)
            depth += 1
        return best_move

    def keep_going(self, depth):
        return depth <= self.depth

    def track_deck(self, info):
        """First turn: count the 9 starting tiles. Every turn: count the preview if it came from the deck."""
        if info["moves"] == 0:
            self.counter.fill()
            for row in info["board"]:
                for tile in row:
                    if not tile.is_empty():
                        self.counter.remove(tile.get_value())
        preview = info["next_tiles"]
        if len(preview) == 1 and preview[0].get_value() <= 3:
            self.counter.remove(preview[0].get_value())

    def best_move(self, info, depth):
        """Rate every legal move; return the best. Ties are broken at random."""
        preview = info["next_tiles"]
        tiles = [(tile, 1 / len(preview), self.counter) for tile in preview]  # already counted
        ratings = {d: self.rate_tile_drop(result, tiles, depth)
                   for d, result in info["next_moves"].items() if result is not None}
        best = max(ratings.values())
        return random.choice([d for d, r in ratings.items() if r == best])

    def rate_tile_drop(self, result, tiles, depth):
        """The game's turn: average over every spawn cell and every possible tile."""
        total = 0
        for cell in result.spawn_cells:
            for tile, chance, deck in tiles:
                board = self.lookahead.place(result.grid, cell, tile)
                total += chance * self.rate_board(board, deck, depth - 1)
        return total / len(result.spawn_cells)

    def rate_board(self, board, deck, depth):
        """Your turn: the best of your moves from here, or the board's score once depth runs out."""
        if depth == 0:
            return self.score(board)
        moves = self.lookahead.moves(board)
        if not moves:
            return 0  # game over
        tiles = self.unknown_tiles(deck)
        return max(self.rate_tile_drop(result, tiles, depth) for result in moves.values())

    def unknown_tiles(self, deck):
        """Each tile the deck could deal next: (tile, chance, the deck after dealing it)."""
        left = deck.remaining()
        total = sum(left.values())  # never 0: the counter refills itself
        tiles = []
        for value, count in left.items():
            if count:
                branch = copy.deepcopy(deck)
                branch.remove(value)
                tiles.append((Tile(value), count / total, branch))
        return tiles
