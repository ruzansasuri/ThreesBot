# ThreesBot: engine status checklist

**Last reviewed:** 2026-12-11
**Scope:** `src/board.py`, `src/game.py`, `src/deck.py`, `src/tile.py`, `src/logs.py`, `src/runner.py`, `ui/cli.py`

Status key: `[x]` done · `[ ]` open (⚠️ partial, ❌ not started). Line numbers were correct as of the last review.

### Format

Each item is one checklist entry: `- [ ] <marker> **<ID>** <summary>`, followed by indented detail lines. Each section maps to a table with these columns:

| Section | ID prefix | Table columns | Where each column comes from |
|---|---|---|---|
| 1. Blockers | B- | ID · Issue · Location · Impact · Fix | Summary line; *Resolved:* note |
| 2. Rule conformance | R- | ID · Rule (Threes) · Status · Current behaviour · Required change | Rule = summary; Status = checkbox + ⚠️/❌ (`[x]` = ✅ Done); Current = *Now:* line, or the plain detail line for done items; Required = *Change:* line, or "None" for done items; "(see Q-n)" = related decision |
| 3. Robustness | S- | ID · Issue · Location · Impact · Fix | Issue = summary; Location = file:line in parentheses; Impact = clause after "so"/"which"; Fix = *Fix:* line |
| 4. Technical debt | D- | ID · Item · Location · Action | Item = summary; Location = file (and lines); Action = italic text at the end |
| 5. Open decisions | Q- | ID · Question · Options | Question = summary; Options = detail line, choices separated by " / " |

When an item changes: update its checkbox and marker, its *Now:*/*Change:* lines and line numbers, and the **Last reviewed** date.

## 1. Blockers

- [x] **B-1** Unfinished statement `self._` in `set_start_tiles` (board.py:46): the game couldn't start. *Resolved: line removed.*

## 2. Rule conformance

- [x] **R-1** Tiles merge 1+2 and n+n (n ≥ 3), with at most one merge per line per swipe.
  `find_turn` + `Tile.can_merge`.
- [x] **R-2** The next tile spawns on the edge opposite the swipe, **only in lines that moved**.
  `find_turn` (board.py:231) returns `MoveResult(grid, spawn_cells)`, where `spawn_cells` holds the far-end `(row, col)` of each line that moved; `_add_new_tile` (game.py:70) picks one at random. `_get_spawn_positions` and `get_empty_positions_on_edge` removed (see Q-4). Verified 2026-12-11 over 466 moves (10 random games, seed 1): every spawn landed in an empty far-end cell of a line that moved, with the previewed tile.
- [x] **R-3** Score = Σ 3^(log₂(v/3)+1) over tiles ≥ 3.
  `_update_score()` runs at setup (game.py:64) and after each move, so starting 3s count (see Q-1).
- [x] **R-4** The next tile is dealt from the deck and previewed.
  Deck draw at setup and after each placement.
- [x] **R-5** The deck of 12 (4×1, 4×2, 4×3) reshuffles when empty.
  `Deck.draw_tile` rebuilds and shuffles; the refill message is now debug level. Refill count in the 2026-12-11 run (41) matched the hand calculation.
- [x] **R-6** The game ends when no direction changes the board.
  `_refresh_next_moves` sets `GAME_OVER` when every value in `_next_moves` is `None`.
- [ ] ⚠️ **R-7** Win state (house rule: 6144).
  *Now:* `WON` is set, but `cli.py:74` compares it to the string `'WON'`, and a later `GAME_OVER` can overwrite it.
  *Change:* compare with `GameState.WON`; skip the game-over check once won (see Q-3).
- [ ] ❌ **R-8** Bonus tiles once the largest tile is ≥ 48.
  *Now:* not implemented; the next tile is always 1, 2 or 3.
  *Change (in progress 2026-12-11):* (1) `Board.get_max_tile()`; (2) `GameEngine._draw_next_tile()` sets `_next_tiles`: if max ≥ 48 and `random() < 1/21`, `_bonus_choices(max)` = up to 3 consecutive values from 6…max/8 (window picked first; deck untouched), else `[deck.draw_tile()]`; used at setup and after each placement; (3) `_add_new_tile` places `random.choice(_next_tiles)`, so no hidden "real" tile exists; `get_game_info` returns `next_tiles` (list) instead of `next_tile`; (4) cli prints `Next: 6 / 12 / 24`. Rule per fan sources (no official spec): threshold 48, values 6…max/8, separate pool that refills, ~1/21 odds (see Q-2).

## 3. Robustness (not started)

- [ ] **S-1** `reset()` writes plain ints to the board (board.py:37-45), so `reset_game` crashes.
  *Fix:* reset to an `EMPTY` grid via `set_grid`.
- [ ] **S-2** `set_grid` doesn't validate its input (board.py:227), so a malformed grid is accepted silently.
  *Fix:* check the shape and that every cell is a `Tile`.
- [ ] **S-3** `Tile` accepts any multiple of 3, such as 9 or 15 (tile.py:14), which can't exist in Threes.
  *Fix:* require 3·2ⁿ.
- [ ] **S-4** A new `Deck()` has `_tiles = None` until `get_initial_state()` or `draw_tile()` runs (deck.py:11), so `is_empty()` and `str()` crash. Normal play is unaffected, because setup calls `get_initial_state()` first.
  *Fix:* add an `__init__` that calls `new_deck()`, or start `_tiles` as `[]`.
- [ ] **S-5** `find_turn` uses `self.length` for both the row and column ranges (board.py:246-251), which breaks boards that aren't square, such as 4×5. The default 4×4 board is unaffected.
  *Fix:* loop over rows with `self.length` and columns with `self.width`, chosen by direction.

## 4. Technical debt (in progress)

- [ ] **D-1** Superseded movement code in board.py: `move`, `can_move`, `_can_tile_move`, `_can_tiles_merge`, `merge_tiles`. *Delete.*
- [ ] **D-2** Unused helpers in board.py: `count_ones_twos`, `is_full`. *Delete.*
- [x] **D-3** `get_game_info` (game.py:105) omitted the board. *Resolved: now returns board, next_tile, next_moves, score, moves, state — the single call bots use.*
- [ ] **D-4** Broken module tests in board.py (373-395): `random_start_test`, `forced_states_test`. *Update to the current API, or move to a test suite.*
- [ ] **D-5** Broken `main()` in game.py (149). *Remove or rewrite.*
- [ ] **D-6** `getDebug` in logs.py (62) references `self._logs.debug` without calling it, so debug messages never reach the logger, only the DEBUG-level print. *Change to `self._logs.debug(msg)`.*

## 5. Open decisions (in progress)

- [x] **Q-1** Should the score count the starting 3s?
  Yes, so the score always reflects the board / No, start at 0. *Decided: yes (implemented with R-3).*
- [x] **Q-2** How should a bonus tile appear in the preview?
  Exact value / "+" / possible values as in the real game. *Decided: `next_tiles` is always a list — one Tile normally; for a bonus, up to 3 consecutive possible values that include the real one.*
- [ ] **Q-3** Keep the 6144 win condition?
  Keep as a house rule / Remove; the real game has no win.
- [x] **Q-4** Should `find_turn` also return the lines that moved?
  Yes, required for R-2 / A separate method. *Decided: `find_turn` returns the spawn cells directly, as `(row, col)` tuples in a `MoveResult`.*
