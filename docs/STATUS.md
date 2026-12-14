# ThreesBot: engine status checklist

**Last reviewed:** 2026-12-14
**Scope:** `src/board.py`, `src/game.py`, `src/deck.py`, `src/tile.py`, `src/logs.py`, `src/runner.py`, `ui/cli.py`

Status key: `[x]` done · `[ ]` open (⚠️ partial, ❌ not started). Locations are given as function names, because line numbers go stale.

### Format

Each item is one checklist entry: `- [ ] <marker> **<ID>** <summary>`, followed by indented detail lines. Each section maps to a table with these columns:

| Section | ID prefix | Table columns | Where each column comes from |
|---|---|---|---|
| 1. Blockers | B- | ID · Issue · Location · Impact · Fix | Summary line; *Resolved:* note |
| 2. Rule conformance | R- | ID · Rule (Threes) · Status · Current behaviour · Required change | Rule = summary; Status = checkbox + ⚠️/❌ (`[x]` = ✅ Done); Current = *Now:* line, or the plain detail line for done items; Required = *Change:* line, or "None" for done items; "(see Q-n)" = related decision |
| 3. Robustness | S- | ID · Issue · Location · Impact · Fix | Issue = summary; Location = file and function in parentheses; Impact = clause after "so"/"which"; Fix = *Fix:* line |
| 4. Technical debt | D- | ID · Item · Location · Action | Item = summary; Location = file and function; Action = italic text at the end |
| 5. Open decisions | Q- | ID · Question · Options | Question = summary; Options = detail line, choices separated by " / " |
| 6. Runner | none | none | Reference only: describes `src/runner.py`, not a checklist |

