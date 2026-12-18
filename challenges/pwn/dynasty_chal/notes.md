# DYnasty (pwn) — SOLVED

- 64-bit PIE, Full RELRO, NX enabled, no stack canary. `vuln()` (`_Z4vulnv`) does:
  `scanf("%s", buf)` into `buf` at `rbp-0x40`, then `printf(buf)` directly — format-string bug.
  Then prompts again and does a second `scanf("%s", buf)` into the same buffer.
- `pf()` (`_Z2pfv`) is an unreachable function that calls `system("cat D_A_flag.txt")`.
- Chain:
  1. First input: `%p.` x15 — leaks stack values via the format-string bug.
  2. Among the leaked values, find one matching `leaked - RET_OFFSET` page-aligned
     (`RET_OFFSET = 0x120c`, the return address right after `main`'s `call vuln`) -> gives the
     PIE base.
  3. Second input: overflow `buf` (72 bytes to reach the saved return address) with
     `p64(base + <a bare 'ret' at 0x1202>)` then `p64(base + PF_OFFSET)` -- the extra `ret`
     gadget re-aligns the stack to 16 bytes before `pf()` runs, avoiding an SSE-alignment
     crash inside glibc's `system()`/`printf()`.
- `check_pf.py` -- confirms `pf()`'s address/bytes and disassembly.
- `exploit.py` -- the full working exploit.
- `dynasty_triage.py` -- initial ELF/string triage.

Flag: `Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}`

NOTE: this folder should be renamed from `dynasty_chal` to `dynasty` -- a leftover locked
duplicate binary at `challenges/pwn/DYnasty` blocked the rename during cleanup. Close any
program that might have it open (IDE preview, antivirus scan) and then:
  rename it manually, and delete the stray `challenges/pwn/DYnasty` file.
