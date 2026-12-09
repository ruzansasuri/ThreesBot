# ThreesBot: engine status checklist

**Last reviewed:** 2026-12-09
**Scope:** `src/board.py`, `src/game.py`, `src/deck.py`, `src/tile.py`, `ui/cli.py`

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
- [ ] ⚠️ **R-2** The next tile spawns on the edge opposite the swipe, **only in lines that moved**.
  *Now:* any empty cell on the opposite edge.
  *Change:* `find_turn` reports the lines that changed, and `_get_spawn_positions` limits spawning to those (see Q-4).
- [x] **R-3** Score = Σ 3^(log₂(v/3)+1) over tiles ≥ 3.
  `_update_score()` runs at setup (game.py:64) and after each move, so starting 3s count (see Q-1).
- [x] **R-4** The next tile is dealt from the deck and previewed.
  Deck draw at setup and after each placement.
- [x] **R-5** The deck of 12 (4×1, 4×2, 4×3) reshuffles when empty.
  `Deck.draw_tile` rebuilds and shuffles. *Optional:* lower the refill log from warning to debug.
- [x] **R-6** The game ends when no direction changes the board.
  `_refresh_next_moves` sets `GAME_OVER` when every value in `_next_moves` is `None`.
- [ ] ⚠️ **R-7** Win state (house rule: 6144).
  *Now:* `WON` is set, but `cli.py:74` compares it to the string `'WON'`, and a later `GAME_OVER` can overwrite it.
  *Change:* compare with `GameState.WON`; skip the game-over check once won (see Q-3).
- [ ] ❌ **R-8** Bonus tiles once the largest tile is ≥ 48.
  *Now:* not implemented; the next tile is always 1, 2 or 3.
  *Change:* `Board.get_max_tile()`; `Deck.draw_tile(max_tile)` (see Q-2).

## 3. Robustness (not started)

- [ ] **S-1** `reset()` writes plain ints to the board (board.py:28-36), so `reset_game` crashes.
  *Fix:* reset to an `EMPTY` grid via `set_grid`.
- [ ] **S-2** `set_grid` doesn't validate its input (board.py:238), so a malformed grid is accepted silently.
  *Fix:* check the shape and that every cell is a `Tile`.
- [ ] **S-3** `Tile` accepts any multiple of 3, such as 9 or 15 (tile.py:14), which can't exist in Threes.
  *Fix:* require 3·2ⁿ.

## 4. Technical debt (not started)

- [ ] **D-1** Superseded movement code in board.py: `move`, `can_move`, `_can_tile_move`, `_can_tiles_merge`, `merge_tiles`. *Delete.*
- [ ] **D-2** Unused helpers in board.py: `count_ones_twos`, `is_full`. *Delete.*
- [ ] **D-3** `get_game_info` (game.py:123) omits the board, though its docstring includes it. *Add the board, or fix the docstring.*
- [ ] **D-4** Broken module tests in board.py (377-396): `random_start_test`, `forced_states_test`. *Update to the current API, or move to a test suite.*
- [ ] **D-5** Broken `main()` in game.py (158). *Remove or rewrite.*

## 5. Open decisions (in progress)

- [x] **Q-1** Should the score count the starting 3s?
  Yes, so the score always reflects the board / No, start at 0. *Decided: yes (implemented with R-3).*
- [ ] **Q-2** How should a bonus tile appear in the preview?
  Exact value / "+" as in the real game. This affects what the bot is allowed to know.
- [ ] **Q-3** Keep the 6144 win condition?
  Keep as a house rule / Remove; the real game has no win.
- [ ] **Q-4** Should `find_turn` also return the lines that moved?
  Yes, required for R-2 / A separate method.
