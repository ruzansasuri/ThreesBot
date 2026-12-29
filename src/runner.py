"""Play games without the CLI, so bots can be run and compared. The bots are in src/bots/."""
import json
import random
import re
import statistics
import time
from collections import Counter
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import Callable, Dict, Iterator, List

from src.board import Board
from src.bots import BOTS, Bot
from src.enums import Directions, GameState
from src.game import GameEngine
from src.logs import Logs
from src.tile import Tile


def play_game(bot: Bot, max_moves: int = 100_000) -> Dict:
    """Play one game to the end and return its result, plus the starting board and turns to replay it.
    A turn is tile + direction + position: "2L0" = swiped left, a 2 appeared in row 0.
    For up/down the position is the column."""
    game = GameEngine()
    game.setup_initial_state()

    info = game.get_game_info()
    start = str(game.get_board())
    turns = []
    while info["state"] == GameState.ONGOING and info["moves"] < max_moves:
        direction = bot.choose(info)
        result = info["next_moves"].get(direction)
        if not game.make_move(direction):
            raise ValueError(f"Bot chose an illegal move: {direction}")
        info = game.get_game_info()

        # the swipe empties every spawn cell, so the one now filled is the new tile
        row, col = next((r, c) for r, c in result.spawn_cells if not info["board"][r][c].is_empty())
        position = col if direction in (Directions.UP, Directions.DOWN) else row
        turns.append(f"{info['board'][row][col]}{direction.name[0]}{position}")

    max_tile = max(tile.get_value() for row in info["board"] for tile in row)
    return {
        "score": info["score"],
        "moves": info["moves"],
        "max_tile": max_tile,
        "state": info["state"].name,
        "start": start,
        "turns": " ".join(turns),
    }


def replay(start: str, turns: str) -> Iterator[str]:
    """Recreate a logged game: yield the starting board, then the board after each turn."""
    board = Board()
    board.set_grid([[Tile(int(value)) for value in row.split()] for row in start.split("/")])
    yield str(board)
    for turn in turns.split():
        tile, letter, position = re.fullmatch(r"(\d+)([LRUD])(\d+)", turn).groups()
        direction = next(d for d in Directions if d.name[0] == letter)
        result = board.find_turn(direction)
        board.set_grid(result.grid)
        axis = 1 if direction in (Directions.UP, Directions.DOWN) else 0
        row, col = next(cell for cell in result.spawn_cells if cell[axis] == int(position))
        board.set_tile(row, col, Tile(int(tile)))
        yield str(board)


def run_games(bot_class: Callable[[], Bot], n: int = 10, seed: int | None = None,
              on_game: Callable[[Dict], None] | None = None,
              minutes: float | None = None) -> List[Dict]:
    """Play up to n games, each with a new bot of bot_class. A seed makes the runs repeatable.
    on_game is called with each result as soon as that game finishes.
    minutes stops starting new games once the time is up; a game in progress always finishes."""
    if seed is not None:
        random.seed(seed)
    deadline = time.monotonic() + minutes * 60 if minutes else None
    results = []
    for _ in range(n):
        if deadline and time.monotonic() >= deadline:
            break
        start = time.monotonic()
        result = play_game(bot_class())
        result["seconds"] = round(time.monotonic() - start, 1)
        results.append(result)
        if on_game:
            on_game(result)
    return results


def summarize(results: List[Dict], max_rows: int = 20) -> str:
    if not results:
        return "no games finished"
    scores = [r["score"] for r in results]
    lines = []
    if len(results) <= max_rows:
        lines.append(f"{'game':>4} {'score':>7} {'moves':>6} {'max':>5}  state")
        for i, r in enumerate(results, 1):
            lines.append(f"{i:>4} {r['score']:>7} {r['moves']:>6} {r['max_tile']:>5}  {r['state']}")
    lines.append(f"{len(results)} games · mean score {statistics.mean(scores):.0f} · "
                 f"median {statistics.median(scores):.0f} · best {max(scores)} · worst {min(scores)}")
    tiles = Counter(r["max_tile"] for r in results)
    lines.append("largest tile: " + " · ".join(
        f"{t}: {c} ({c / len(results):.1%})" for t, c in sorted(tiles.items())))
    return "\n".join(lines)


RUNS_DIR = Path(__file__).resolve().parent.parent / "runs"


class RunFile:
    """The output of one bot run: a settings line, then one line per finished game."""

    def __init__(self, strategy: str, seed: int, games: int, minutes: float | None,
                 depth: int | None = None):
        now = datetime.now()
        RUNS_DIR.mkdir(exist_ok=True)
        suffix = f"_depth{depth}" if depth else ""
        name = f"{now:%Y-%m-%d_%H-%M-%S}_{strategy}{suffix}_seed{seed}"
        self.path = RUNS_DIR / f"{name}.jsonl"
        copy = 2
        while self.path.exists():  # never overwrite: add _2, _3, ...
            self.path = RUNS_DIR / f"{name}_{copy}.jsonl"
            copy += 1
        self._file = self.path.open("w", buffering=1)    # kept open; every line is written immediately
        self.save({"time": now.isoformat(timespec="seconds"), "strategy": strategy,
                   "seed": seed, "games": games, "minutes": minutes, "depth": depth})

    def save(self, data: Dict) -> None:
        self._file.write(json.dumps(data) + "\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Play Threes games with a bot strategy.")
    parser.add_argument("-n", "--games", type=int, default=10, help="number of games to play")
    parser.add_argument("-s", "--strategy", choices=BOTS.keys(), default="random", help="which bot plays")
    parser.add_argument("--seed", type=int, default=None, help="repeat the same games")
    parser.add_argument("--minutes", type=float, default=None,
                        help="stop starting new games after this long; the current game still finishes")
    parser.add_argument("--depth", type=int, default=None, help="how many moves ahead expectimax looks")
    parser.add_argument("--debug", action="store_true", help="write the game's debug log to logs/")
    parser.add_argument("--replay", metavar="LINE", help="replay one game, given its line from a run file")
    args = parser.parse_args()
    if args.replay:
        game = json.loads(args.replay)
        for turn, board in zip(["start"] + game["turns"].split(), replay(game["start"], game["turns"])):
            print(f"{turn:>5}  {board}")
        raise SystemExit
    if args.debug:
        Logs().start()
    seed =args.seed if args.seed is not None else random.randrange(2**32)

    run = RunFile(args.strategy, seed, args.games, args.minutes, args.depth)
    bot = partial(BOTS[args.strategy], depth=args.depth) if args.depth else BOTS[args.strategy]
    done: List[Dict] = []

    def record(result: Dict) -> None:
        run.save(result)
        done.append(result)

    try:
        run_games(bot, n=args.games, seed=seed,
                  on_game=record, minutes=args.minutes)
    except KeyboardInterrupt:
        print("interrupted: the game in progress was not saved")
    print(summarize(done))
    print(f"{len(done)} games saved to {run.path}")
