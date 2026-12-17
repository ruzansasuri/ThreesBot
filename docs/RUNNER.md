# Runner

`src/runner.py` plays games without the CLI, for example `python -m src.runner -n 100 -s random --seed 1 --minutes 30`.

- **Split:** the runner gets the game info, passes it to the bot, plays the direction it returns and records the run. The bot only decides the move.
- **Bots:** a bot is a function that takes `get_game_info()` and returns a direction. Each category has its own file in `src/bots/`, and `BOTS` in `src/bots/__init__.py` lists the names that `-s` accepts. Tied moves are broken at random; if two quarters tie in `densest_corner`, the first one listed in the code wins.
  - `random` (random.py): any legal move.
  - `most_merges` (greedy.py): the most merges, counted as the most empty cells.
  - `highest_merge` (greedy.py): the biggest merged tile.
  - `most_space` (greedy.py): the most empty cells plus neighbouring pairs that could merge.
  - `densest_corner` (greedy.py): towards the quarter of the board with the highest total; anything else only when stuck.
- **Bot checks (2026-12-14):** `random` plays the same games as before the bots moved out of the runner (5 games, same seed, identical run files apart from the timestamp). Each greedy bot's choice was right in every turn checked by hand from replayed games: 5 for `most_merges`, 3 for `highest_merge`, 2 for `most_space` and one whole game (41 moves) for `densest_corner`.
- **Run file (the bot's output):** `RunFile` writes `runs/<date>_<time>_<strategy>.jsonl`. The first line holds the run settings, including the seed (one per run, picked at random if `--seed` isn't given). One line is added per finished game, so an interrupted game is never saved. `runs/` is ignored by git.
- **Game logs (debugging):** `Logs` writes `logs/<date>_<time>.log`. Bot runs write none unless `--debug` is passed. Playing in the CLI always writes one unless `--silent` is passed. `logs/` is ignored by git.
- **Turns:** each game stores its starting board (`start`) and its `turns`. A turn is tile + direction + position: `2L0` = swiped left, a 2 appeared in row 0. For up/down the position is the column.
- **Replay:** `python -m src.runner --replay '<one game's line from a run file>'` prints the board after every turn. It uses `replay(start, turns)`, which yields the starting board, then the board after each turn. Verified 2026-12-14 over 5,000 random games (212,454 turns) with no differences. Run files from before that date have no turns. Changing `find_turn` can make older games replay differently.
- **Random baseline (2026-12-11, 364,735 games):** mean score 286, median 225, best 3,129. The largest tile was 96 in 4.3% of games and 192 in 84 games.
- **First bot comparison (2026-12-14, 1,000 games each, seed 1):**

  | Bot | Median | Mean | Best | Reached 96 | Reached 192 | Reached 384 |
  |---|---|---|---|---|---|---|
  | `random` | 213 | 283 | 1,149 | 4.5% | 0% | 0% |
  | `densest_corner` | 363 | 457 | 3,279 | 16.0% | 0.6% | 0% |
  | `most_merges` | 429 | 554 | 2,727 | 26.3% | 1.2% | 0% |
  | `highest_merge` | 432 | 547 | 2,988 | 26.5% | 1.0% | 0% |
  | `most_space` | 1,164 | 1,544 | 8,913 | 78.5% | 27.2% | 1.6% |
