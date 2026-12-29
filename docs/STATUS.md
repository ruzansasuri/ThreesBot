# ThreesBot: engine status checklist

**Last reviewed:** 2026-12-28
**Scope:** `src/board.py`, `src/game.py`, `src/deck.py`, `src/tile.py`, `src/logs.py`, `src/runner.py`, `src/bots/`, `ui/cli.py`

Status key: `[x]` done · `[ ]` open (⚠️ partial, ❌ not started). Locations are given as function names, because line numbers go stale.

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
- [x] **R-7** No win state, as in the real game: play continues until no move is possible.
  *Resolved: the 6144 win rule, `GameState.WON` and the CLI's win message were removed (see Q-3).*
- [x] **R-8** Bonus tiles once the largest tile is ≥ 48.
  Once the largest tile is 48, `_draw_next_tile` makes 1 in 21 draws a bonus, without touching the deck. `_bonus_choices` gives up to 3 consecutive values from 6 to max/8, and `_add_new_tile` places one of them at random (see Q-2). Tested by `tests/test_bonus.py` (`python -m unittest tests.test_bonus`): the threshold, the odds, the allowed values and the untouched deck. The rule itself comes from fan sources; there is no official spec.
- [x] **R-9** The starting board is 9 tiles dealt from a normal 12-card deck (four 1s, four 2s, four 3s); the 3 left over are the first 3 previews.
  `Deck.get_initial_state`. Checked 2026-12-16 against 4 games of the real iOS game: every game balanced to 4/4/4 this way, and starts varied (3/3/3 twice, 1/4/4, 4/3/2).

## 3. Robustness (in progress)

- [x] **S-1** `reset()` writes plain ints to the board (board.py, `reset`), so `reset_game` crashes.
  *Fix:* done: `reset`, `force_state` and `reset_game` were deleted; nothing used them, since every game gets a new `GameEngine`.
- [x] **S-2** `set_grid` doesn't validate its input (board.py, `set_grid`), so a malformed grid is accepted silently.
  *Fix:* done: `set_grid` raises `ValueError` unless the grid is the board's size and every cell is a `Tile`.
- [x] **S-3** `Tile` accepts any multiple of 3, such as 9 or 15 (tile.py, `__post_init__`), which can't exist in Threes.
  *Fix:* done: `Tile` only accepts the values in `VALID_VALUES`: 0, 1, 2, and 3 up to 98304, the largest tile a 4×4 board can physically build.
- [x] **S-4** A new `Deck()` has `_tiles = None` until `get_initial_state()` or `draw_tile()` runs (deck.py, `Deck`), so `is_empty()` and `str()` crash. Normal play is unaffected, because setup calls `get_initial_state()` first.
  *Fix:* done: `__init__` starts `_tiles` as `[]`, so a new deck is simply empty.
- [x] **S-5** `find_turn` uses `self.length` for both the row and column ranges (board.py, `find_turn`), which breaks boards that aren't square, such as 4×5. The default 4×4 board is unaffected.
  *Fix:* none: decided 2026-12-28 that only 4×4 boards matter, so non-square boards are out of scope.
- [x] **S-6** The run file was reopened for every game (runner.py), so another program locking it at that moment crashed the run. This happened on 2026-12-11.
  *Fix:* done: `RunFile` opens the file once and keeps it open for the whole run. Tested 2026-12-14: 200 blocking reads during a 1-minute run were all refused, and the run finished normally.
- [x] **S-7** The previewed grid becomes the live board without being copied (game.py, `make_move`), so a preview kept from before the move changes afterwards. Nothing relies on an old preview's grid today.
  *Fix:* done: `get_game_info` hands out copies of `next_moves` and `next_tiles`, so nothing outside the game holds the grids or tiles it plays.

## 4. Technical debt (in progress)

- [x] **D-1** Superseded movement code in board.py: `can_move`, `_can_tile_move`, `_can_tiles_merge`, `merge_tiles`. *Resolved: deleted.*
- [x] **D-2** Unused helpers in board.py: `count_ones_twos`, `is_full`. *Resolved: deleted.*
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
- [x] **Q-3** Keep the 6144 win condition?
  Keep as a house rule / Remove; the real game has no win. *Decided: removed.*
