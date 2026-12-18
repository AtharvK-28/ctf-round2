# Bananino (misc) — SOLVED (derivation done, final run not confirmed in this session)

- Stripped, PIE, dynamically-linked ELF. Static analysis (`bananino_triage.py`,
  `bananino_find.py`, `dump.py`) found: 12-char key length check, a per-character charset
  check (helper at a fixed offset), a "chain" check (`3*k[i] + k[i+1] mod 256` against a
  known table), an XOR-all-bytes check (==9), and a reward computed as
  `table[i] ^ key[i % 12] ^ (7*i)` for i in 0..31, printed via `putchar`.
- Derived key: `R3V3RS3M4NGO` (first 9 bytes forced by the reward needing to start with
  "Shaastra{"; last 3 bytes solved from the chain equations; XOR check holds for the full key).
- `verify_key.py` (originally `check.py`) recomputes the reward offline from the key + the
  reward table, without needing to run the actual binary. Spot-checked by hand: first 3 bytes
  decode to 'S','h','a' — consistent.

Next step: run `python verify_key.py` and confirm the full flag text it prints, then (if
possible) also run `./bananino` for real and enter `R3V3RS3M4NGO` to get the program's own
printed confirmation.

Flag: not yet confirmed verbatim in this session — rerun `verify_key.py` to get the exact string.