When an item changes: update its checkbox and marker, its *Now:*/*Change:* lines, and the **Last reviewed** date.

## 1. Blockers

- [x] **B-1** Unfinished statement `self._` (board.py, `set_start_tiles`): the game couldn't start. *Resolved: line removed.*

## 2. Rule conformance

- [x] **R-1** Tiles merge 1+2 and n+n (n ≥ 3), with at most one merge per line per swipe.
  `find_turn` + `Tile.can_merge`.
- [x] **R-2** The next tile spawns on the edge opposite the swipe, **only in lines that moved**.
  `Board.find_turn` returns `MoveResult(grid, spawn_cells)`, where `spawn_cells` holds the far-end `(row, col)` of each line that moved; `GameEngine._add_new_tile` picks one at random (see Q-4). Verified 2026-12-11 over 466 moves (10 random games, seed 1): every spawn landed in an empty far-end cell of a line that moved, with the previewed tile.
- [x] **R-3** Score = Σ 3^(log₂(v/3)+1) over tiles ≥ 3.
  `_update_score` runs in `setup_initial_state` and after each move, so starting 3s count (see Q-1).
- [x] **R-4** The next tile is dealt from the deck and previewed.
  `_draw_next_tile` runs at setup and after each placement. Bonus tiles are the exception (see R-8).
- [x] **R-5** The deck of 12 (4×1, 4×2, 4×3) reshuffles when empty.
  `Deck.draw_tile` rebuilds and shuffles; the refill message is debug level. The refill count in the 2026-12-11 run (41) matched the hand calculation.
- [x] **R-6** The game ends when no direction changes the board.
  `_refresh_next_moves` sets `GAME_OVER` when every value in `_next_moves` is `None`.
- [ ] ⚠️ **R-7** Win state (house rule: 6144).
  *Now:* `WON` is set, but `display_game_over` (cli.py) compares it to the string `'WON'`, and a later `GAME_OVER` can overwrite it.
  *Change:* compare with `GameState.WON`; skip the game-over check once won (see Q-3).
- [x] **R-8** Bonus tiles once the largest tile is ≥ 48.
  Once the largest tile is 48, `_draw_next_tile` makes 1 in 21 draws a bonus, without touching the deck. `_bonus_choices` gives up to 3 consecutive values from 6 to max/8, and `_add_new_tile` places one of them at random (see Q-2). Tested by `tests/test_bonus.py` (`python -m unittest tests.test_bonus`): the threshold, the odds, the allowed values and the untouched deck. The rule itself comes from fan sources; there is no official spec.

## 3. Robustness (in progress)

- [ ] **S-1** `reset()` writes plain ints to the board (board.py, `reset`), so `reset_game` crashes.
  *Fix:* reset to an `EMPTY` grid via `set_grid`.
- [ ] **S-2** `set_grid` doesn't validate its input (board.py, `set_grid`), so a malformed grid is accepted silently.
  *Fix:* check the shape and that every cell is a `Tile`.
- [ ] **S-3** `Tile` accepts any multiple of 3, such as 9 or 15 (tile.py, `__post_init__`), which can't exist in Threes.
  *Fix:* require 3·2ⁿ.
- [ ] **S-4** A new `Deck()` has `_tiles = None` until `get_initial_state()` or `draw_tile()` runs (deck.py, `Deck`), so `is_empty()` and `str()` crash. Normal play is unaffected, because setup calls `get_initial_state()` first.
  *Fix:* add an `__init__` that calls `new_deck()`, or start `_tiles` as `[]`.
- [ ] **S-5** `find_turn` uses `self.length` for both the row and column ranges (board.py, `find_turn`), which breaks boards that aren't square, such as 4×5. The default 4×4 board is unaffected.
  *Fix:* loop over rows with `self.length` and columns with `self.width`, chosen by direction.
- [x] **S-6** The run file was reopened for every game (runner.py), so another program locking it at that moment crashed the run. This happened on 2026-12-11.
  *Fix:* done: `RunFile` opens the file once and keeps it open for the whole run. Tested 2026-12-14: 200 blocking reads during a 1-minute run were all refused, and the run finished normally.
- [ ] **S-7** The previewed grid becomes the live board without being copied (game.py, `make_move`), so a preview kept from before the move changes afterwards. Nothing relies on an old preview's grid today.
  *Fix:* copy `result.grid` before `set_grid`.

## 4. Technical debt (in progress)

- [ ] **D-1** Superseded movement code in board.py: `can_move`, `_can_tile_move`, `_can_tiles_merge`, `merge_tiles`. *Delete (`move` is already gone).*
- [ ] **D-2** Unused helpers in board.py: `count_ones_twos`, `is_full`. *Delete.*
- [x] **D-3** `get_game_info` in game.py omitted the board. *Resolved: it now returns board, next_tiles, next_moves, score, moves and state, the single call bots use.*
- [x] **D-4** Broken module tests in board.py: `random_start_test`, `forced_states_test`. *Resolved: deleted.*
- [x] **D-5** Broken `main()` in game.py. *Resolved: deleted.*
- [x] **D-6** `getDebug` in logs.py never reached the logger. *Resolved: `Logs` rewritten with `debug`, `info`, `warning` and `error`.*
- [x] **D-7** The engine printed to the terminal: `Board.print_board`, `GameEngine.display`. *Resolved: `Board.render` returns a string and cli.py prints it. The engine takes parameters and returns values; it never prints or writes files.*

## 5. Open decisions (in progress)

- [x] **Q-1** Should the score count the starting 3s?
  Yes, so the score always reflects the board / No, start at 0. *Decided: yes (implemented with R-3).*
- [x] **Q-2** How should a bonus tile appear in the preview?
  Exact value / "+" / possible values as in the real game. *Decided: `next_tiles` is always a list: one Tile normally; for a bonus, up to 3 consecutive possible values. The placed tile is picked from that list when the move is played.*
- [ ] **Q-3** Keep the 6144 win condition?
  Keep as a house rule / Remove; the real game has no win.
- [x] **Q-4** Should `find_turn` also return the lines that moved?
  Yes, required for R-2 / A separate method. *Decided: `find_turn` returns the spawn cells directly, as `(row, col)` tuples in a `MoveResult`.*

## 6. Runner

`src/runner.py` plays games without the CLI, for example `python -m src.runner -n 100 -s random --seed 1 --minutes 30`.

- **Strategies:** a strategy is a function that takes `get_game_info()` and returns a direction, registered in `POLICIES`. Only `random` exists so far.
- **Run file (the bot's output):** `RunFile` writes `runs/<date>_<time>_<strategy>.jsonl`. The first line holds the run settings, including the seed (one per run, picked at random if `--seed` isn't given). One line is added per finished game, so an interrupted game is never saved. `runs/` is ignored by git.
- **Game logs (debugging):** `Logs` writes `logs/<date>_<time>.log`. Bot runs write none unless `--debug` is passed. Playing in the CLI always writes one unless `--silent` is passed. `logs/` is ignored by git.
- **Turns:** each game stores its starting board (`start`) and its `turns`. A turn is tile + direction + position: `2L0` = swiped left, a 2 appeared in row 0. For up/down the position is the column.
- **Replay:** `python -m src.runner --replay '<one game's line from a run file>'` prints the board after every turn. It uses `replay(start, turns)`, which yields the starting board, then the board after each turn. Verified 2026-12-14 over 5,000 random games (212,454 turns) with no differences. Run files from before that date have no turns. Changing `find_turn` can make older games replay differently.
- **Random baseline (2026-12-11, 364,735 games):** mean score 286, median 225, best 3,129. The largest tile was 96 in 4.3% of games and 192 in 84 games.