- [x] **Q-4** Should `find_turn` also return the lines that moved?
  Yes, required for R-2 / A separate method. *Decided: `find_turn` returns the spawn cells directly, as `(row, col)` tuples in a `MoveResult`.*

## 6. Bots

- [x] **N-1** Refactor so each launch of the runner creates a Bot object from the chosen bot (for example greedy) and runs it through polymorphism.
- [ ] **N-2** Run and test everything to make sure it works.
- [x] **N-3** Card counting.
  *Resolved:* `DeckCounter` (src/bots/deck_counter.py) is a record only: `fill`, `remove`, `remaining`; the bot decides when to call them. Removing the last card refills it to 4/4/4. Unit tests in `tests/test_deck_counter.py` pass (2026-12-21). `ExpectimaxBot` uses it for the odds of unknown tiles.
- [x] **N-4** (Maybe) Create and run expectimax.
  *Resolved:* `ExpectimaxBot` (src/bots/expectimax.py), with `Lookahead` (src/bots/lookahead.py) and the runner's `--depth` flag. Run 2026-12-21: depth 1 and 2 at 100 games each, depth 3 at 20 different games (seeds 1–5, plus 15 from seed 6), depth 4 at 2 games. Depth 3: 1536 in 5 of 20, 768 in 14, 384 in 1, about 50 s per game. 8 games reached 1536 in all, none higher.
- [ ] **N-6** Study the games that reach 1536 against those that stall at 768, to find strategies a human can play.
  Games (one JSON game per line; line 1 of each file is the run's settings):
  - 1536: `runs/2026-12-21_12-31-25_expectimax_depth4_seed1.jsonl` line 2 (depth 4)
  - 1536: `runs/2026-12-21_12-09-58_expectimax_depth3.jsonl` line 2 (depth 3, seed 1)
  - 1536: `runs/2026-12-21_12-14-30_expectimax_depth3.jsonl` line 2 (depth 3, seed 4)
  - 1536: `runs/2026-12-21_13-02-25_expectimax_depth2_seed1.jsonl` lines 63 and 86 (depth 2)
  - 1536: `runs/2026-12-21_15-19-19_expectimax_depth3_seed6.jsonl` lines 4, 7 and 8 (depth 3)
  - 768: the same depth-3 file, lines 2, 3, 5, 6, 9, 10, 11, 12, 13 and 16
  - 768: the depth-2 file, lines 3, 10, 14, 15, 19, 24, 28, 31, 38, 41, 44, 45, 46, 49, 51, 53, 55, 59, 64, 69, 71, 74, 77, 78, 82, 84, 85, 88, 98, 101
  First statistics (where the biggest tile sits, which directions are used, how many 1s and 2s are on the board), then a step-through replay in the terminal (Enter = next move, `b` = back) of the moments they point to.
  Code to build on: `replay` in `src/runner.py` rebuilds every board of a game from its `start` and `turns`; `Board.render` in `src/board.py` draws a board as the CLI shows it (`ui/cli.py`, `start_game`).
  *Waiting on:* which statistics to compute first.
- [ ] **N-5** Create Stycobot.

## 7. 12/28 todo

Done one at a time, in order.

- [x] **T-1** Formal tests for every individual rule and edge case.
  *Resolved:* each test checks one function doing one thing (one move or less), one test file per source file, nothing that needs the runner or several moves. Files: `tests/test_tile.py`, `tests/test_deck.py`, `tests/test_board.py`, `tests/test_game.py`, `tests/test_scoring.py`, `tests/test_lookahead.py`, plus the existing `tests/test_bonus.py` and `tests/test_deck_counter.py`. Run with `python -m unittest discover tests`: 62 tests pass (2026-12-28).
- [ ] **T-2** List every bot we created (each expectimax depth counts as its own bot).
- [ ] **T-3** How many tests (games) we have run.
- [ ] **T-4** How many tests (games) we should run.
- [ ] **T-5** A script that runs all these cases.
