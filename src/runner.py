"""Play games without the CLI, so bots can be run and compared.

A policy is any function that takes get_game_info() and returns a Directions value.
"""
import json
import random
import statistics
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, List

from src.enums import Directions, GameState
from src.game import GameEngine

Policy = Callable[[dict], Directions]


def random_policy(info: dict) -> Directions:
    """Baseline: pick any legal move."""
    legal = [d for d, result in info["next_moves"].items() if result is not None]
    return random.choice(legal)


def play_game(policy: Policy, max_moves: int = 100_000) -> Dict:
    """Play one game to the end and return its result."""
    game = GameEngine()
    game.setup_initial_state()

    info = game.get_game_info()
    while info["state"] == GameState.ONGOING and info["moves"] < max_moves:
        direction = policy(info)
        if not game.make_move(direction):
            raise ValueError(f"Policy chose an illegal move: {direction}")
        info = game.get_game_info()

    max_tile = max(tile.get_value() for row in info["board"] for tile in row)
    return {
        "score": info["score"],
        "moves": info["moves"],
        "max_tile": max_tile,
        "state": info["state"].name,
    }


def run_games(policy: Policy, n: int = 10, seed: int | None = None,
              on_game: Callable[[Dict], None] | None = None,
              minutes: float | None = None) -> List[Dict]:
    """Play up to n games with the same policy. A seed makes the runs repeatable.
    on_game is called with each result as soon as that game finishes.
    minutes stops starting new games once the time is up; a game in progress always finishes."""
    if seed is not None:
        random.seed(seed)
    deadline = time.monotonic() + minutes * 60 if minutes else None
    results = []
    for _ in range(n):
        if deadline and time.monotonic() >= deadline:
            break
        result = play_game(policy)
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


def start_log(strategy: str, seed: int | None, games: int, minutes: float | None) -> Path:
    """Create runs/<date>_<time>_<strategy>.jsonl with the run settings as its first line."""
    now = datetime.now()
    RUNS_DIR.mkdir(exist_ok=True)
    path = RUNS_DIR / f"{now:%Y-%m-%d_%H-%M-%S}_{strategy}.jsonl"
    header = {"time": now.isoformat(timespec="seconds"), "strategy": strategy,
              "seed": seed, "games": games, "minutes": minutes}
    path.write_text(json.dumps(header) + "\n")
    return path


def log_game(path: Path, result: Dict) -> None:
    """Append one finished game as a single line. A game cut off mid-play never reaches here."""
    with path.open("a") as f:
        f.write(json.dumps(result) + "\n")


POLICIES: Dict[str, Policy] = {
    "random": random_policy,
}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Play Threes games with a bot strategy.")
    parser.add_argument("-n", "--games", type=int, default=10, help="number of games to play")
    parser.add_argument("-s", "--strategy", choices=POLICIES.keys(), default="random", help="which bot plays")
    parser.add_argument("--seed", type=int, default=None, help="repeat the same games")
    parser.add_argument("--minutes", type=float, default=None,
                        help="stop starting new games after this long; the current game still finishes")
    args = parser.parse_args()

    path = start_log(args.strategy, args.seed, args.games, args.minutes)
    done: List[Dict] = []

    def record(result: Dict) -> None:
        log_game(path, result)
        done.append(result)

    try:
        run_games(POLICIES[args.strategy], n=args.games, seed=args.seed,
                  on_game=record, minutes=args.minutes)
    except KeyboardInterrupt:
        print("interrupted: the game in progress was not logged")
    print(summarize(done))
    print(f"{len(done)} games logged to {path}")
