# Torsion (misc, hard, Befunge-93) — IN PROGRESS, NOT SOLVED (but likely close)

- `torsion.bf` runs on an 80x25 Befunge-93 torus; `befunge.py` is the reference interpreter.
- First attempted a step-count / chars-consumed side-channel attack (`crack.py`) assuming a
  character-by-character bail-out checker. RESULT: it does NOT work — step count and chars
  consumed are both constant (33 chars, same step count) regardless of character values,
  meaning this is a whole-string check (sum/polynomial), not an early-exit comparator.
- `trace.py`: instrumented interpreter that logs every `!`/`` ` ``/`_`/`|` branch decision,
  to find the real comparison operands near the end of execution — was given to run but
  output was never actually captured/pasted back in this session.
- `solve.py` (originally `torsion_check.py`, written in a separate/parallel pass): a full
  offline algebraic solver — reconstructs a self-modifying accumulator chain (`acc`/`a[]`),
  then inverts a system of modular equations (mod 251) over a 32-byte array to recover `x`,
  the flag bytes. This looks like the actual intended solution path, but has NOT been run/
  confirmed in this session.

Next step: run `python solve.py` (from this folder, with `torsion.bf` alongside) and check
if `self-check: True` and the printed bytes read as `Shaastra{...}`.

No flag yet.
