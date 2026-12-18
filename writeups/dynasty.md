# DYnasty (pwn)

## Summary
A format-string bug leaks the PIE base from the stack, then a second input overflows a
stack buffer to overwrite the saved return address, redirecting execution into an
unreachable function that runs `system("cat D_A_flag.txt")`. A stack-alignment "ret"
gadget is needed before the final jump to avoid a crash inside glibc.

## Steps
1. Recon: the binary (64-bit, PIE, Full RELRO, NX, no stack canary) prompts
   `"Enter input: "`, echoes something back, then prompts `"Enter input again: "`.
   Disassembling `vuln()` (`_Z4vulnv`) shows:
   - `scanf("%s", buf)` into `buf` at `rbp-0x40`
   - `printf(buf)` — **the buffer is passed directly as the format string**, a classic
     format-string vulnerability
   - a second `scanf("%s", buf)` into the same buffer, with no further checks
   A separate, never-called function `pf()` (`_Z2pfv`) does `system("cat D_A_flag.txt")`.
2. Vulnerability / idea:
   - The format-string bug in step 1 lets us leak arbitrary stack values with `%p`.
   - Since the binary is not stripped and PIE's *relative* layout is fixed at compile time,
     the return address saved on the stack when `main()` calls `vuln()` is always
     `<PIE base> + 0x120c`. Leaking enough `%p` values and finding one that is
     `0x120c`-aligned (`(leaked - 0x120c) & 0xfff == 0`) recovers the true PIE base.
   - The second `scanf("%s", buf)` has no bounds check, and the buffer sits 72 bytes before
     the saved return address (64-byte buffer + 8-byte saved `rbp`), so we can overwrite it.
   - Overwriting the return address directly with `pf()`'s address crashes silently: using
     `ret` instead of `call` to "jump" into `pf()` can leave the stack misaligned by 8 bytes,
     which segfaults inside glibc's SSE-using internals (`printf`/`system`). Fixed by chaining
     through one extra bare `ret` instruction first (found for free at the end of `vuln()`
     itself) to re-align the stack.
3. Exploit (`challenges/pwn/dynasty_chal/exploit.py` — rename to `pwn/dynasty/` once the
   locked duplicate binary is cleared):
   ```python
   payload1 = b'%p.' * 15                                    # leak stack values
   # find leaked value v where (v - 0x120c) & 0xfff == 0  ->  base = v - 0x120c
   payload2 = b'A' * 72 + p64(base + 0x1202) + p64(base + PF_OFFSET)  # ret-align, then pf()
   ```
   Full script and intermediate debugging steps are in `challenges/pwn/dynasty_chal/notes.md`.

## Flag
`Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}`
