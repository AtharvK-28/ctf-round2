# Laggy Tetris (web) — IN PROGRESS, NOT SOLVED

- Full Rust source included (`engine/`, `server/`), extracted from `laggy-tetris-dist.tar.gz`.
- `/api/start` leaks 4 raw xorshift128+ outputs (top 52 bits each, labeled "scores") plus the
  first 42-piece "deal". The RNG is invertible — `solve.py` recovers the internal state with
  Z3, verified correct against the known deal.
- BUG FOUND (not yet fixed in solve.py): `build_plan()` plans pieces by chunking the action
  string by length, but never calls `Game.end_window()` at window boundaries during planning —
  so the local simulation never accounts for garbage rows (inserted every 2 real windows per
  `GARBAGE_EVERY = 2`). Server replay then diverges and tops out early (observed: lost at
  window 3, lines=16, after only one garbage row landed).
- THE FIX (not yet applied): plan each window's pieces into a throwaway `scratch` copy (no
  `end_window()` calls), then once a window's action string is finalized, apply it to the real
  `g` via `g.apply_window(window_str)` (already defined on the Game class — does the per-char
  actions AND the end-of-window gravity/garbage/windows-count) before planning the next window.
  Replace `build_plan` with:

  ```python
  def build_plan(g):
      windows = []
      while g.status == "playing" and len(windows) < MAX_WINDOWS:
          cur_window = ""
          scratch = copy.deepcopy(g)
          while scratch.status == "playing":
              best = plan_piece(scratch)
              if best is None:
                  actions = "H"
                  gg = copy.deepcopy(scratch); gg.act("H")
                  best = (0, actions, gg)
              _, actions, newscratch = best
              if len(cur_window) + len(actions) > MAX_ACTIONS:
                  break
              cur_window += actions
              scratch = newscratch
          g.apply_window(cur_window)
          windows.append(cur_window)
      return windows, g
  ```

Next step: apply that fix to `solve.py`, rerun, and check the server's final JSON for
`"status":"won"` and the flag.

No flag yet.
